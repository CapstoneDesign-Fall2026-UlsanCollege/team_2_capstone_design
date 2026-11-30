import logging
import math
import re
from datetime import timedelta
from urllib.parse import urlparse
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.validators import URLValidator, validate_email
from django.db import IntegrityError, transaction
from django.db.models import Count, F, Prefetch, Q, Sum
from django.http import Http404
from django.urls import path
from django.utils import timezone
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from PIL import Image
import io

from accounts.models import User
from catalog.models import Discount, Product, Variant
from orders.models import Order, OrderItem, OrderEvent
from core.tenant_context import (
    TenantDatabaseContext,
    UserMembershipContext,
    reset_current_tenant_id,
    set_current_tenant_id,
)
from stores.cloudinary_upload import (
    CloudinaryUploadError,
    is_cloudinary_configured,
    upload_store_image_to_cloudinary,
    upload_theme_image_to_cloudinary,
    delete_cloudinary_asset,
    extract_cloudinary_public_id,
)
from stores.khalti import (
    KHALTI_STATE_CANCELED,
    KHALTI_STATE_COMPLETED,
    KHALTI_STATE_EXPIRED,
    KHALTI_STATE_PENDING,
    KHALTI_STATE_REFUNDED,
    KHALTI_STATE_REJECTED,
    KHALTI_STATE_UNKNOWN_ERROR,
    initiate_khalti_epayment,
    resolve_khalti_initiation_config,
    store_has_khalti_configured,
    validate_khalti_settings_update,
    verify_khalti_epayment,
)

khalti_logger = logging.getLogger("shopcraft.payments")


def _resolve_safe_khalti_return_url(request, store) -> str:
    """Only allow return_url matching the server host or trusted CORS origins with fixed return path."""
    canonical = request.build_absolute_uri(f"/s/{store.slug}/checkout/khalti-return/")
    raw = str(request.data.get("return_url") or "").strip() if hasattr(request, "data") else ""
    if not raw:
        return canonical

    parsed = urlparse(raw)
    hostname = (parsed.hostname or "").lower()
    is_local = hostname in ("localhost", "127.0.0.1")
    is_testserver = bool(getattr(settings, "IS_TEST_COMMAND", False) and hostname == "testserver")
    if parsed.scheme not in ("https", "http"):
        return canonical
    if parsed.scheme == "http" and not (getattr(settings, "DEBUG", False) or is_local or is_testserver):
        return canonical
    if not parsed.netloc or parsed.query or parsed.fragment:
        return canonical

    expected_path = f"/s/{store.slug}/checkout/khalti-return"
    if parsed.path.rstrip("/") != expected_path:
        return canonical

    candidate_origin = f"{parsed.scheme}://{parsed.netloc}".lower()
    req_host = (request.get_host() or "").lower()
    req_scheme = getattr(request, "scheme", "https") or "https"
    same_origin = bool(req_host and candidate_origin == f"{req_scheme}://{req_host}".lower())
    allowed_origins = {o.rstrip("/").lower() for o in getattr(settings, "CORS_ALLOWED_ORIGINS", [])}
    regexes = getattr(settings, "CORS_ALLOWED_ORIGIN_REGEXES", [])
    if (
        same_origin
        or candidate_origin in allowed_origins
        or any(re.match(pat, candidate_origin, re.IGNORECASE) for pat in regexes)
    ):
        return raw
    return canonical


def _build_khalti_initiate_body(
    *,
    request,
    store,
    order,
    purchase_order_name: str,
    recipient_name: str,
    customer_email: str,
    phone: str,
) -> dict:
    """Build a canonical Khalti /epayment/initiate/ payload using paisa integer totals."""
    return_url = _resolve_safe_khalti_return_url(request, store)
    return {
        "return_url": return_url,
        "website_url": request.build_absolute_uri(f"/s/{store.slug}/"),
        "amount": order.total_minor,
        "purchase_order_id": str(order.id),
        "purchase_order_name": purchase_order_name,
        "customer_info": {
            "name": recipient_name,
            "email": customer_email,
            "phone": phone,
        },
    }
from accounts.otp import compute_salted_ip_hash, get_client_ip
from stores.models import (
    ActionRateLimit,
    validate_store_slug,
    MerchantAuditLog,
    Customer,
    Store,
    StoreMembership,
    RESERVED_STORE_SLUGS,
    SLUG_REGEX,
    provision_store_customer,
)


# -----------------------------------------------------------------------------
# Mixins
# -----------------------------------------------------------------------------

PUBLIC_STOREFRONT_CACHE_CONTROL = "public, max-age=30, s-maxage=60, stale-while-revalidate=300"
PRIVATE_NO_STORE_CACHE_CONTROL = "private, no-store"


class StoreTenantMixin:
    """
    Enforces transaction-local PostgreSQL RLS context inside transaction.atomic()
    for all tenant-scoped requests. No tenant state survives the transaction or HTTP request.
    Guarantees atomic rollback whenever DRF catches an exception (response.exception = True)
    or an error response with status >= 500 is returned.

    Views that perform outbound payment HTTP calls (and manage short explicit
    TenantDatabaseContext phases themselves) may set `atomic_requests = False`
    so database row locks are never held across external network I/O.
    """
    store = None
    atomic_requests = True

    def dispatch(self, request, *args, **kwargs):
        if not self.atomic_requests:
            response = super().dispatch(request, *args, **kwargs)
            if hasattr(response, "headers") and "Cache-Control" not in response:
                response["Cache-Control"] = PRIVATE_NO_STORE_CACHE_CONTROL
            return response

        with transaction.atomic():
            response = super().dispatch(request, *args, **kwargs)
            if getattr(response, "exception", False) or (hasattr(response, "status_code") and response.status_code >= 500):
                transaction.set_rollback(True)
            if hasattr(response, "headers") and "Cache-Control" not in response:
                response["Cache-Control"] = PRIVATE_NO_STORE_CACHE_CONTROL
            return response


class StorePublicMixin(StoreTenantMixin):
    """Resolves active store from URL slug or raises HTTP 404. Sets Postgres RLS context."""
    store = None

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        store_slug = self.kwargs.get("store_slug")
        self.store = Store.objects.filter(slug=store_slug, is_active=True).first()
        if not self.store:
            raise Http404("Store not found or inactive.")
        if self.atomic_requests:
            set_current_tenant_id(self.store.id, is_local=True)

    def finalize_response(self, request, response, *args, **kwargs):
        if self.atomic_requests:
            reset_current_tenant_id()
        return super().finalize_response(request, response, *args, **kwargs)


def is_local_media_allowed() -> bool:
    """Local media uploads are strictly forbidden in production."""
    if getattr(settings, "DEBUG", False) or getattr(settings, "IS_TEST_COMMAND", False):
        return bool(getattr(settings, "ALLOW_LOCAL_MEDIA_UPLOADS", False))
    return False


class StoreMerchantMixin(StoreTenantMixin):
    """
    Requires an active authenticated user and verifies an explicit StoreMembership
    for an active store. Raises HTTP 404 if the store does not exist, is inactive,
    the user is inactive, or the user is not a member of that store (D-03).
    """
    store = None
    membership = None
    member_role = None
    permission_classes = [permissions.IsAuthenticated]

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if not getattr(request.user, "is_active", False):
            raise Http404("Store not found.")

        store_slug = self.kwargs.get("store_slug")
        store = Store.objects.filter(slug=store_slug, is_active=True).first()
        if not store:
            raise Http404("Store not found.")

        # Activate tenant transaction before checking tenant-scoped StoreMembership
        set_current_tenant_id(store.id, is_local=True)

        # Strict membership check: no is_staff / is_superuser backdoor
        membership = (
            StoreMembership.objects.for_store(store)
            .filter(user=request.user)
            .first()
        )
        if not membership or membership.role not in ("OWNER", "STAFF"):
            raise Http404("Store not found.")

        self.store = store
        self.membership = membership
        self.member_role = membership.role

    def finalize_response(self, request, response, *args, **kwargs):
        reset_current_tenant_id()
        response = super().finalize_response(request, response, *args, **kwargs)
        if hasattr(response, "headers") and not response.has_header("Cache-Control"):
            response["Cache-Control"] = PRIVATE_NO_STORE_CACHE_CONTROL
        return response


class StoreScopedSerializerMixin(serializers.ModelSerializer):
    """Prevents tenant reassignment by ignoring incoming store fields."""
    def to_internal_value(self, data):
        clean_data = data.copy() if hasattr(data, "copy") else dict(data)
        clean_data.pop("store", None)
        clean_data.pop("store_id", None)
        return super().to_internal_value(clean_data)


MAX_CHECKOUT_ITEMS = 100
MAX_CHECKOUT_ITEM_QUANTITY = 999
MAX_DB_POSITIVE_INT = 2_147_483_647
MAX_DB_BIGINT = 9_223_372_036_854_775_807
MAX_SMALL_INT = 32767
LIST_PAGE_MAX = 100_000


def _parse_db_id(raw_val):
    """Parse a positive 64-bit ASCII integer ID without accepting booleans, Unicode digits, or overflow values."""
    if isinstance(raw_val, bool):
        return None
    if isinstance(raw_val, int):
        return raw_val if 1 <= raw_val <= MAX_DB_BIGINT else None
    if isinstance(raw_val, str):
        stripped = raw_val.strip()
        if stripped and stripped.isascii() and stripped.isdigit():
            val = int(stripped)
            return val if 1 <= val <= MAX_DB_BIGINT else None
    return None


def _sync_tracked_variant_stock_flag(validated_data: dict, request_data, instance=None) -> None:
    """Keep legacy in_stock synced when numeric inventory tracking is active."""
    effective_track = validated_data.get(
        "track_inventory",
        instance.track_inventory if instance is not None else False,
    )
    if not effective_track:
        return
    effective_qty = validated_data.get(
        "stock_quantity",
        instance.stock_quantity if instance is not None else 0,
    )
    if effective_qty <= 0:
        validated_data["in_stock"] = False
    elif "in_stock" not in request_data:
        validated_data["in_stock"] = True


# -----------------------------------------------------------------------------
# Serializers
# -----------------------------------------------------------------------------

class StorePublicSerializer(serializers.ModelSerializer):
    has_khalti = serializers.SerializerMethodField()

    class Meta:
        model = Store
        fields = [
            "slug",
            "name",
            "tagline",
            "category",
            "city",
            "province",
            "currency",
            "theme_preset",
            "logo_url",
            "accent_color",
            "contact_phone",
            "contact_email",
            "support_email",
            "address",
            "story_headline",
            "about_text",
            "banner_url",
            "instagram_url",
            "facebook_url",
            "inside_valley_shipping_minor",
            "outside_valley_shipping_minor",
            "free_shipping_threshold_minor",
            "shipping_configured",
            "has_khalti",
            "cod_enabled",
            "custom_domain",
        ]

    def get_has_khalti(self, obj) -> bool:
        return store_has_khalti_configured(obj)


class CustomerSerializer(serializers.ModelSerializer):
    orders_count = serializers.IntegerField(read_only=True, default=0)
    total_spent_minor = serializers.IntegerField(read_only=True, default=0)
    city = serializers.SerializerMethodField()
    has_account = serializers.SerializerMethodField()

    class Meta:
        model = Customer
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "orders_count",
            "total_spent_minor",
            "city",
            "has_account",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_has_account(self, obj):
        return obj.user_id is not None

    def _get_last_order(self, obj):
        if hasattr(obj, "prefetched_orders"):
            return obj.prefetched_orders[0] if obj.prefetched_orders else None
        if not hasattr(obj, "_cached_last_order"):
            obj._cached_last_order = obj.orders.order_by("-created_at").first()
        return obj._cached_last_order

    def get_city(self, obj):
        last_order = self._get_last_order(obj)
        if last_order and isinstance(last_order.shipping_address_snapshot, dict):
            return (
                last_order.shipping_address_snapshot.get("district")
                or last_order.shipping_address_snapshot.get("city")
                or ""
            )
        return ""

    def to_representation(self, instance):
        data = super().to_representation(instance)
        last_order = self._get_last_order(instance)
        if not data.get("phone") and last_order:
            snap = getattr(last_order, "shipping_address_snapshot", None)
            if isinstance(snap, dict) and snap.get("phone"):
                data["phone"] = snap.get("phone")

        if not data.get("full_name") and last_order:
            snap = getattr(last_order, "shipping_address_snapshot", None)
            if isinstance(snap, dict) and snap.get("recipient_name"):
                data["full_name"] = snap.get("recipient_name")
        return data


class VariantSerializer(StoreScopedSerializerMixin):
    is_low_stock = serializers.BooleanField(read_only=True)
    is_out_of_stock = serializers.BooleanField(read_only=True)

    class Meta:
        model = Variant
        fields = [
            "id",
            "sku",
            "label",
            "weight_grams",
            "price_minor",
            "allow_one_time",
            "in_stock",
            "track_inventory",
            "stock_quantity",
            "low_stock_threshold",
            "is_low_stock",
            "is_out_of_stock",
            "is_active",
            "sort_order",
        ]
        read_only_fields = ["id", "is_low_stock", "is_out_of_stock"]

    def validate_stock_quantity(self, value):
        if value < 0 or value > MAX_DB_POSITIVE_INT:
            raise serializers.ValidationError("Stock quantity must be between 0 and 2,147,483,647.")
        return value

    def validate_low_stock_threshold(self, value):
        if value < 0 or value > MAX_SMALL_INT:
            raise serializers.ValidationError("Low stock threshold must be between 0 and 32,767.")
        return value


class ProductSerializer(StoreScopedSerializerMixin):
    variants = serializers.SerializerMethodField()
    image_url = serializers.CharField(max_length=200, required=False, allow_blank=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "slug",
            "name",
            "description",
            "image_url",
            "attributes",
            "allow_one_time",
            "is_active",
            "sort_order",
            "variants",
        ]
        read_only_fields = ["id"]

    def validate_image_url(self, value):
        cleaned = (value or "").strip()
        if not cleaned:
            return ""
        if cleaned.startswith("/images/") or cleaned.startswith("/uploads/"):
            prefix = "/images/" if cleaned.startswith("/images/") else "/uploads/"
            subpath = cleaned[len(prefix):]
            lower_cleaned = cleaned.lower()
            if (
                not subpath
                or ".." in cleaned
                or "\\" in cleaned
                or cleaned.startswith("//")
                or "%2e" in lower_cleaned
                or "%2f" in lower_cleaned
                or "%5c" in lower_cleaned
                or any(ch in cleaned for ch in '<>"\'`')
                or any(c.isspace() or ord(c) < 32 for c in cleaned)
            ):
                raise serializers.ValidationError("Enter a valid store asset path.")
            return cleaned
        validator = URLValidator(schemes=["http", "https"])
        try:
            validator(cleaned)
        except ValidationError:
            raise serializers.ValidationError("Enter a valid URL or store asset path.")
        return cleaned

    def get_variants(self, obj):
        if hasattr(obj, "prefetched_active_variants"):
            active_variants = obj.prefetched_active_variants
        else:
            active_variants = obj.variants.filter(is_active=True).order_by("sort_order", "price_minor")
        return VariantSerializer(active_variants, many=True).data


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_name_snapshot",
            "variant_label_snapshot",
            "unit_price_minor",
            "quantity",
            "line_total_minor",
        ]
        read_only_fields = ["id"]


class OrderEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderEvent
        fields = [
            "id",
            "from_status",
            "to_status",
            "note",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    events = OrderEventSerializer(many=True, read_only=True)
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    customer_email = serializers.CharField(source="customer.email", read_only=True)
    customer_phone = serializers.CharField(source="customer.phone", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "token",
            "order_number",
            "order_type",
            "status",
            "payment_method",
            "payment_status",
            "payment_ref",
            "is_test",
            "subtotal_minor",
            "shipping_minor",
            "discount_minor",
            "total_minor",
            "currency",
            "shipping_address_snapshot",
            "created_at",
            "items",
            "events",
            "customer_name",
            "customer_email",
            "customer_phone",
        ]
        read_only_fields = ["id", "created_at"]


# -----------------------------------------------------------------------------
# Public Store Views
# -----------------------------------------------------------------------------

class StorePublicSitemapView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        stores = (
            Store.objects.filter(is_active=True)
            .only("slug", "updated_at")
            .order_by("id")
        )
        data = [
            {
                "slug": s.slug,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            }
            for s in stores
        ]
        response = Response({"stores": data})
        response["Cache-Control"] = PUBLIC_STOREFRONT_CACHE_CONTROL
        return response


class StoreDetailView(StorePublicMixin, APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, store_slug):
        response = Response(StorePublicSerializer(self.store).data)
        response["Cache-Control"] = PUBLIC_STOREFRONT_CACHE_CONTROL
        return response


LIST_PAGE_SIZE_DEFAULT = 50
LIST_PAGE_SIZE_MAX = 200


def _page_params(request, default=LIST_PAGE_SIZE_DEFAULT, max_size=LIST_PAGE_SIZE_MAX):
    """Parse ?page= / ?page_size= safely. Garbage falls back to defaults; size is hard-capped."""
    def _int(raw, fallback):
        try:
            value = int(str(raw).strip())
        except (TypeError, ValueError):
            return fallback
        return value

    page = min(max(1, _int(request.query_params.get("page"), 1)), LIST_PAGE_MAX)
    page_size = _int(request.query_params.get("page_size"), default)
    page_size = min(max(1, page_size), max_size)
    return page, page_size, (page - 1) * page_size


def _page_meta(total, page, page_size):
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "has_more": page * page_size < total,
    }


class StoreCatalogView(StorePublicMixin, APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, store_slug):
        q = str(request.query_params.get("q", "")).strip()
        page, page_size, offset = _page_params(request, default=48)
        base_qs = Product.objects.for_store(self.store).filter(is_active=True)
        if q:
            base_qs = base_qs.filter(Q(name__icontains=q) | Q(description__icontains=q))
        active_variants_qs = Variant.objects.filter(is_active=True).order_by("sort_order", "price_minor")
        products = list(
            base_qs.prefetch_related(
                Prefetch("variants", queryset=active_variants_qs, to_attr="prefetched_active_variants")
            ).order_by("sort_order", "id")[offset:offset + page_size]
        )
        # Skip COUNT(*) on page 1 when fewer than a full page came back (common for small stores).
        if offset == 0 and len(products) < page_size:
            total = len(products)
        else:
            total = base_qs.count()
        response = Response({
            "products": ProductSerializer(products, many=True).data,
            "pagination": _page_meta(total, page, page_size),
        })
        response["Cache-Control"] = PUBLIC_STOREFRONT_CACHE_CONTROL
        return response


class StorePublicProductDetailView(StorePublicMixin, APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, store_slug, product_ref):
        active_variants_qs = Variant.objects.filter(is_active=True).order_by("sort_order", "price_minor")
        base_qs = (
            Product.objects.for_store(self.store)
            .filter(is_active=True)
            .prefetch_related(
                Prefetch("variants", queryset=active_variants_qs, to_attr="prefetched_active_variants")
            )
        )
        clean_ref = str(product_ref).strip()
        parsed_id = _parse_db_id(clean_ref)
        if parsed_id is not None:
            product = base_qs.filter(Q(id=parsed_id) | Q(slug__iexact=clean_ref)).first()
        else:
            product = base_qs.filter(slug__iexact=clean_ref).first()
        if not product:
            raise Http404("Product not found.")
        related = list(base_qs.exclude(id=product.id).order_by("sort_order", "id")[:3])
        response = Response({
            "product": ProductSerializer(product).data,
            "related_products": ProductSerializer(related, many=True).data,
        })
        response["Cache-Control"] = PUBLIC_STOREFRONT_CACHE_CONTROL
        return response


class CustomerBootstrapView(StorePublicMixin, APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, store_slug):
        customer = provision_store_customer(self.store, request.user)
        return Response(CustomerSerializer(customer).data, status=status.HTTP_200_OK)


class ShopperOrderListView(StorePublicMixin, APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, store_slug):
        orders = (
            Order.objects.for_store(self.store)
            .filter(customer__user=request.user)
            .select_related("customer")
            .prefetch_related("items", "events")
            .order_by("-created_at")
        )
        return Response(OrderSerializer(orders, many=True).data)


class ShopperOrderDetailView(StorePublicMixin, APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, store_slug, order_id):
        order = (
            Order.objects.for_store(self.store)
            .filter(customer__user=request.user, id=order_id)
            .select_related("customer")
            .prefetch_related("items", "events")
            .first()
        )
        if not order:
            raise Http404("Order not found.")
        response = Response(OrderSerializer(order).data)
        response["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
        return response


class StorePublicOrderDetailView(StorePublicMixin, APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, store_slug, order_id):
        import uuid
        token_param = request.query_params.get('token', '').strip()
        order = None
        base_qs = (
            Order.objects.for_store(self.store)
            .select_related("customer")
            .prefetch_related("items", "events")
        )

        try:
            uuid_token = uuid.UUID(str(order_id))
            order = base_qs.filter(token=uuid_token).first()
        except ValueError:
            oid = _parse_db_id(order_id)
            if oid is not None:
                if token_param:
                    try:
                        param_uuid = uuid.UUID(token_param)
                        order = base_qs.filter(id=oid, token=param_uuid).first()
                    except ValueError:
                        pass
                elif request.user.is_authenticated:
                    order = base_qs.filter(id=oid, customer__user=request.user).first()

        if not order:
            raise Http404('Order not found.')
        data = OrderSerializer(order).data
        response = Response(data)
        response['Cache-Control'] = 'no-store, no-cache, must-revalidate, private'
        return response

def _release_order_discount(store, order) -> bool:
    """Release a previously counted discount redemption when an order fails or is cancelled."""
    if not order.discount_id or not order.discount_redeemed:
        return False
    Discount.objects.select_for_update().for_store(store).filter(id=order.discount_id).first()
    Discount.objects.for_store(store).filter(
        id=order.discount_id,
        used_count__gt=0,
    ).update(used_count=F("used_count") - 1)
    order.discount_redeemed = False
    return True


def _reclaim_order_discount(store, order) -> str | None:
    """Re-claim a discount redemption when retrying payment or switching a failed order to COD."""
    if not order.discount_id or order.discount_redeemed:
        return None
    locked_disc = (
        Discount.objects.select_for_update()
        .for_store(store)
        .filter(id=order.discount_id)
        .first()
    )
    if not locked_disc:
        return "The promo code on this order is no longer valid. Please place a new order."
    ok, reason = locked_disc.check_eligibility(order.subtotal_minor)
    if not ok:
        return f"{reason} Please place a new order."
    Discount.objects.for_store(store).filter(id=locked_disc.id).update(used_count=F("used_count") + 1)
    order.discount_redeemed = True
    return None


def _aggregate_variant_quantities(items_data: list[dict]) -> dict[int, int]:
    """Sum requested quantity per variant_id across duplicate cart entries."""
    qty_by_vid: dict[int, int] = {}
    for it in items_data:
        vid = it["variant_id"]
        qty_by_vid[vid] = qty_by_vid.get(vid, 0) + it["quantity"]
    return qty_by_vid


def _reserve_order_inventory(store, qty_by_variant_id: dict[int, int]) -> tuple[bool, str | None]:
    """
    Lock checkout variants in deterministic ID order inside an active transaction,
    verify stock availability, and atomically decrement tracked stock quantities.
    Returns (any_tracked_deducted, error_message).
    """
    if not qty_by_variant_id:
        return False, None

    sorted_ids = sorted(qty_by_variant_id.keys())
    locked_variants = {
        v.id: v
        for v in Variant.objects.select_for_update()
        .for_store(store)
        .select_related("product")
        .filter(id__in=sorted_ids)
        .order_by("id")
    }

    for vid in sorted_ids:
        v, err = _validate_checkout_variant(locked_variants, vid, requested_qty=qty_by_variant_id[vid])
        if err:
            return False, err

    any_tracked = False
    for vid in sorted_ids:
        v = locked_variants[vid]
        if v.track_inventory:
            any_tracked = True
            v.stock_quantity = max(0, v.stock_quantity - qty_by_variant_id[vid])
            v.in_stock = v.stock_quantity > 0
            v.save(update_fields=["stock_quantity", "in_stock", "updated_at"])

    return any_tracked, None


def _release_order_inventory(store, order) -> bool:
    """Restore previously reserved tracked stock when an order is cancelled or payment fails."""
    if not order.inventory_deducted:
        return False

    qty_by_vid: dict[int, int] = {}
    for item in order.items.all():
        if item.variant_id:
            qty_by_vid[item.variant_id] = qty_by_vid.get(item.variant_id, 0) + item.quantity

    if qty_by_vid:
        sorted_ids = sorted(qty_by_vid.keys())
        locked_variants = (
            Variant.objects.select_for_update()
            .for_store(store)
            .filter(id__in=sorted_ids)
            .order_by("id")
        )
        for v in locked_variants:
            if v.track_inventory:
                v.stock_quantity = min(MAX_DB_POSITIVE_INT, v.stock_quantity + qty_by_vid[v.id])
                if v.stock_quantity > 0:
                    v.in_stock = True
                v.save(update_fields=["stock_quantity", "in_stock", "updated_at"])

    order.inventory_deducted = False
    return True


def _reclaim_order_inventory(store, order) -> str | None:
    """Re-reserve tracked stock when retrying payment or switching a failed order to COD."""
    if order.inventory_deducted:
        return None

    qty_by_vid: dict[int, int] = {}
    for item in order.items.all():
        if item.variant_id:
            qty_by_vid[item.variant_id] = qty_by_vid.get(item.variant_id, 0) + item.quantity

    if not qty_by_vid:
        return None

    deducted, inv_err = _reserve_order_inventory(store, qty_by_vid)
    if inv_err:
        return f"{inv_err} Please place a new order."
    order.inventory_deducted = deducted
    return None


def _release_expired_pending_orders(
    store,
    *,
    expiry_minutes: int | None = None,
    limit: int = 25,
    exclude_order_id: int | None = None,
) -> int:
    """
    Lazy cleanup for abandoned PENDING_PAYMENT orders older than PENDING_PAYMENT_EXPIRY_MINUTES.
    Releases reserved tracked stock and discount usage so attackers cannot lock inventory with unpaid orders.
    """
    minutes = expiry_minutes if expiry_minutes is not None else int(getattr(settings, "PENDING_PAYMENT_EXPIRY_MINUTES", 30))
    cutoff = timezone.now() - timedelta(minutes=max(1, minutes))
    qs = Order.objects.for_store(store).filter(
        status="PENDING_PAYMENT",
        payment_status="UNPAID",
        updated_at__lt=cutoff,
    )
    if exclude_order_id is not None:
        qs = qs.exclude(id=exclude_order_id)
    expired_ids = list(qs.order_by("id").values_list("id", flat=True)[:limit])
    if not expired_ids:
        return 0

    released_count = 0
    locked_orders = (
        Order.objects.select_for_update()
        .for_store(store)
        .filter(id__in=expired_ids, status="PENDING_PAYMENT", payment_status="UNPAID")
        .prefetch_related("items")
        .order_by("id")
    )
    for exp_order in locked_orders:
        exp_order.status = "PAYMENT_FAILED"
        exp_order.payment_status = "FAILED"
        _release_order_discount(store, exp_order)
        _release_order_inventory(store, exp_order)
        exp_order.save(
            update_fields=[
                "status",
                "payment_status",
                "discount_redeemed",
                "inventory_deducted",
                "updated_at",
            ]
        )
        OrderEvent.objects.create(
            store=store,
            order=exp_order,
            from_status="PENDING_PAYMENT",
            to_status="PAYMENT_FAILED",
            note="Payment session expired automatically; reserved stock and promo usage released.",
            actor=None,
        )
        released_count += 1
    return released_count


class StorePublicOrderPayView(StorePublicMixin, APIView):
    """
    Allows a shopper holding a valid unguessable order access token (e.g. from a
    pay-per-delivery renewal link or failed Khalti return) to pay via Khalti or confirm COD.
    """
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_order_pay"
    atomic_requests = False

    def post(self, request, store_slug, order_id):
        import uuid
        token_param = str(
            request.data.get("token") or request.query_params.get("token") or ""
        ).strip()

        payment_method = str(request.data.get("payment_method", "KHALTI")).strip().upper()
        if payment_method not in ["KHALTI", "COD"]:
            return Response(
                {"error": "Invalid payment method. Choose KHALTI or COD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if payment_method == "COD" and not self.store.cod_enabled:
            return Response(
                {"error": "Cash on Delivery is currently disabled for this store. Please pay via Khalti."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if payment_method == "KHALTI":
            _, _, khalti_cfg_err = resolve_khalti_initiation_config(self.store)
            if khalti_cfg_err:
                return Response({"error": khalti_cfg_err}, status=status.HTTP_400_BAD_REQUEST)

        # Phase 1: lock order, validate state, claim discount/inventory, and release DB locks before HTTP I/O.
        with TenantDatabaseContext(self.store.id):
            order = None
            qs = Order.objects.for_store(self.store).select_for_update()
            try:
                uuid_token = uuid.UUID(str(order_id))
                order = qs.filter(token=uuid_token).first()
            except ValueError:
                oid = _parse_db_id(order_id)
                if oid is not None:
                    if token_param:
                        try:
                            param_uuid = uuid.UUID(token_param)
                            order = qs.filter(id=oid, token=param_uuid).first()
                        except ValueError:
                            pass
                    elif request.user.is_authenticated:
                        order = qs.filter(id=oid, customer__user=request.user).first()

            if not order:
                raise Http404("Order not found.")

            if order.payment_status == "PAID" or order.status not in ["PENDING_PAYMENT", "PAYMENT_FAILED"]:
                return Response(
                    {"error": "This order does not have a pending payment balance."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            _release_expired_pending_orders(self.store, exclude_order_id=order.id)
            promo_err = _reclaim_order_discount(self.store, order)
            if promo_err:
                transaction.set_rollback(True)
                return Response({"error": promo_err}, status=status.HTTP_400_BAD_REQUEST)
            inv_err = _reclaim_order_inventory(self.store, order)
            if inv_err:
                transaction.set_rollback(True)
                return Response({"error": inv_err}, status=status.HTTP_400_BAD_REQUEST)

            if payment_method == "COD":
                old_status = order.status
                order.status = "CONFIRMED"
                order.payment_method = "COD"
                order.payment_status = "COD_PENDING"
                order.save(
                    update_fields=[
                        "status",
                        "payment_method",
                        "payment_status",
                        "discount_redeemed",
                        "inventory_deducted",
                        "updated_at",
                    ]
                )

                OrderEvent.objects.create(
                    store=self.store,
                    order=order,
                    from_status=old_status,
                    to_status="CONFIRMED",
                    note="Order confirmed via Cash on Delivery.",
                    actor=request.user if request.user.is_authenticated else None,
                )

                return Response({
                    "order_id": order.id,
                    "token": str(order.token),
                    "order_number": order.order_number,
                    "status": order.status,
                    "payment_method": "COD",
                    "payment_status": order.payment_status,
                    "total_minor": order.total_minor,
                })

            prev_status = order.status
            order.payment_method = "KHALTI"
            order.payment_status = "UNPAID"
            order.status = "PENDING_PAYMENT"
            order.save(
                update_fields=[
                    "payment_method",
                    "payment_status",
                    "status",
                    "discount_redeemed",
                    "inventory_deducted",
                    "updated_at",
                ]
            )

            snap = order.shipping_address_snapshot or {}
            recipient_name = snap.get("recipient_name") or order.customer.full_name or "Shopper"
            phone = snap.get("phone") or order.customer.phone or "9800000000"
            customer_email = order.customer.email
            order_id_val = order.id

            khalti_body = _build_khalti_initiate_body(
                request=request,
                store=self.store,
                order=order,
                purchase_order_name=f"{self.store.name} Order {order.order_number}",
                recipient_name=recipient_name,
                customer_email=customer_email,
                phone=phone,
            )

        # Outbound Khalti call strictly outside any DB transaction/lock.
        try:
            pidx, payment_url, is_mock, gw_err = initiate_khalti_epayment(
                store=self.store,
                order=order,
                khalti_body=khalti_body,
            )
        except Exception:
            with TenantDatabaseContext(self.store.id):
                locked_order = Order.objects.for_store(self.store).select_for_update().filter(id=order_id_val).first()
                if (
                    locked_order
                    and locked_order.status == "PENDING_PAYMENT"
                    and locked_order.payment_status == "UNPAID"
                ):
                    _release_order_discount(self.store, locked_order)
                    _release_order_inventory(self.store, locked_order)
                    locked_order.status = "PAYMENT_FAILED"
                    locked_order.payment_status = "FAILED"
                    locked_order.save(
                        update_fields=[
                            "status",
                            "payment_status",
                            "discount_redeemed",
                            "inventory_deducted",
                            "updated_at",
                        ]
                    )
            raise

        # Phase 2: persist Khalti reference or release reservation on gateway error.
        with TenantDatabaseContext(self.store.id):
            locked_order = Order.objects.for_store(self.store).select_for_update().filter(id=order_id_val).first()
            if (
                not locked_order
                or locked_order.status != "PENDING_PAYMENT"
                or locked_order.payment_status != "UNPAID"
            ):
                return Response(
                    {
                        "error": "Order payment state changed while contacting Khalti.",
                        "order_id": order_id_val,
                        "status": locked_order.status if locked_order else None,
                        "payment_status": locked_order.payment_status if locked_order else None,
                    },
                    status=status.HTTP_409_CONFLICT,
                )
            if gw_err or not pidx or not payment_url:
                _release_order_discount(self.store, locked_order)
                _release_order_inventory(self.store, locked_order)
                locked_order.status = "PAYMENT_FAILED"
                locked_order.payment_status = "FAILED"
                locked_order.save(
                    update_fields=[
                        "status",
                        "payment_status",
                        "discount_redeemed",
                        "inventory_deducted",
                        "updated_at",
                    ]
                )
                OrderEvent.objects.create(
                    store=self.store,
                    order=locked_order,
                    from_status="PENDING_PAYMENT",
                    to_status="PAYMENT_FAILED",
                    note="Khalti payment initiation failed; reservation released.",
                    actor=request.user if request.user.is_authenticated else None,
                )
                return Response(
                    {"error": gw_err or "Unable to reach Khalti payment gateway. Please try again shortly."},
                    status=status.HTTP_502_BAD_GATEWAY,
                )

            locked_order.payment_ref = pidx
            locked_order.is_test = bool(is_mock or self.store.khalti_mode != "LIVE")
            locked_order.save(update_fields=["payment_ref", "is_test", "updated_at"])
            OrderEvent.objects.create(
                store=self.store,
                order=locked_order,
                from_status=prev_status,
                to_status="PENDING_PAYMENT",
                note="Khalti payment retry initiated.",
                actor=request.user if request.user.is_authenticated else None,
            )

            payload = {
                "order_id": locked_order.id,
                "token": str(locked_order.token),
                "order_number": locked_order.order_number,
                "pidx": pidx,
                "payment_url": payment_url,
                "status": locked_order.status,
                "is_test": locked_order.is_test,
            }
            if is_mock:
                payload["is_mock"] = True
            return Response(payload)


def _parse_positive_int(raw_val, max_val=MAX_DB_POSITIVE_INT):
    """Parse a positive integer (1..max_val) without accepting booleans or fractional values."""
    if raw_val is None or isinstance(raw_val, bool):
        return None
    if isinstance(raw_val, float):
        if not math.isfinite(raw_val) or not raw_val.is_integer():
            return None
        val = int(raw_val)
    elif isinstance(raw_val, int):
        val = raw_val
    elif isinstance(raw_val, str):
        stripped = raw_val.strip()
        if not stripped:
            return None
        try:
            val = int(stripped)
        except ValueError:
            return None
    else:
        return None
    return val if 1 <= val <= max_val else None


def _parse_checkout_items(raw_items):
    """Validate and normalize checkout line items so malformed payloads yield HTTP 400."""
    if raw_items is None or raw_items == []:
        return None, "Cart is empty."
    if not isinstance(raw_items, list):
        return None, "Invalid cart items format."
    if len(raw_items) > MAX_CHECKOUT_ITEMS:
        return None, f"Too many items in cart (maximum {MAX_CHECKOUT_ITEMS})."

    parsed_items = []
    for it in raw_items:
        if not isinstance(it, dict):
            return None, "Each cart item must be an object with variant_id and quantity."
        vid = _parse_positive_int(it.get("variant_id"), max_val=MAX_DB_POSITIVE_INT)
        if vid is None:
            return None, "Invalid variant_id in cart items."
        raw_qty = it["quantity"] if "quantity" in it else 1
        qty = _parse_positive_int(raw_qty, max_val=MAX_CHECKOUT_ITEM_QUANTITY)
        if qty is None:
            return None, "Item quantity must be a positive integer."
        parsed_items.append({"variant_id": vid, "quantity": qty})

    return parsed_items, None


def _validate_checkout_variant(variants: dict[int, Variant], v_id, requested_qty: int | None = None):
    """Ensure a checkout line item refers to an active, in-stock variant with enough stock."""
    v = variants.get(v_id)
    if not v:
        return None, f"Product variant {v_id} not available in this store."
    if not v.is_active or not v.product.is_active:
        return None, f"{v.product.name} ({v.label}) is no longer available in this store."
    if not v.in_stock:
        return None, f"{v.product.name} ({v.label}) is currently out of stock."
    if v.track_inventory:
        if v.stock_quantity <= 0:
            return None, f"{v.product.name} ({v.label}) is currently out of stock."
        if requested_qty is not None and requested_qty > v.stock_quantity:
            return (
                None,
                f"Only {v.stock_quantity} left in stock for {v.product.name} ({v.label}).",
            )
    return v, None


class StoreCheckoutQuoteView(StorePublicMixin, APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "checkout_quote"

    def post(self, request, store_slug):
        if not isinstance(request.data, dict):
            return Response({"error": "Invalid request payload."}, status=status.HTTP_400_BAD_REQUEST)

        items_data, items_err = _parse_checkout_items(request.data.get("items"))
        if items_err:
            return Response({"error": items_err}, status=status.HTTP_400_BAD_REQUEST)

        _release_expired_pending_orders(self.store)

        qty_by_variant_id = _aggregate_variant_quantities(items_data)
        variant_ids = list(qty_by_variant_id.keys())
        variants = {
            v.id: v
            for v in Variant.objects.for_store(self.store)
            .select_related("product")
            .filter(id__in=variant_ids)
        }

        subtotal_minor = 0
        computed_items = []

        for it in items_data:
            v, variant_err = _validate_checkout_variant(
                variants,
                it["variant_id"],
                requested_qty=qty_by_variant_id[it["variant_id"]],
            )
            if variant_err:
                return Response(
                    {"error": variant_err},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            quantity = it["quantity"]
            unit_price = v.price_minor
            line_total = unit_price * quantity
            if line_total > MAX_DB_POSITIVE_INT or subtotal_minor + line_total > MAX_DB_POSITIVE_INT:
                return Response(
                    {"error": "Order total exceeds maximum supported amount."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            subtotal_minor += line_total
            computed_items.append({
                "variant_id": v.id,
                "product_name": v.product.name,
                "variant_label": v.label,
                "unit_price_minor": unit_price,
                "quantity": quantity,
                "line_total_minor": line_total,
            })

        district = str(request.data.get("district", "")).strip().lower()
        inside_valley_districts = {"kathmandu", "lalitpur", "bhaktapur"}

        if district in inside_valley_districts:
            shipping_minor = self.store.inside_valley_shipping_minor
        else:
            shipping_minor = self.store.outside_valley_shipping_minor

        is_free_shipping = False
        if self.store.free_shipping_threshold_minor and subtotal_minor >= self.store.free_shipping_threshold_minor:
            shipping_minor = 0
            is_free_shipping = True

        discount_minor = 0
        applied_discount_code = None
        raw_discount_code = str(request.data.get("discount_code") or "").strip().upper()
        if raw_discount_code:
            disc = Discount.objects.for_store(self.store).filter(code__iexact=raw_discount_code).first()
            if not disc:
                return Response(
                    {"error": f"Promo code '{raw_discount_code}' is not valid for this store."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            ok, reason = disc.check_eligibility(subtotal_minor)
            if not ok:
                return Response({"error": reason}, status=status.HTTP_400_BAD_REQUEST)
            discount_minor = disc.compute_discount_minor(subtotal_minor)
            applied_discount_code = disc.code

        total_minor = max(0, subtotal_minor - discount_minor) + shipping_minor
        if total_minor > MAX_DB_POSITIVE_INT:
            return Response(
                {"error": "Order total exceeds maximum supported amount."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            "subtotal_minor": subtotal_minor,
            "shipping_minor": shipping_minor,
            "discount_minor": discount_minor,
            "discount_code": applied_discount_code,
            "total_minor": total_minor,
            "is_free_shipping": is_free_shipping,
            "currency": self.store.currency,
            "items": computed_items,
        })


class StoreCheckoutPlaceView(StorePublicMixin, APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "checkout_place"
    atomic_requests = False

    def post(self, request, store_slug):
        if not isinstance(request.data, dict):
            return Response({"error": "Invalid request payload."}, status=status.HTTP_400_BAD_REQUEST)

        items_data, items_err = _parse_checkout_items(request.data.get("items"))
        if items_err:
            return Response({"error": items_err}, status=status.HTTP_400_BAD_REQUEST)

        shipping_address = request.data.get("shipping_address")
        if not isinstance(shipping_address, dict):
            return Response({"error": "Valid shipping address required."}, status=status.HTTP_400_BAD_REQUEST)

        recipient_name = str(shipping_address.get("recipient_name", "")).strip()
        phone = str(shipping_address.get("phone", "")).strip()
        district = str(shipping_address.get("district", "")).strip()
        municipality = str(shipping_address.get("municipality", "")).strip()
        ward_raw = str(shipping_address.get("ward", "")).strip()
        street_landmark = str(
            shipping_address.get("street_landmark")
            or shipping_address.get("tole")
            or ""
        ).strip()

        if not recipient_name or not phone or not district:
            return Response(
                {"error": "Recipient name, phone number, and district are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not municipality:
            return Response(
                {"error": "Municipality / Palika is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            ward_num = int(ward_raw)
        except (TypeError, ValueError):
            ward_num = 0
        if ward_num < 1 or ward_num > 35:
            return Response(
                {"error": "Enter a valid Ward No. between 1 and 35."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not street_landmark:
            return Response(
                {"error": "Nearest Chowk / Landmark address is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        import re
        if not re.match(r"^9[78]\d{8}$", phone):
            return Response(
                {"error": "Please enter a valid 10-digit Nepali mobile number starting with 98 or 97."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        customer_email = str(
            request.data.get("customer_email")
            or request.data.get("email")
            or shipping_address.get("email")
            or (request.user.email if getattr(request.user, "is_authenticated", False) else "")
            or ""
        ).strip().lower()

        if not customer_email:
            return Response(
                {"error": "Customer email is required for order confirmation."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(customer_email) > 254:
            return Response(
                {"error": "Please enter a valid email address."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            validate_email(customer_email)
        except ValidationError:
            return Response(
                {"error": "Please enter a valid email address."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        payment_method = str(request.data.get("payment_method", "KHALTI")).strip().upper()
        if payment_method not in ["KHALTI", "COD"]:
            return Response({"error": "Invalid payment method. Choose KHALTI or COD."}, status=status.HTTP_400_BAD_REQUEST)

        if payment_method == "COD" and not self.store.cod_enabled:
            return Response(
                {"error": "Cash on Delivery is currently disabled for this store. Please pay via Khalti."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if payment_method == "KHALTI":
            _, _, khalti_cfg_err = resolve_khalti_initiation_config(self.store)
            if khalti_cfg_err:
                return Response({"error": khalti_cfg_err}, status=status.HTTP_400_BAD_REQUEST)

        user_email_norm = (
            request.user.email.strip().lower()
            if getattr(request.user, "is_authenticated", False) and request.user.email
            else None
        )

        # Phase 1: provision customer, release expired holds, validate/reserve stock & discount, and create Order.
        # DB transaction closes and releases all row locks before any Khalti network call begins.
        with TenantDatabaseContext(self.store.id):
            _release_expired_pending_orders(self.store)

            if user_email_norm and customer_email == user_email_norm:
                customer = provision_store_customer(
                    self.store,
                    request.user,
                    full_name=recipient_name,
                    phone=phone,
                )
            else:
                customer, _ = Customer.objects.for_store(self.store).get_or_create(
                    store=self.store,
                    email=customer_email,
                    defaults={"full_name": recipient_name, "phone": phone},
                )
                # Only backfill missing profile fields on unlinked guest records;
                # never let unauthenticated guest checkout mutate a user-linked Customer profile.
                if customer.user_id is None:
                    if not customer.phone and phone:
                        customer.phone = phone
                        customer.save(update_fields=["phone"])
                    if not customer.full_name and recipient_name:
                        customer.full_name = recipient_name
                        customer.save(update_fields=["full_name"])

            customer_email_val = customer.email
            qty_by_variant_id = _aggregate_variant_quantities(items_data)
            variant_ids = list(qty_by_variant_id.keys())
            variants = {
                v.id: v
                for v in Variant.objects.for_store(self.store)
                .select_related("product")
                .filter(id__in=variant_ids)
            }

            subtotal_minor = 0
            order_items_to_create = []

            for it in items_data:
                v, variant_err = _validate_checkout_variant(
                    variants,
                    it["variant_id"],
                    requested_qty=qty_by_variant_id[it["variant_id"]],
                )
                if variant_err:
                    transaction.set_rollback(True)
                    return Response(
                        {"error": variant_err},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                quantity = it["quantity"]
                unit_price = v.price_minor
                line_total = unit_price * quantity
                if line_total > MAX_DB_POSITIVE_INT or subtotal_minor + line_total > MAX_DB_POSITIVE_INT:
                    transaction.set_rollback(True)
                    return Response(
                        {"error": "Order total exceeds maximum supported amount."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                variant_label = v.label

                subtotal_minor += line_total
                order_items_to_create.append({
                    "variant": v,
                    "product_name_snapshot": v.product.name,
                    "variant_label_snapshot": variant_label,
                    "unit_price_minor": unit_price,
                    "quantity": quantity,
                    "line_total_minor": line_total,
                })

            inside_valley_districts = {"kathmandu", "lalitpur", "bhaktapur"}
            if district.lower() in inside_valley_districts:
                shipping_minor = self.store.inside_valley_shipping_minor
            else:
                shipping_minor = self.store.outside_valley_shipping_minor

            if self.store.free_shipping_threshold_minor and subtotal_minor >= self.store.free_shipping_threshold_minor:
                shipping_minor = 0

            raw_discount_code = str(request.data.get("discount_code") or "").strip().upper()
            disc_candidate = None
            if raw_discount_code:
                disc_candidate = Discount.objects.for_store(self.store).filter(code__iexact=raw_discount_code).first()
                if not disc_candidate:
                    transaction.set_rollback(True)
                    return Response(
                        {"error": f"Promo code '{raw_discount_code}' is not valid for this store."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                ok, reason = disc_candidate.check_eligibility(subtotal_minor)
                if not ok:
                    transaction.set_rollback(True)
                    return Response({"error": reason}, status=status.HTTP_400_BAD_REQUEST)

            prefix = f"{self.store.slug[:2].upper()}-{timezone.now().year}"
            discount_minor = 0
            applied_promo_note = ""
            applied_discount = None
            if disc_candidate is not None:
                locked_disc = Discount.objects.select_for_update().for_store(self.store).filter(id=disc_candidate.id).first()
                if not locked_disc:
                    transaction.set_rollback(True)
                    return Response({"error": "Promo code is no longer valid."}, status=status.HTTP_400_BAD_REQUEST)
                ok, reason = locked_disc.check_eligibility(subtotal_minor)
                if not ok:
                    transaction.set_rollback(True)
                    return Response({"error": reason}, status=status.HTTP_400_BAD_REQUEST)
                discount_minor = locked_disc.compute_discount_minor(subtotal_minor)
                applied_discount = locked_disc
                applied_promo_note = f" (Promo: {locked_disc.code})"

            total_minor = max(0, subtotal_minor - discount_minor) + shipping_minor
            if total_minor > MAX_DB_POSITIVE_INT:
                transaction.set_rollback(True)
                return Response(
                    {"error": "Order total exceeds maximum supported amount."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if applied_discount is not None:
                Discount.objects.for_store(self.store).filter(id=applied_discount.id).update(used_count=F("used_count") + 1)

            inventory_deducted, inv_err = _reserve_order_inventory(self.store, qty_by_variant_id)
            if inv_err:
                transaction.set_rollback(True)
                return Response({"error": inv_err}, status=status.HTTP_400_BAD_REQUEST)

            count = Order.objects.for_store(self.store).count() + 1
            order_number = f"#{prefix}-{count:04d}"
            while Order.objects.filter(store=self.store, order_number=order_number).exists():
                count += 1
                order_number = f"#{prefix}-{count:04d}"

            initial_status = "CONFIRMED" if payment_method == "COD" else "PENDING_PAYMENT"
            initial_payment_status = "COD_PENDING" if payment_method == "COD" else "UNPAID"

            order = Order.objects.create(
                store=self.store,
                customer=customer,
                order_number=order_number,
                order_type="ONE_TIME",
                status=initial_status,
                payment_method=payment_method,
                payment_status=initial_payment_status,
                subtotal_minor=subtotal_minor,
                shipping_minor=shipping_minor,
                discount_minor=discount_minor,
                discount=applied_discount,
                discount_redeemed=(applied_discount is not None),
                inventory_deducted=inventory_deducted,
                total_minor=total_minor,
                currency=self.store.currency,
                shipping_address_snapshot=shipping_address,
                is_test=(self.store.khalti_mode != "LIVE"),
            )

            OrderItem.objects.bulk_create([
                OrderItem(
                    store=self.store,
                    order=order,
                    variant=item_info["variant"],
                    product_name_snapshot=item_info["product_name_snapshot"],
                    variant_label_snapshot=item_info["variant_label_snapshot"],
                    unit_price_minor=item_info["unit_price_minor"],
                    quantity=item_info["quantity"],
                    line_total_minor=item_info["line_total_minor"],
                )
                for item_info in order_items_to_create
            ])

            OrderEvent.objects.create(
                store=self.store,
                order=order,
                from_status="",
                to_status=initial_status,
                note=f"Order placed via {payment_method}{applied_promo_note}",
                actor=request.user if request.user.is_authenticated else None,
            )

            if payment_method == "COD":
                return Response({
                    "order_id": order.id,
                    "token": str(order.token),
                    "order_number": order.order_number,
                    "status": order.status,
                    "payment_method": "COD",
                    "payment_status": order.payment_status,
                    "total_minor": order.total_minor,
                }, status=status.HTTP_201_CREATED)

            order_id_val = order.id
            order_token_str = str(order.token)
            order_number_val = order.order_number
            order_status_val = order.status
            order_is_test_val = order.is_test

            khalti_body = _build_khalti_initiate_body(
                request=request,
                store=self.store,
                order=order,
                purchase_order_name=f"{self.store.name} Order {order.order_number}",
                recipient_name=recipient_name,
                customer_email=customer_email_val,
                phone=phone,
            )

        # Outbound Khalti call strictly outside any DB transaction/lock.
        try:
            pidx, payment_url, is_mock, gw_err = initiate_khalti_epayment(
                store=self.store,
                order=order,
                khalti_body=khalti_body,
            )
        except Exception:
            with TenantDatabaseContext(self.store.id):
                locked_order = Order.objects.for_store(self.store).select_for_update().filter(id=order_id_val).first()
                if (
                    locked_order
                    and locked_order.status == "PENDING_PAYMENT"
                    and locked_order.payment_status == "UNPAID"
                ):
                    _release_order_discount(self.store, locked_order)
                    _release_order_inventory(self.store, locked_order)
                    locked_order.delete()
            raise

        # Phase 2: attach payment reference or release reservation & delete draft order on failure.
        with TenantDatabaseContext(self.store.id):
            locked_order = Order.objects.for_store(self.store).select_for_update().filter(id=order_id_val).first()
            if (
                not locked_order
                or locked_order.status != "PENDING_PAYMENT"
                or locked_order.payment_status != "UNPAID"
            ):
                return Response(
                    {
                        "error": "Order payment state changed while contacting Khalti.",
                        "order_id": order_id_val,
                        "status": locked_order.status if locked_order else None,
                        "payment_status": locked_order.payment_status if locked_order else None,
                    },
                    status=status.HTTP_409_CONFLICT,
                )
            if gw_err or not pidx or not payment_url:
                _release_order_discount(self.store, locked_order)
                _release_order_inventory(self.store, locked_order)
                locked_order.delete()
                return Response(
                    {"error": gw_err or "Unable to reach Khalti payment gateway. Please try again shortly."},
                    status=status.HTTP_502_BAD_GATEWAY,
                )

            locked_order.payment_ref = pidx
            if is_mock:
                locked_order.is_test = True
                locked_order.save(update_fields=["payment_ref", "is_test"])
                order_is_test_val = True
            else:
                locked_order.save(update_fields=["payment_ref"])

        payload = {
            "order_id": order_id_val,
            "token": order_token_str,
            "order_number": order_number_val,
            "pidx": pidx,
            "payment_url": payment_url,
            "status": order_status_val,
            "is_test": order_is_test_val,
        }
        if is_mock:
            payload["is_mock"] = True
        return Response(payload, status=status.HTTP_201_CREATED)


class StoreKhaltiVerifyView(StorePublicMixin, APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "khalti_verify"
    atomic_requests = False

    _FAILURE_REASON_MAP = {
        KHALTI_STATE_CANCELED: (
            "Khalti payment verification failed (User canceled).",
            "Payment was canceled on Khalti.",
            "canceled",
        ),
        KHALTI_STATE_EXPIRED: (
            "Khalti payment verification failed (Expired).",
            "Payment session expired.",
            "expired",
        ),
        KHALTI_STATE_REFUNDED: (
            "Khalti payment verification failed (Refunded).",
            "Payment was refunded and cannot complete this order.",
            "refunded",
        ),
    }

    def _mark_payment_failed(self, order, *, actor, note: str, error_msg: str, reason: str) -> Response:
        prev_status = order.status
        order.status = "PAYMENT_FAILED"
        order.payment_status = "FAILED"
        _release_order_discount(self.store, order)
        _release_order_inventory(self.store, order)
        order.save(
            update_fields=[
                "status",
                "payment_status",
                "discount_redeemed",
                "inventory_deducted",
                "updated_at",
            ]
        )

        OrderEvent.objects.create(
            store=self.store,
            order=order,
            from_status=prev_status,
            to_status="PAYMENT_FAILED",
            note=note,
            actor=actor,
        )

        return Response(
            {
                "error": error_msg,
                "state": "failed",
                "reason": reason,
                "order_id": order.id,
                "token": str(order.token),
                "payment_status": order.payment_status,
                "status": order.status,
                "is_test": order.is_test,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    def post(self, request, store_slug):
        pidx = str(request.data.get("pidx", "")).strip()
        raw_order_id = request.data.get("order_id") or request.data.get("purchase_order_id")

        if not pidx or not raw_order_id:
            return Response(
                {"error": "pidx and order_id are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        oid = _parse_db_id(raw_order_id)
        if oid is None:
            return Response(
                {"error": "Invalid order_id."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        actor = request.user if request.user.is_authenticated else None

        # Phase 1: short read outside row lock to validate reference and check idempotency.
        with TenantDatabaseContext(self.store.id):
            order = Order.objects.for_store(self.store).filter(id=oid).first()
            if not order:
                raise Http404("Order not found for this store.")

            if not order.payment_ref or pidx != order.payment_ref:
                return Response(
                    {"error": "Payment reference does not match this order."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if order.payment_status == "PAID":
                return Response({
                    "success": True,
                    "order_id": order.id,
                    "token": str(order.token),
                    "order_number": order.order_number,
                    "status": order.status,
                    "payment_status": order.payment_status,
                    "is_test": order.is_test,
                })

            if order.payment_method != "KHALTI" or order.payment_status != "UNPAID" or order.status != "PENDING_PAYMENT":
                payload = {
                    "error": "This order is not awaiting Khalti payment verification.",
                    "state": "failed",
                    "order_id": order.id,
                    "payment_status": order.payment_status,
                    "status": order.status,
                    "is_test": order.is_test,
                }
                if order.payment_method == "KHALTI":
                    payload["token"] = str(order.token)
                return Response(payload, status=status.HTTP_409_CONFLICT)

            expected_pidx = order.payment_ref
            expected_total_minor = order.total_minor

        # Outbound Khalti lookup strictly outside any DB transaction/lock.
        result = verify_khalti_epayment(
            store=self.store,
            pidx=pidx,
            expected_pidx=expected_pidx,
            mock_amount_paisa=expected_total_minor,
        )

        # Phase 2: lock order row and apply state transition atomically.
        with TenantDatabaseContext(self.store.id):
            order = Order.objects.for_store(self.store).select_for_update().filter(id=oid).first()
            if not order:
                raise Http404("Order not found for this store.")

            if not order.payment_ref or pidx != order.payment_ref:
                return Response(
                    {"error": "Payment reference does not match this order."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if order.payment_status == "PAID":
                return Response({
                    "success": True,
                    "order_id": order.id,
                    "token": str(order.token),
                    "order_number": order.order_number,
                    "status": order.status,
                    "payment_status": order.payment_status,
                    "is_test": order.is_test,
                })

            if order.payment_method != "KHALTI" or order.payment_status != "UNPAID" or order.status != "PENDING_PAYMENT":
                payload = {
                    "error": "This order is not awaiting Khalti payment verification.",
                    "state": "failed",
                    "order_id": order.id,
                    "payment_status": order.payment_status,
                    "status": order.status,
                    "is_test": order.is_test,
                }
                if order.payment_method == "KHALTI":
                    payload["token"] = str(order.token)
                return Response(payload, status=status.HTTP_409_CONFLICT)

            if result.state == KHALTI_STATE_COMPLETED:
                if result.total_amount_paisa != order.total_minor:
                    khalti_logger.warning(
                        "Khalti payment amount mismatch: store_id=%s order_id=%s expected_paisa=%s received_paisa=%s",
                        self.store.id,
                        order.id,
                        order.total_minor,
                        result.total_amount_paisa,
                    )
                    return self._mark_payment_failed(
                        order,
                        actor=actor,
                        note=(
                            f"Khalti payment verification failed (amount mismatch: "
                            f"expected {order.total_minor} paisa, received {result.total_amount_paisa} paisa)."
                        ),
                        error_msg="Payment amount mismatch.",
                        reason="amount_mismatch",
                    )

                prev_status = order.status
                order.status = "PAID"
                order.payment_status = "PAID"
                order.save(update_fields=["status", "payment_status", "updated_at"])

                mode_label = "Khalti Live" if self.store.khalti_mode == "LIVE" else "Khalti Sandbox"
                txn_suffix = f" Transaction ID: {result.transaction_id}." if result.transaction_id else ""
                OrderEvent.objects.create(
                    store=self.store,
                    order=order,
                    from_status=prev_status,
                    to_status="PAID",
                    note=f"Payment verified via {mode_label}.{txn_suffix}",
                    actor=actor,
                )

                return Response({
                    "success": True,
                    "order_id": order.id,
                    "token": str(order.token),
                    "order_number": order.order_number,
                    "status": order.status,
                    "payment_status": order.payment_status,
                    "is_test": order.is_test,
                })

            if result.state == KHALTI_STATE_PENDING:
                return Response(
                    {
                        "success": False,
                        "state": "pending",
                        "order_id": order.id,
                        "token": str(order.token),
                        "order_number": order.order_number,
                        "status": order.status,
                        "payment_status": order.payment_status,
                        "is_test": order.is_test,
                    },
                    status=status.HTTP_202_ACCEPTED,
                )

            if result.state in self._FAILURE_REASON_MAP:
                note, error_msg, reason = self._FAILURE_REASON_MAP[result.state]
                return self._mark_payment_failed(
                    order,
                    actor=actor,
                    note=note,
                    error_msg=error_msg,
                    reason=reason,
                )

            if result.state == KHALTI_STATE_REJECTED:
                reason_detail = result.error or "Payment verification rejected."
                return self._mark_payment_failed(
                    order,
                    actor=actor,
                    note=f"Khalti payment verification failed ({reason_detail}).",
                    error_msg=reason_detail,
                    reason="rejected",
                )

            return Response(
                {
                    "error": result.error or "Could not reach Khalti to verify payment.",
                    "state": "error",
                    "order_id": order.id,
                    "token": str(order.token),
                    "is_test": order.is_test,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )


# -----------------------------------------------------------------------------
# Merchant Console Views
# -----------------------------------------------------------------------------

class MerchantStoreOverviewView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug):
        now = timezone.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        seven_days_start = (now - timedelta(days=6)).replace(hour=0, minute=0, second=0, microsecond=0)

        orders_qs = Order.objects.for_store(self.store)
        valid_order_q = ~Q(status__in=["CANCELLED", "PAYMENT_FAILED"]) & ~(
            Q(status="PENDING_PAYMENT") & ~Q(payment_status="PAID")
        )
        paid_revenue_q = Q(payment_status="PAID") & ~Q(status__in=["CANCELLED", "PAYMENT_FAILED"])
        valid_orders_qs = orders_qs.filter(valid_order_q)

        orders_agg = orders_qs.aggregate(
            orders_count=Count("id", filter=valid_order_q),
            revenue_minor=Sum("total_minor", filter=paid_revenue_q),
            today_orders_count=Count("id", filter=Q(created_at__gte=today_start) & valid_order_q),
            today_sales_minor=Sum("total_minor", filter=Q(created_at__gte=today_start) & valid_order_q),
            pending_fulfillment_count=Count("id", filter=Q(status__in=["CONFIRMED", "PAID", "PROCESSING"])),
            cod_pending_minor=Sum(
                "total_minor",
                filter=Q(payment_status="COD_PENDING") & ~Q(status__in=["CANCELLED", "PAYMENT_FAILED"]),
            ),
        )
        orders_count = orders_agg["orders_count"] or 0
        revenue_minor = orders_agg["revenue_minor"] or 0
        today_orders_count = orders_agg["today_orders_count"] or 0
        today_sales_minor = orders_agg["today_sales_minor"] or 0
        pending_fulfillment_count = orders_agg["pending_fulfillment_count"] or 0
        cod_pending_minor = orders_agg["cod_pending_minor"] or 0

        products_count = Product.objects.for_store(self.store).filter(is_active=True).count()
        customers_count = Customer.objects.for_store(self.store).count()
        active_discounts_count = Discount.objects.for_store(self.store).filter(
            is_active=True
        ).count()
        inventory_agg = Variant.objects.for_store(self.store).filter(
            is_active=True,
            product__is_active=True,
        ).aggregate(
            low_stock_variants_count=Count(
                "id",
                filter=Q(
                    track_inventory=True,
                    stock_quantity__gt=0,
                    stock_quantity__lte=F("low_stock_threshold"),
                ),
            ),
            out_of_stock_variants_count=Count(
                "id",
                filter=Q(in_stock=False) | Q(track_inventory=True, stock_quantity=0),
            ),
        )
        low_stock_variants_count = inventory_agg["low_stock_variants_count"] or 0
        out_of_stock_variants_count = inventory_agg["out_of_stock_variants_count"] or 0

        # 7-day daily revenue & order count series (single query)
        daily_buckets = {}
        for offset in range(7):
            d = (seven_days_start + timedelta(days=offset)).date()
            daily_buckets[d.isoformat()] = {
                "date": d.isoformat(),
                "label": d.strftime("%b %d"),
                "revenue_minor": 0,
                "orders_count": 0,
            }
        recent_7d_rows = list(
            valid_orders_qs.filter(created_at__gte=seven_days_start).values(
                "created_at", "total_minor"
            )
        )
        for row in recent_7d_rows:
            dt_key = timezone.localtime(row["created_at"]).date().isoformat()
            if dt_key in daily_buckets:
                daily_buckets[dt_key]["revenue_minor"] += row["total_minor"] or 0
                daily_buckets[dt_key]["orders_count"] += 1

        recent_orders_qs = (
            orders_qs.select_related("customer").order_by("-created_at")[:5]
        )
        recent_orders = [
            {
                "id": o.id,
                "order_number": o.order_number,
                "customer_name": (
                    (o.shipping_address_snapshot or {}).get("recipient_name")
                    or o.customer.full_name
                    or o.customer.email
                ),
                "total_minor": o.total_minor,
                "status": o.status,
                "payment_method": o.payment_method,
                "payment_status": o.payment_status,
                "created_at": o.created_at.isoformat(),
            }
            for o in recent_orders_qs
        ]

        checklist = {
            "has_products": products_count > 0,
            "has_shipping": bool(self.store.shipping_configured),
            "has_khalti": bool(self.store.khalti_secret_key_encrypted),
            "has_story": bool(self.store.story_headline or self.store.about_text),
        }

        return Response({
            "store": StorePublicSerializer(self.store).data,
            "member_role": self.member_role,
            "products_count": products_count,
            "orders_count": orders_count,
            "revenue_minor": revenue_minor,
            "customers_count": customers_count,
            "today_sales_minor": today_sales_minor,
            "today_orders_count": today_orders_count,
            "pending_fulfillment_count": pending_fulfillment_count,
            "cod_pending_minor": cod_pending_minor,
            "active_discounts_count": active_discounts_count,
            "low_stock_variants_count": low_stock_variants_count,
            "out_of_stock_variants_count": out_of_stock_variants_count,
            "daily_sales_7d": list(daily_buckets.values()),
            "recent_orders": recent_orders,
            "checklist": checklist,
        })


def _is_valid_store_theme_media_url(candidate: str, *, store_id: int, cloud_name: str, allow_local: bool) -> bool:
    """Validate that a theme banner/logo URL is <= 200 chars and belongs strictly to this store's theme path."""
    if not candidate or len(candidate) > 200:
        return False
    parsed = urlparse(candidate)
    if parsed.query or parsed.fragment or ".." in parsed.path or "\\" in parsed.path:
        return False
    if (
        cloud_name
        and parsed.scheme == "https"
        and parsed.netloc == "res.cloudinary.com"
        and parsed.path.startswith(f"/{cloud_name}/image/upload/")
        and f"/shopcraft/stores/{store_id}_" in parsed.path
    ):
        return True
    if (
        allow_local
        and not parsed.scheme
        and not parsed.netloc
        and parsed.path.startswith(f"/uploads/stores/{store_id}_")
        and "/theme/" in parsed.path
    ):
        return True
    return False


class MerchantStoreSettingsView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug):
        data = StorePublicSerializer(self.store).data
        has_custom_key = bool(self.store.khalti_secret_key_encrypted)
        masked_key = ""
        if has_custom_key:
            try:
                raw_key = self.store.get_khalti_secret_key()
                if len(raw_key) > 4:
                    masked_key = "••••••••••••" + raw_key[-4:]
                else:
                    masked_key = "••••••••••••"
            except Exception:
                masked_key = "••••••••••••"

        if self.member_role == "OWNER":
            data["has_custom_khalti_key"] = has_custom_key
            data["khalti_mode"] = self.store.khalti_mode
            data["khalti_key_masked"] = masked_key
        data["cod_enabled"] = self.store.cod_enabled
        data["custom_domain"] = self.store.custom_domain
        data["member_role"] = self.member_role
        return Response(data)

    def patch(self, request, store_slug):
        if self.member_role != "OWNER":
            return Response(
                {"detail": "Only store owners can modify store settings."},
                status=status.HTTP_403_FORBIDDEN,
            )

        store = self.store
        data = request.data
        field_errors = {}

        def _parse_shipping_int(raw_val):
            if isinstance(raw_val, (bool, float)):
                return None
            try:
                val = int(raw_val)
            except (ValueError, TypeError):
                return None
            if val < 0 or val > MAX_DB_POSITIVE_INT:
                return None
            return val

        pending_name = None
        if "name" in data:
            raw_name_unstripped = "" if data["name"] is None else str(data["name"])
            if any(ch in raw_name_unstripped for ch in ("\r", "\n", "\x00")):
                field_errors["name"] = ["Store name cannot contain line breaks or control characters."]
            else:
                raw_name = raw_name_unstripped.strip()
                if raw_name:
                    if len(raw_name) > 120:
                        field_errors["name"] = ["Store name cannot exceed 120 characters."]
                    else:
                        pending_name = raw_name

        pending_tagline = None
        if "tagline" in data:
            raw_tagline = str(data["tagline"] or "").strip()
            if len(raw_tagline) > 200:
                field_errors["tagline"] = ["Tagline cannot exceed 200 characters."]
            else:
                pending_tagline = raw_tagline

        pending_city = None
        if "city" in data:
            raw_city = str(data["city"] or "").strip()
            if raw_city:
                if len(raw_city) > 64:
                    field_errors["city"] = ["City cannot exceed 64 characters."]
                else:
                    pending_city = raw_city

        pending_province = None
        if "province" in data:
            raw_province = str(data["province"] or "").strip()
            if raw_province:
                if len(raw_province) > 64:
                    field_errors["province"] = ["Province cannot exceed 64 characters."]
                else:
                    pending_province = raw_province

        pending_contact_phone = None
        if "contact_phone" in data:
            raw_phone = str(data["contact_phone"] or "").strip()
            if len(raw_phone) > 16:
                field_errors["contact_phone"] = ["Contact phone cannot exceed 16 characters."]
            else:
                pending_contact_phone = raw_phone

        pending_theme_preset = None
        if "theme_preset" in data:
            preset = str(data["theme_preset"] or "").strip()
            if preset not in [c[0] for c in Store.THEME_PRESET_CHOICES]:
                field_errors["theme_preset"] = ["Invalid theme preset."]
            else:
                pending_theme_preset = preset

        pending_accent_color = None
        if "accent_color" in data:
            raw_color = str(data["accent_color"] or "").strip()
            if raw_color and not re.match(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$", raw_color):
                field_errors["accent_color"] = ["Enter a valid hex color code (e.g. #1F2937)."]
            else:
                pending_accent_color = raw_color

        # Strict CDN host and store folder validation (only if changed)
        cloud_name = getattr(settings, "CLOUDINARY_CLOUD_NAME", "").strip()
        allow_local = is_local_media_allowed()

        old_banner_url = store.banner_url
        old_logo_url = store.logo_url
        banner_changed = False
        logo_changed = False

        if "banner_url" in data:
            candidate_banner = str(data["banner_url"] or "").strip()
            if candidate_banner != (store.banner_url or "").strip():
                banner_changed = True
                if candidate_banner and not _is_valid_store_theme_media_url(
                    candidate_banner,
                    store_id=store.id,
                    cloud_name=cloud_name,
                    allow_local=allow_local,
                ):
                    field_errors["banner_url"] = [
                        "Hero cover image URL must be hosted on our CDN within your store's folder (max 200 chars)."
                    ]

        if "logo_url" in data:
            candidate_logo = str(data["logo_url"] or "").strip()
            if candidate_logo != (store.logo_url or "").strip():
                logo_changed = True
                if candidate_logo and not _is_valid_store_theme_media_url(
                    candidate_logo,
                    store_id=store.id,
                    cloud_name=cloud_name,
                    allow_local=allow_local,
                ):
                    field_errors["logo_url"] = [
                        "Store logo URL must be hosted on our CDN within your store's folder (max 200 chars)."
                    ]

        for email_field in ("contact_email", "support_email"):
            if email_field in data:
                raw_em = str(data[email_field] or "").strip()
                if raw_em:
                    if len(raw_em) > 254:
                        field_errors[email_field] = ["Email address cannot exceed 254 characters."]
                    else:
                        try:
                            validate_email(raw_em)
                        except ValidationError:
                            field_errors[email_field] = ["Enter a valid email address."]

        if "address" in data and len(str(data["address"] or "").strip()) > 255:
            field_errors["address"] = ["Address cannot exceed 255 characters."]
        if "story_headline" in data and len(str(data["story_headline"] or "").strip()) > 240:
            field_errors["story_headline"] = ["Story headline cannot exceed 240 characters."]
        if "about_text" in data and len(str(data["about_text"] or "").strip()) > 5000:
            field_errors["about_text"] = ["About text cannot exceed 5000 characters."]

        if "instagram_url" in data:
            raw_ig = str(data["instagram_url"] or "").strip()
            if raw_ig:
                if len(raw_ig) > 200:
                    field_errors["instagram_url"] = ["Instagram URL cannot exceed 200 characters."]
                else:
                    try:
                        URLValidator(schemes=["http", "https"])(raw_ig)
                    except ValidationError:
                        field_errors["instagram_url"] = ["Enter a valid http:// or https:// Instagram URL."]
        if "facebook_url" in data:
            raw_fb = str(data["facebook_url"] or "").strip()
            if raw_fb:
                if len(raw_fb) > 200:
                    field_errors["facebook_url"] = ["Facebook URL cannot exceed 200 characters."]
                else:
                    try:
                        URLValidator(schemes=["http", "https"])(raw_fb)
                    except ValidationError:
                        field_errors["facebook_url"] = ["Enter a valid http:// or https:// Facebook URL."]

        pending_inside_shipping = None
        if "inside_valley_shipping_minor" in data:
            parsed_in = _parse_shipping_int(data["inside_valley_shipping_minor"])
            if parsed_in is None:
                field_errors["inside_valley_shipping_minor"] = [
                    f"Shipping fee must be an integer between 0 and {MAX_DB_POSITIVE_INT}."
                ]
            else:
                pending_inside_shipping = parsed_in

        pending_outside_shipping = None
        if "outside_valley_shipping_minor" in data:
            parsed_out = _parse_shipping_int(data["outside_valley_shipping_minor"])
            if parsed_out is None:
                field_errors["outside_valley_shipping_minor"] = [
                    f"Shipping fee must be an integer between 0 and {MAX_DB_POSITIVE_INT}."
                ]
            else:
                pending_outside_shipping = parsed_out

        free_threshold_set = False
        pending_free_threshold = None
        if "free_shipping_threshold_minor" in data:
            free_threshold_set = True
            raw_threshold = data["free_shipping_threshold_minor"]
            if raw_threshold in (None, ""):
                pending_free_threshold = None
            else:
                parsed_thresh = _parse_shipping_int(raw_threshold)
                if parsed_thresh is None:
                    field_errors["free_shipping_threshold_minor"] = [
                        f"Free shipping threshold must be an integer between 0 and {MAX_DB_POSITIVE_INT}."
                    ]
                else:
                    pending_free_threshold = parsed_thresh

        if field_errors:
            return Response(field_errors, status=status.HTTP_400_BAD_REQUEST)

        if pending_name is not None:
            store.name = pending_name
        if pending_tagline is not None:
            store.tagline = pending_tagline
        if "category" in data:
            store.category = str(data["category"] or "").strip()[:64]
        if pending_city is not None:
            store.city = pending_city
        if pending_province is not None:
            store.province = pending_province
        if pending_contact_phone is not None:
            store.contact_phone = pending_contact_phone
        if pending_theme_preset is not None:
            store.theme_preset = pending_theme_preset
        if pending_accent_color is not None:
            store.accent_color = pending_accent_color
        if banner_changed:
            store.banner_url = str(data["banner_url"] or "").strip()
        if logo_changed:
            store.logo_url = str(data["logo_url"] or "").strip()
        if "contact_email" in data:
            store.contact_email = str(data["contact_email"] or "").strip()
        if "support_email" in data:
            store.support_email = str(data["support_email"] or "").strip()
        if "address" in data:
            store.address = str(data["address"] or "").strip()
        if "story_headline" in data:
            store.story_headline = str(data["story_headline"] or "").strip()
        if "about_text" in data:
            store.about_text = str(data["about_text"] or "").strip()
        if "instagram_url" in data:
            store.instagram_url = str(data["instagram_url"] or "").strip()
        if "facebook_url" in data:
            store.facebook_url = str(data["facebook_url"] or "").strip()

        if "cod_enabled" in data:
            raw_cod = data["cod_enabled"]
            if isinstance(raw_cod, bool):
                store.cod_enabled = raw_cod
            elif isinstance(raw_cod, str):
                store.cod_enabled = raw_cod.lower() in ("true", "1", "yes")

        if "custom_domain" in data:
            raw_domain = str(data["custom_domain"] or "").strip().lower()
            raw_domain = raw_domain.replace("https://", "").replace("http://", "").split("/")[0].strip()
            store.custom_domain = raw_domain[:160]

        old_inside_shipping = store.inside_valley_shipping_minor
        old_outside_shipping = store.outside_valley_shipping_minor
        old_free_threshold = store.free_shipping_threshold_minor

        if pending_inside_shipping is not None:
            store.inside_valley_shipping_minor = pending_inside_shipping

        if pending_outside_shipping is not None:
            store.outside_valley_shipping_minor = pending_outside_shipping

        if free_threshold_set:
            store.free_shipping_threshold_minor = pending_free_threshold

        shipping_rate_changed = (
            store.inside_valley_shipping_minor != old_inside_shipping
            or store.outside_valley_shipping_minor != old_outside_shipping
            or store.free_shipping_threshold_minor != old_free_threshold
        )
        shipping_keys = {
            "inside_valley_shipping_minor",
            "outside_valley_shipping_minor",
            "free_shipping_threshold_minor",
            "shipping_configured",
        }
        if "shipping_configured" in data:
            raw_sc = data["shipping_configured"]
            if isinstance(raw_sc, bool):
                store.shipping_configured = raw_sc
            elif isinstance(raw_sc, str):
                store.shipping_configured = raw_sc.lower() in ("true", "1", "yes")
        elif shipping_rate_changed or (
            any(k in data for k in shipping_keys) and set(data.keys()).issubset(shipping_keys)
        ):
            store.shipping_configured = True

        khalti_fields_touched = any(
            k in data for k in ("khalti_mode", "khalti_secret_key", "clear_khalti_secret_key")
        )
        if khalti_fields_touched:
            candidate_mode = (
                str(data["khalti_mode"]).strip().upper()
                if "khalti_mode" in data
                else store.khalti_mode
            )
            submitted_key = None
            if data.get("clear_khalti_secret_key"):
                candidate_key = ""
            elif "khalti_secret_key" in data and data["khalti_secret_key"] is not None:
                trimmed = str(data["khalti_secret_key"]).strip()
                bare = trimmed[4:].strip() if trimmed.lower().startswith("key ") else trimmed
                if not bare:
                    return Response(
                        {"error": "Khalti secret key cannot be empty."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                submitted_key = trimmed
                candidate_key = submitted_key
            else:
                candidate_key = store.get_khalti_secret_key()

            khalti_err = validate_khalti_settings_update(
                target_mode=candidate_mode,
                effective_secret_key=candidate_key,
            )
            if khalti_err:
                return Response({"error": khalti_err}, status=status.HTTP_400_BAD_REQUEST)

            store.khalti_mode = candidate_mode
            if data.get("clear_khalti_secret_key"):
                store.set_khalti_secret_key("")
            elif submitted_key is not None:
                store.set_khalti_secret_key(submitted_key)

        store.save()

        # Best-effort deletion of old assets on replacement (strictly scoped to current store folder)
        if banner_changed and old_banner_url:
            old_pub_id = extract_cloudinary_public_id(old_banner_url, store.id)
            if old_pub_id:
                delete_cloudinary_asset(public_id=old_pub_id, store_id=store.id)
        if logo_changed and old_logo_url:
            old_pub_id = extract_cloudinary_public_id(old_logo_url, store.id)
            if old_pub_id:
                delete_cloudinary_asset(public_id=old_pub_id, store_id=store.id)
        MerchantAuditLog.objects.create(
            store=self.store,
            actor=request.user,
            action="SETTINGS_UPDATE",
            entity_type="Store",
            entity_id=str(self.store.id),
            details={"updated_fields": list(data.keys())},
            ip_address=get_client_ip(request),
        )
        return self.get(request, store_slug)


class MerchantProductListCreateView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug):
        status_filter = str(request.query_params.get("status", "")).strip().lower()
        q = str(request.query_params.get("q", "")).strip()
        page, page_size, offset = _page_params(request)

        all_qs = Product.objects.for_store(self.store)
        counts = all_qs.aggregate(
            all_count=Count("id"),
            active_count=Count("id", filter=Q(is_active=True)),
            draft_count=Count("id", filter=Q(is_active=False)),
        )

        filtered_qs = all_qs
        if status_filter == "active":
            filtered_qs = filtered_qs.filter(is_active=True)
        elif status_filter == "draft":
            filtered_qs = filtered_qs.filter(is_active=False)
        if q:
            filtered_qs = filtered_qs.filter(
                Q(name__icontains=q) | Q(slug__icontains=q) | Q(description__icontains=q)
            )

        total = filtered_qs.count()
        page_ids = list(
            filtered_qs.order_by("sort_order", "-id").values_list("id", flat=True)[offset:offset + page_size]
        )
        active_variants_qs = Variant.objects.all().order_by("sort_order", "price_minor")
        products = (
            Product.objects.for_store(self.store)
            .filter(id__in=page_ids)
            .prefetch_related(
                Prefetch("variants", queryset=active_variants_qs, to_attr="prefetched_active_variants")
            )
            .order_by("sort_order", "-id")
            if page_ids
            else []
        )
        response = Response(ProductSerializer(products, many=True).data)
        meta = _page_meta(total, page, page_size)
        response["X-Total-Count"] = str(meta["total"])
        response["X-Page"] = str(meta["page"])
        response["X-Page-Size"] = str(meta["page_size"])
        response["X-Has-More"] = "1" if meta["has_more"] else "0"
        response["X-All-Count"] = str(counts["all_count"] or 0)
        response["X-Active-Count"] = str(counts["active_count"] or 0)
        response["X-Draft-Count"] = str(counts["draft_count"] or 0)
        response["Access-Control-Expose-Headers"] = (
            "X-Total-Count, X-Page, X-Page-Size, X-Has-More, X-All-Count, X-Active-Count, X-Draft-Count"
        )
        return response

    def post(self, request, store_slug):
        data = request.data.copy() if hasattr(request.data, "copy") else dict(request.data)
        if "slug" not in data or not str(data.get("slug") or "").strip():
            from django.utils.text import slugify
            name = data.get("name", "")
            base_slug = (slugify(str(name or "")) or "item")[:72]
            candidate = base_slug
            idx = 1
            while Product.objects.for_store(self.store).filter(slug=candidate).exists():
                suffix = f"-{idx}"
                candidate = f"{base_slug[:80 - len(suffix)]}{suffix}"
                idx += 1
            data["slug"] = candidate

        def _parse_nonneg_int(raw_val, max_val, label):
            if isinstance(raw_val, bool) or (
                isinstance(raw_val, float)
                and (not math.isfinite(raw_val) or not raw_val.is_integer())
            ):
                return None, Response({"error": label}, status=status.HTTP_400_BAD_REQUEST)
            try:
                val = int(raw_val)
            except (ValueError, TypeError):
                return None, Response({"error": label}, status=status.HTTP_400_BAD_REQUEST)
            if val < 0 or val > max_val:
                return None, Response({"error": label}, status=status.HTTP_400_BAD_REQUEST)
            return val, None

        initial_price_minor = None
        if "initial_price_minor" in data:
            raw_initial_price = data["initial_price_minor"]
            if raw_initial_price is not None and raw_initial_price != "":
                if isinstance(raw_initial_price, bool) or (
                    isinstance(raw_initial_price, float)
                    and (not math.isfinite(raw_initial_price) or not raw_initial_price.is_integer())
                ):
                    return Response(
                        {"error": "Initial price must be a non-negative integer within range."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                try:
                    initial_price_minor = int(raw_initial_price)
                except (ValueError, TypeError):
                    # Preserve Issue #63 contract: non-numeric strings fall back to 0-variant product creation.
                    initial_price_minor = None
                if initial_price_minor is not None and (
                    initial_price_minor < 0 or initial_price_minor > MAX_DB_POSITIVE_INT
                ):
                    return Response(
                        {"error": "Initial price must be a non-negative integer within range."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

        initial_track = False
        initial_qty = 0
        initial_thresh = 5
        initial_variant_label = "Standard"
        if initial_price_minor is not None:
            raw_track = data.get("initial_track_inventory", False)
            if isinstance(raw_track, bool):
                initial_track = raw_track
            elif isinstance(raw_track, str):
                initial_track = raw_track.strip().lower() in ("true", "1", "yes")

            if "initial_stock_quantity" in data and data["initial_stock_quantity"] not in (None, ""):
                initial_qty, err_resp = _parse_nonneg_int(
                    data["initial_stock_quantity"],
                    MAX_DB_POSITIVE_INT,
                    "Initial stock quantity must be a non-negative integer within 0..2,147,483,647.",
                )
                if err_resp is not None:
                    return err_resp

            if "initial_low_stock_threshold" in data and data["initial_low_stock_threshold"] not in (None, ""):
                initial_thresh, err_resp = _parse_nonneg_int(
                    data["initial_low_stock_threshold"],
                    MAX_SMALL_INT,
                    "Low stock threshold must be a non-negative integer within 0..32,767.",
                )
                if err_resp is not None:
                    return err_resp

            raw_label = data.get("initial_variant_label")
            initial_variant_label = (str(raw_label).strip() if raw_label is not None else "") or "Standard"
            if len(initial_variant_label) > 64:
                return Response(
                    {"error": "Initial variant label cannot exceed 64 characters."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = ProductSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        if Product.objects.for_store(self.store).filter(slug=serializer.validated_data["slug"]).exists():
            return Response(
                {"slug": ["A product with this slug already exists in this store."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            with transaction.atomic():
                product = serializer.save(store=self.store)
                if initial_price_minor is not None:
                    initial_in_stock = True if not initial_track else (initial_qty > 0)
                    idx = 1
                    base_sku = f"{self.store.slug.upper()[:4]}-{product.id}"
                    candidate_sku = f"{base_sku}-{idx:02d}"
                    while Variant.objects.for_store(self.store).filter(sku=candidate_sku).exists():
                        idx += 1
                        candidate_sku = f"{base_sku}-{idx:02d}"
                    Variant.objects.create(
                        store=self.store,
                        product=product,
                        sku=candidate_sku,
                        label=initial_variant_label,
                        price_minor=initial_price_minor,
                        allow_one_time=product.allow_one_time,
                        in_stock=initial_in_stock,
                        track_inventory=initial_track,
                        stock_quantity=initial_qty,
                        low_stock_threshold=initial_thresh,
                        is_active=True,
                    )

                MerchantAuditLog.objects.create(
                    store=self.store,
                    actor=request.user,
                    action="PRODUCT_CREATE",
                    entity_type="Product",
                    entity_id=str(product.id),
                    details={"name": product.name, "slug": product.slug},
                    ip_address=get_client_ip(request),
                )
        except IntegrityError:
            return Response(
                {"slug": ["A product with this slug already exists in this store."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)


class MerchantProductDetailView(StoreMerchantMixin, APIView):
    def get_product(self, product_id):
        active_variants_qs = Variant.objects.filter(is_active=True).order_by("sort_order", "price_minor")
        product = (
            Product.objects.for_store(self.store)
            .prefetch_related(
                Prefetch("variants", queryset=active_variants_qs, to_attr="prefetched_active_variants")
            )
            .filter(id=product_id)
            .first()
        )
        if not product:
            raise Http404("Product not found.")
        return product

    def get(self, request, store_slug, product_id):
        product = self.get_product(product_id)
        return Response(ProductSerializer(product).data)

    def patch(self, request, store_slug, product_id):
        product = self.get_product(product_id)
        old_name = product.name
        old_image_url = product.image_url
        serializer = ProductSerializer(product, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        if (
            "slug" in serializer.validated_data
            and Product.objects.for_store(self.store)
            .filter(slug=serializer.validated_data["slug"])
            .exclude(id=product.id)
            .exists()
        ):
            return Response(
                {"slug": ["A product with this slug already exists in this store."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            return Response(
                {"slug": ["A product with this slug already exists in this store."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if product.is_starter_default and (product.name != old_name or product.image_url != old_image_url):
            product.is_starter_default = False
            product.save(update_fields=["is_starter_default"])
        return Response(ProductSerializer(product).data)

    def delete(self, request, store_slug, product_id):
        product = self.get_product(product_id)
        if request.query_params.get("permanent") == "true":
            if self.member_role != "OWNER":
                return Response(
                    {"detail": "Only store owners can permanently delete products."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            prod_id = str(product.id)
            prod_name = product.name
            prod_slug = product.slug
            with transaction.atomic():
                product.delete()
                MerchantAuditLog.objects.create(
                    store=self.store,
                    actor=request.user,
                    action="PRODUCT_PERMANENT_DELETE",
                    entity_type="Product",
                    entity_id=prod_id,
                    details={"name": prod_name, "slug": prod_slug},
                    ip_address=get_client_ip(request),
                )
            return Response(status=status.HTTP_204_NO_CONTENT)
        product.is_active = False
        product.save(update_fields=["is_active"])
        return Response({"detail": "Product archived.", "id": product.id, "is_active": False})


class MerchantVariantListCreateView(StoreMerchantMixin, APIView):
    def get_product(self, product_id):
        product = Product.objects.for_store(self.store).filter(id=product_id).first()
        if not product:
            raise Http404("Product not found.")
        return product

    def get(self, request, store_slug, product_id):
        product = self.get_product(product_id)
        variants = product.variants.all().order_by("sort_order", "price_minor", "id")
        return Response(VariantSerializer(variants, many=True).data)

    def post(self, request, store_slug, product_id):
        product = self.get_product(product_id)
        data = request.data.copy() if hasattr(request.data, "copy") else dict(request.data)
        raw_sku = str(data.get("sku") or "").strip()
        if not raw_sku:
            idx = product.variants.count() + 1
            candidate = f"{self.store.slug.upper()[:4]}-{product.id}-{idx}"
            while Variant.objects.for_store(self.store).filter(sku=candidate).exists():
                idx += 1
                candidate = f"{self.store.slug.upper()[:4]}-{product.id}-{idx}"
            data["sku"] = candidate
        else:
            data["sku"] = raw_sku
            if Variant.objects.for_store(self.store).filter(sku=raw_sku).exists():
                return Response(
                    {"sku": ["A variant with this SKU already exists in this store."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        serializer = VariantSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        _sync_tracked_variant_stock_flag(serializer.validated_data, data)
        try:
            with transaction.atomic():
                variant = serializer.save(store=self.store, product=product)
        except IntegrityError:
            return Response(
                {"error": "A variant with this SKU already exists in this store."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(VariantSerializer(variant).data, status=status.HTTP_201_CREATED)


class MerchantVariantDetailView(StoreMerchantMixin, APIView):
    def get_variant(self, product_id, variant_id):
        product = Product.objects.for_store(self.store).filter(id=product_id).first()
        if not product:
            raise Http404("Product not found.")
        variant = product.variants.filter(id=variant_id).first()
        if not variant:
            raise Http404("Variant not found.")
        return variant

    def get(self, request, store_slug, product_id, variant_id):
        variant = self.get_variant(product_id, variant_id)
        return Response(VariantSerializer(variant).data)

    def patch(self, request, store_slug, product_id, variant_id):
        variant = self.get_variant(product_id, variant_id)
        old_price_minor = variant.price_minor
        old_inv = {
            "track_inventory": variant.track_inventory,
            "stock_quantity": variant.stock_quantity,
            "low_stock_threshold": variant.low_stock_threshold,
            "in_stock": variant.in_stock,
        }
        if "sku" in request.data:
            raw_patch_sku = request.data.get("sku")
            if raw_patch_sku is None or not str(raw_patch_sku).strip():
                return Response(
                    {"sku": ["Variant SKU cannot be blank."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        serializer = VariantSerializer(variant, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        if "sku" in serializer.validated_data:
            new_sku = str(serializer.validated_data["sku"] or "").strip()
            if not new_sku:
                return Response(
                    {"sku": ["Variant SKU cannot be blank."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            serializer.validated_data["sku"] = new_sku
            if (
                Variant.objects.for_store(self.store)
                .filter(sku=new_sku)
                .exclude(id=variant.id)
                .exists()
            ):
                return Response(
                    {"sku": ["A variant with this SKU already exists in this store."]},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        _sync_tracked_variant_stock_flag(serializer.validated_data, request.data, instance=variant)
        try:
            with transaction.atomic():
                serializer.save()
        except IntegrityError:
            return Response(
                {"sku": ["A variant with this SKU already exists in this store."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        inv_changed = any(getattr(variant, k) != v for k, v in old_inv.items())
        if inv_changed:
            MerchantAuditLog.objects.create(
                store=self.store,
                actor=request.user,
                action="INVENTORY_UPDATE",
                entity_type="Variant",
                entity_id=str(variant.id),
                details={
                    "sku": variant.sku,
                    "label": variant.label,
                    "old": old_inv,
                    "new": {
                        "track_inventory": variant.track_inventory,
                        "stock_quantity": variant.stock_quantity,
                        "low_stock_threshold": variant.low_stock_threshold,
                        "in_stock": variant.in_stock,
                    },
                },
                ip_address=get_client_ip(request),
            )
        if variant.price_minor != old_price_minor:
            Product.objects.for_store(self.store).filter(
                id=variant.product_id,
                is_starter_default=True,
            ).update(is_starter_default=False)
        return Response(VariantSerializer(variant).data)

    def delete(self, request, store_slug, product_id, variant_id):
        variant = self.get_variant(product_id, variant_id)
        if request.query_params.get("permanent") == "true":
            if self.member_role != "OWNER":
                return Response(
                    {"detail": "Only store owners can permanently delete variants."},
                    status=status.HTTP_403_FORBIDDEN,
                )
            var_id = str(variant.id)
            var_label = variant.label
            var_sku = variant.sku
            with transaction.atomic():
                variant.delete()
                MerchantAuditLog.objects.create(
                    store=self.store,
                    actor=request.user,
                    action="VARIANT_PERMANENT_DELETE",
                    entity_type="Variant",
                    entity_id=var_id,
                    details={"label": var_label, "sku": var_sku, "product_id": product_id},
                    ip_address=get_client_ip(request),
                )
            return Response(status=status.HTTP_204_NO_CONTENT)
        variant.is_active = False
        variant.save(update_fields=["is_active"])
        return Response({"detail": "Variant archived.", "id": variant.id, "is_active": False})


class MerchantOrderListView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug):
        base_qs = Order.objects.for_store(self.store)

        # Single conditional aggregation replaces 5 separate COUNT(*) round-trips
        counts_agg = base_qs.aggregate(
            all_count=Count("id"),
            new_count=Count("id", filter=Q(status__in=["CONFIRMED", "PAID"])),
            packed_count=Count("id", filter=Q(status__in=["PROCESSING", "PACKED"])),
            shipped_count=Count("id", filter=Q(status="SHIPPED")),
            delivered_count=Count("id", filter=Q(status="DELIVERED")),
        )

        qs = (
            base_qs.select_related("customer")
            .prefetch_related("items", "events")
            .order_by("-created_at", "-id")
        )

        status_filter = request.query_params.get("status", "").strip().lower()
        if status_filter == "new":
            qs = qs.filter(status__in=["CONFIRMED", "PAID"])
        elif status_filter == "packed":
            qs = qs.filter(status__in=["PROCESSING", "PACKED"])
        elif status_filter == "shipped":
            qs = qs.filter(status="SHIPPED")
        elif status_filter == "delivered":
            qs = qs.filter(status="DELIVERED")

        search = request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(
                Q(order_number__icontains=search)
                | Q(customer__full_name__icontains=search)
                | Q(customer__email__icontains=search)
                | Q(customer__phone__icontains=search)
            )

        page, page_size, offset = _page_params(request)
        total = qs.count()
        page_orders = list(qs[offset:offset + page_size])

        return Response({
            "orders": OrderSerializer(page_orders, many=True).data,
            "counts": {
                "all": counts_agg["all_count"] or 0,
                "new": counts_agg["new_count"] or 0,
                "packed": counts_agg["packed_count"] or 0,
                "shipped": counts_agg["shipped_count"] or 0,
                "delivered": counts_agg["delivered_count"] or 0,
            },
            "pagination": _page_meta(total, page, page_size),
        })


class MerchantOrderDetailView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug, order_id):
        order = (
            Order.objects.for_store(self.store)
            .select_related("customer")
            .prefetch_related("items", "events")
            .filter(id=order_id)
            .first()
        )
        if not order:
            raise Http404("Order not found.")
        response = Response(OrderSerializer(order).data)
        response["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
        return response


class MerchantOrderStatusTransitionView(StoreMerchantMixin, APIView):
    def post(self, request, store_slug, order_id):
        target_status = str(request.data.get("to_status", "")).strip().upper()
        note = str(request.data.get("note", "")).strip()

        VALID_FORWARD = {
            "PENDING_PAYMENT": ["CANCELLED"],
            "CONFIRMED": ["PROCESSING", "CANCELLED"],
            "PAID": ["PROCESSING", "CANCELLED"],
            "PROCESSING": ["SHIPPED", "CANCELLED"],
            "SHIPPED": ["DELIVERED"],
        }
        VALID_UNDO = {
            "PROCESSING": ["CONFIRMED", "PAID"],
            "SHIPPED": ["PROCESSING"],
            "DELIVERED": ["SHIPPED"],
        }

        with transaction.atomic():
            order = Order.objects.for_store(self.store).select_for_update().filter(id=order_id).first()
            if not order:
                raise Http404("Order not found.")

            current = order.status.upper()
            is_forward = target_status in VALID_FORWARD.get(current, [])
            is_undo = target_status in VALID_UNDO.get(current, [])

            if not is_forward and not is_undo:
                return Response(
                    {"error": f"Invalid transition from {current} to {target_status}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if is_undo and current == "PROCESSING":
                if target_status == "PAID" and order.payment_status != "PAID":
                    return Response(
                        {"error": "Cannot undo an unpaid order into PAID status."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                if (
                    target_status == "CONFIRMED"
                    and order.payment_method != "COD"
                    and order.payment_status == "PAID"
                ):
                    return Response(
                        {"error": "Cannot undo a paid online order into COD CONFIRMED status."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

            old_status = order.status
            order.status = target_status

            if target_status == "DELIVERED" and order.payment_method == "COD":
                order.payment_status = "PAID"
                if not note:
                    note = f"Delivered · Cash of Rs. {order.total_minor // 100} collected."
            elif old_status == "DELIVERED" and is_undo and order.payment_method == "COD":
                order.payment_status = "COD_PENDING"
                if not note:
                    note = "Undone delivery · Reverted cash collection."
            elif target_status == "CANCELLED":
                _release_order_discount(self.store, order)
                _release_order_inventory(self.store, order)

            order.save()

            OrderEvent.objects.create(
                store=self.store,
                order=order,
                from_status=old_status,
                to_status=target_status,
                note=note or f"Status changed from {old_status} to {target_status}",
                actor=request.user,
            )

        return Response(OrderSerializer(order).data)


class MerchantCustomerListView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug):
        q = request.query_params.get("q", "").strip()
        page, page_size, offset = _page_params(request)

        # 1) Cheap filtered + ordered id query; only this page is ever annotated/serialised.
        base_qs = Customer.objects.for_store(self.store)
        if q:
            base_qs = base_qs.filter(
                Q(full_name__icontains=q) | Q(email__icontains=q) | Q(phone__icontains=q)
            )
        total = base_qs.count()
        page_ids = list(
            base_qs.order_by("-created_at", "-id").values_list("id", flat=True)[offset:offset + page_size]
        )

        # 2) Store-wide (filter-aware) KPIs from a single grouped order query, not from loaded rows.
        order_scope = Order.objects.for_store(self.store)
        if q:
            order_scope = order_scope.filter(customer_id__in=base_qs.values("id"))
        repeat_customers = (
            order_scope.values("customer_id").annotate(n=Count("id")).filter(n__gt=1).count()
        )
        spent_agg = order_scope.filter(payment_status="PAID").exclude(
            status__in=["CANCELLED", "PAYMENT_FAILED"]
        ).aggregate(total=Sum("total_minor"))

        orders_prefetch = Prefetch(
            "orders",
            queryset=Order.objects.order_by("-created_at").only("id", "customer_id", "shipping_address_snapshot", "created_at"),
            to_attr="prefetched_orders",
        )
        customers = (
            Customer.objects.for_store(self.store)
            .filter(id__in=page_ids)
            .prefetch_related(orders_prefetch)
            .annotate(
                orders_count=Count("orders", distinct=True),
                total_spent_minor=Sum(
                    "orders__total_minor",
                    filter=(
                        Q(orders__payment_status="PAID")
                        & ~Q(orders__status__in=["CANCELLED", "PAYMENT_FAILED"])
                    ),
                    default=0,
                ),
            )
            .order_by("-created_at", "-id")
        )
        response = Response(CustomerSerializer(customers, many=True).data)
        meta = _page_meta(total, page, page_size)
        response["X-Total-Count"] = str(meta["total"])
        response["X-Page"] = str(meta["page"])
        response["X-Page-Size"] = str(meta["page_size"])
        response["X-Has-More"] = "1" if meta["has_more"] else "0"
        response["X-Repeat-Customers"] = str(repeat_customers)
        response["X-Total-Spent-Minor"] = str(spent_agg["total"] or 0)
        response["Access-Control-Expose-Headers"] = (
            "X-Total-Count, X-Page, X-Page-Size, X-Has-More, X-Repeat-Customers, X-Total-Spent-Minor"
        )
        return response


class MerchantCustomerDetailView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug, customer_id):
        customer = (
            Customer.objects.for_store(self.store)
            .annotate(
                orders_count=Count("orders", distinct=True),
                total_spent_minor=Sum(
                    "orders__total_minor",
                    filter=(
                        Q(orders__payment_status="PAID")
                        & ~Q(orders__status__in=["CANCELLED", "PAYMENT_FAILED"])
                    ),
                    default=0,
                ),
            )
            .filter(id=customer_id)
            .first()
        )
        if not customer:
            raise Http404("Customer not found.")

        orders = list(
            Order.objects.for_store(self.store)
            .filter(customer=customer)
            .select_related("customer")
            .prefetch_related("items", "events")
            .order_by("-created_at")[:20]
        )
        customer.prefetched_orders = orders

        return Response({
            "customer": CustomerSerializer(customer).data,
            "orders": OrderSerializer(orders, many=True).data,
        })


class StoreSlugCheckView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        # 1. Multi-worker shared rate limiting per IP (max 30 slug checks per minute)
        client_ip = get_client_ip(request)
        ip_hash = compute_salted_ip_hash(client_ip, "check_slug")
        allowed, retry_after = ActionRateLimit.check_and_record("check_slug", ip_hash, limit=30, window_seconds=60)
        if not allowed:
            res = Response(
                {"available": False, "reason": "Too many slug checks. Please try again shortly.", "retry_after": retry_after},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )
            res["Cache-Control"] = "private, no-store"
            return res

        raw_slug = request.query_params.get("slug", "").strip().lower()
        if not raw_slug:
            res = Response({"available": False, "reason": "Slug cannot be empty."})
            res["Cache-Control"] = "public, max-age=15"
            return res
        if len(raw_slug) < 3:
            res = Response({"available": False, "reason": "Slug must be at least 3 characters long."})
            res["Cache-Control"] = "public, max-age=15"
            return res
        if len(raw_slug) > 60:
            res = Response({"available": False, "reason": "Slug cannot exceed 60 characters."})
            res["Cache-Control"] = "public, max-age=15"
            return res
        if raw_slug in RESERVED_STORE_SLUGS or not SLUG_REGEX.match(raw_slug):
            res = Response({"available": False, "reason": "Invalid or reserved slug."})
            res["Cache-Control"] = "public, max-age=15"
            return res
        exists = Store.objects.filter(slug=raw_slug).exists()
        res = Response({"available": not exists, "slug": raw_slug})
        res["Cache-Control"] = "public, max-age=15"
        return res


def seed_starter_catalog(store):
    """Creates 2-3 realistic starter products with authentic photography, descriptions and variants."""
    norm_cat = f"{store.category} {store.theme_preset}".lower()
    prefix = store.slug.upper().replace("-", "")[:4] or "SHOP"

    if any(k in norm_cat for k in ["honey", "herb", "spice", "sage"]):
        items = [
            {
                "name": "Raw Himalayan Wild Cliff Honey",
                "slug": f"{store.slug}-wild-cliff-honey",
                "desc": "Pure unpasteurized honey harvested from wild cliff bee colonies in the Annapurna foothills. Rich in natural pollens, floral aromas, and medicinal enzymes.",
                "image": "/images/products/himalayan-honey.svg",
                "attrs": {"category": "Wild Cliff Honey", "district": "Lamjung, Nepal"},
                "variants": [
                    ("500g Glass Jar", f"{prefix}-HON-500", 145000),
                    ("250g Jar", f"{prefix}-HON-250", 85000),
                ],
            },
            {
                "name": "High-Altitude White Forest Honey",
                "slug": f"{store.slug}-white-forest-honey",
                "desc": "Delicate and floral white honey sourced from sub-alpine wildflowers in Mustang and Manang valleys. Smooth crystalline texture with mild sweetness.",
                "image": "/images/products/himalayan-honey.svg",
                "attrs": {"category": "Forest Honey", "district": "Mustang, Nepal"},
                "variants": [
                    ("350g Jar", f"{prefix}-HON-350", 95000),
                ],
            },
            {
                "name": "Himalayan Ginger & Tulsi Honey Infusion",
                "slug": f"{store.slug}-ginger-tulsi-honey",
                "desc": "Hand-infused raw wild honey steeped with fresh mountain ginger root and holy tulsi leaves. Ideal for soothing herbal teas and daily immunity.",
                "image": "/images/products/himalayan-honey.svg",
                "attrs": {"category": "Herbal Infusions", "district": "Kathmandu Valley"},
                "variants": [
                    ("250g Jar", f"{prefix}-HON-GIN", 75000),
                ],
            },
        ]
    elif any(k in norm_cat for k in ["coffee", "tea", "roast"]):
        items = [
            {
                "name": "Single-Origin Nuwakot Arabica Whole Bean",
                "slug": f"{store.slug}-nuwakot-arabica",
                "desc": "High-altitude organic arabica grown at 1,400m in Nuwakot. Notes of brown sugar, dried plum, and dark chocolate with a velvety crema.",
                "image": "/images/products/nuwakot-heritage.svg",
                "attrs": {"category": "Specialty Coffee", "district": "Nuwakot, Nepal"},
                "variants": [
                    ("250g Whole Bean", f"{prefix}-COF-250", 95000),
                    ("500g Whole Bean", f"{prefix}-COF-500", 175000),
                ],
            },
            {
                "name": "Ilam First Flush Orthodox Black Tea",
                "slug": f"{store.slug}-ilam-first-flush",
                "desc": "Delicately plucked spring orthodox black tea from eastern Himalayan gardens. Bright amber liquor with a fragrant muscatel finish.",
                "image": "/images/products/ilam-gold.svg",
                "attrs": {"category": "Artisanal Tea", "district": "Ilam, Nepal"},
                "variants": [
                    ("100g Loose Leaf Tin", f"{prefix}-TEA-100", 65000),
                ],
            },
            {
                "name": "Everest Mountain Dark Roast Espresso",
                "slug": f"{store.slug}-everest-espresso",
                "desc": "Bold, low-acidity espresso blend engineered for moka pot, aeropress, and commercial machine extraction.",
                "image": "/images/products/gulmi-reserve.svg",
                "attrs": {"category": "Espresso Blend", "district": "Kathmandu Valley"},
                "variants": [
                    ("250g Ground", f"{prefix}-COF-ESP", 85000),
                ],
            },
        ]
    elif any(k in norm_cat for k in ["streetwear", "fashion", "apparel", "obsidian"]):
        items = [
            {
                "name": "Heavyweight Boxy Drop-Shoulder Tee",
                "slug": f"{store.slug}-heavyweight-tee",
                "desc": "280 GSM combed cotton tee with reinforced ribbed collar and relaxed boxy drape. Hand-dyed and cut in Kathmandu.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Apparel", "district": "Kathmandu, Nepal"},
                "variants": [
                    ("Size M", f"{prefix}-TEE-M", 185000),
                    ("Size L", f"{prefix}-TEE-L", 185000),
                    ("Size XL", f"{prefix}-TEE-XL", 185000),
                ],
            },
            {
                "name": "Raw Himalayan Hemp Utility Tote",
                "slug": f"{store.slug}-hemp-utility-tote",
                "desc": "Heavy-duty unbleached Himalayan hemp canvas with double-stitched webbing straps and inner brass zippered compartment.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Bags & Gear", "district": "Pokhara, Nepal"},
                "variants": [
                    ("Standard Tote", f"{prefix}-BAG-01", 120000),
                ],
            },
            {
                "name": "Ribbed Mountain Wool Fisherman Beanie",
                "slug": f"{store.slug}-fisherman-beanie",
                "desc": "100% mountain wool knit with deep ribbed turn-up brim for warmth in high altitude winds.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Headwear", "district": "Kathmandu, Nepal"},
                "variants": [
                    ("One Size", f"{prefix}-HAT-01", 85000),
                ],
            },
        ]
    elif any(k in norm_cat for k in ["craft", "handloom", "pashmina"]):
        items = [
            {
                "name": "Hand-Hammered 7-Metal Tibetan Singing Bowl",
                "slug": f"{store.slug}-tibetan-singing-bowl",
                "desc": "Traditional hand-hammered bronze singing bowl tuned to healing vibrational frequencies. Comes with rosewood mallet and brocade cushion.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Sacred Metalwork", "district": "Patan, Nepal"},
                "variants": [
                    ("14cm Diameter", f"{prefix}-BWL-14", 320000),
                ],
            },
            {
                "name": "Pure Dhaka Handwoven Pashmina Stole",
                "slug": f"{store.slug}-dhaka-pashmina-stole",
                "desc": "Ultra-soft cashmere pashmina bordered with authentic Palpali Dhaka geometric handwoven patterns.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Textiles", "district": "Bhaktapur, Nepal"},
                "variants": [
                    ("Standard Stole (200x70cm)", f"{prefix}-STL-01", 240000),
                ],
            },
            {
                "name": "Artisanal Studio Ceramic Matcha Tumbler",
                "slug": f"{store.slug}-ceramic-matcha-tumbler",
                "desc": "Wheel-thrown stoneware pottery with organic wood-ash glaze. Comfortable ergonomic handfeel for warm tea.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Ceramics", "district": "Thimi, Nepal"},
                "variants": [
                    ("280ml Tumbler", f"{prefix}-POT-01", 75000),
                ],
            },
        ]
    elif any(k in norm_cat for k in ["bakery", "sweet", "pastry"]):
        items = [
            {
                "name": "Heritage Sourdough Country Loaf",
                "slug": f"{store.slug}-sourdough-country-loaf",
                "desc": "Naturally leavened with 36-hour slow cold fermentation. Crispy blistered crust and open airy crumb.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Sourdough", "district": "Lalitpur, Nepal"},
                "variants": [
                    ("800g Loaf", f"{prefix}-BRD-01", 45000),
                ],
            },
            {
                "name": "French Butter Almond Croissant (Box of 4)",
                "slug": f"{store.slug}-almond-croissants",
                "desc": "Twice-baked flaky croissant filled with rich almond frangipane cream and topped with toasted almond flakes.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Viennoiserie", "district": "Kathmandu, Nepal"},
                "variants": [
                    ("Box of 4", f"{prefix}-CRS-04", 80000),
                ],
            },
            {
                "name": "Artisan Dark Chocolate Sea-Salt Brownies",
                "slug": f"{store.slug}-chocolate-sea-salt-brownies",
                "desc": "Fudgy Belgian dark chocolate brownie bars sprinkled with flaky Himalayan mineral sea salt.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Confectionery", "district": "Lalitpur, Nepal"},
                "variants": [
                    ("Box of 6", f"{prefix}-BRW-06", 65000),
                ],
            },
        ]
    else:
        items = [
            {
                "name": f"{store.name} Signature Offering",
                "slug": f"{store.slug}-signature-offering",
                "desc": "Our introductory small-batch product, crafted with high standards and packaged in Nepal.",
                "image": "/images/products/placeholder.svg",
                "attrs": {"category": "Signature Edition", "district": f"{store.city}, Nepal"},
                "variants": [
                    ("Standard Edition", f"{prefix}-001", 125000),
                    ("Reserve Edition", f"{prefix}-002", 185000),
                ],
            },
            {
                "name": f"{store.name} Artisanal Reserve",
                "slug": f"{store.slug}-artisanal-reserve",
                "desc": "Curated artisanal edition crafted for discerning clients across Nepal.",
                "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80",
                "attrs": {"category": "Artisanal Reserve", "district": f"{store.city}, Nepal"},
                "variants": [
                    ("Standard Pack", f"{prefix}-003", 85000),
                ],
            },
        ]

    for order_idx, item_data in enumerate(items):
        p = Product.objects.create(
            store=store,
            slug=item_data["slug"],
            name=item_data["name"],
            description=item_data["desc"],
            image_url=item_data["image"],
            attributes=item_data.get("attrs", {}),
            allow_one_time=True,
            is_active=True,
            sort_order=order_idx,
        )
        for v_label, v_sku, v_price in item_data["variants"]:
            Variant.objects.create(
                store=store,
                product=p,
                sku=v_sku,
                label=v_label,
                price_minor=v_price,
                allow_one_time=True,
                in_stock=True,
                is_active=True,
            )


class StoreCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if not getattr(request.user, "is_active", False):
            return Response(
                {"error": "This account is inactive."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # 1. Multi-worker shared rate limiting per IP (max 10 store creations per IP in 24 hours)
        client_ip = get_client_ip(request)
        ip_hash = compute_salted_ip_hash(client_ip, "store_create")
        allowed, retry_after = ActionRateLimit.check_and_record("store_create", ip_hash, limit=10, window_seconds=86400)
        if not allowed:
            return Response(
                {"error": "Too many store creations from this network. Please try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        def _clean_str(key, default=""):
            raw = request.data.get(key)
            return str(raw).strip() if raw is not None else default

        raw_name_val = request.data.get("name")
        raw_name_unstripped = "" if raw_name_val is None else str(raw_name_val)
        if any(ch in raw_name_unstripped for ch in ("\r", "\n", "\x00")):
            return Response(
                {"error": "Store name cannot contain line breaks or control characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        name = raw_name_unstripped.strip()
        slug = _clean_str("slug").lower()
        theme_preset = _clean_str("theme_preset") or "editorial-warm"
        if theme_preset not in [c[0] for c in Store.THEME_PRESET_CHOICES]:
            return Response({"error": "Invalid theme preset."}, status=status.HTTP_400_BAD_REQUEST)
        category = _clean_str("category")[:64]
        city = _clean_str("city") or "Kathmandu"
        province = _clean_str("province") or "Bagmati"
        tagline = _clean_str("tagline")
        contact_phone = _clean_str("contact_phone")
        contact_email = _clean_str("contact_email") or (request.user.email if request.user.is_authenticated else "")
        support_email = _clean_str("support_email") or contact_email
        address = _clean_str("address") or f"{city}, {province}, Nepal"[:255]
        story_headline = _clean_str("story_headline") or f"Welcome to {name}"[:240]
        about_text = _clean_str("about_text") or (
            f"Founded with a passion for authentic quality and local craftsmanship, {name} brings carefully crafted products "
            f"from artisans and producers directly to discerning customers."
        )

        if not name:
            return Response({"error": "Store name is required."}, status=status.HTTP_400_BAD_REQUEST)
        if len(name) > 120:
            return Response({"error": "Store name cannot exceed 120 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(tagline) > 200:
            return Response({"error": "Tagline cannot exceed 200 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(city) > 64:
            return Response({"error": "City cannot exceed 64 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(province) > 64:
            return Response({"error": "Province cannot exceed 64 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(contact_phone) > 16:
            return Response({"error": "Contact phone cannot exceed 16 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(address) > 255:
            return Response({"error": "Address cannot exceed 255 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(story_headline) > 240:
            return Response({"error": "Story headline cannot exceed 240 characters."}, status=status.HTTP_400_BAD_REQUEST)
        if len(about_text) > 5000:
            return Response({"error": "About text cannot exceed 5000 characters."}, status=status.HTTP_400_BAD_REQUEST)
        for email_label, email_val in (("contact_email", contact_email), ("support_email", support_email)):
            if email_val:
                if len(email_val) > 254:
                    return Response(
                        {"error": f"{email_label} cannot exceed 254 characters."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                try:
                    validate_email(email_val)
                except ValidationError:
                    return Response(
                        {"error": f"Enter a valid email address for {email_label}."},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
        if not slug:
            return Response({"error": "Store slug is required."}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Comprehensive slug validation
        try:
            validate_store_slug(slug)
        except ValidationError as val_err:
            return Response({"error": val_err.message}, status=status.HTTP_400_BAD_REQUEST)

        # 3. Check for existing slug conflicts
        if Store.objects.filter(slug=slug).exists():
            return Response(
                {"error": f"The store handle '{slug}' is already taken. Please choose another."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 4. Resolve optional banner image (leave empty when unset so storefront renders store hero fallback)
        banner_url = str(request.data.get("banner_url") or "").strip()
        if banner_url:
            lower_banner = banner_url.lower()
            if (
                len(banner_url) > 200
                or not banner_url.startswith("/images/")
                or len(banner_url) <= len("/images/")
                or ".." in banner_url
                or "\\" in banner_url
                or banner_url.startswith("//")
                or "%2e" in lower_banner
                or "%2f" in lower_banner
                or "%5c" in lower_banner
                or any(ch in banner_url for ch in '<>"\'`')
                or any(c.isspace() or ord(c) < 32 for c in banner_url)
            ):
                return Response(
                    {"error": "Enter a valid store banner path."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # 5. Atomic check & store creation: lock user row with select_for_update() so concurrent
        # requests serialize and strictly obey the 3-store cap.
        try:
            with transaction.atomic():
                user = User.objects.select_for_update().get(id=request.user.id)
                with UserMembershipContext(user.id):
                    owned_count = StoreMembership.all_objects.filter(user=user, role="OWNER").count()
                    if owned_count >= 3:
                        return Response(
                            {"error": "You have reached the maximum limit of 3 stores per merchant account."},
                            status=status.HTTP_400_BAD_REQUEST,
                        )

                    now = timezone.now()
                    recent_creations = StoreMembership.all_objects.filter(
                        user=user,
                        role="OWNER",
                        store__created_at__gte=now - timedelta(hours=24),
                    ).count()
                    if recent_creations >= 5:
                        return Response(
                            {"error": "Too many stores created recently. Please try again tomorrow."},
                            status=status.HTTP_429_TOO_MANY_REQUESTS,
                        )

                store = Store.objects.create(
                    name=name,
                    slug=slug,
                    category=category,
                    city=city,
                    province=province,
                    theme_preset=theme_preset,
                    tagline=tagline,
                    banner_url=banner_url,
                    contact_phone=contact_phone,
                    contact_email=contact_email,
                    support_email=support_email,
                    address=address,
                    story_headline=story_headline,
                    about_text=about_text,
                )
                set_current_tenant_id(store.id, is_local=True)
                try:
                    StoreMembership.objects.create(
                        store=store,
                        user=user,
                        role="OWNER",
                    )
                    MerchantAuditLog.objects.create(
                        store=store,
                        actor=user,
                        action="STORE_CREATE",
                        entity_type="Store",
                        entity_id=str(store.id),
                        details={
                            "name": store.name,
                            "slug": store.slug,
                            "category": category,
                            "theme_preset": store.theme_preset,
                        },
                        ip_address=None,
                    )
                finally:
                    reset_current_tenant_id()
        except IntegrityError:
            return Response(
                {"error": f"The store handle '{slug}' is already taken. Please choose another."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(StorePublicSerializer(store).data, status=status.HTTP_201_CREATED)


class MerchantMyStoresView(APIView):
    """
    Returns the authenticated user's store memberships across all stores.
    Powers the Shopify-style store switcher dropdown and /merchant auto-routing.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not getattr(request.user, "is_active", False):
            response = Response({"stores": []})
            response["Cache-Control"] = PRIVATE_NO_STORE_CACHE_CONTROL
            return response

        with UserMembershipContext(request.user.id):
            memberships = (
                StoreMembership.all_objects.filter(user=request.user, store__is_active=True)
                .select_related("store")
                .order_by("-created_at")
            )
            stores_data = []
            for m in memberships:
                st = m.store
                stores_data.append({
                    "id": st.id,
                    "name": st.name,
                    "slug": st.slug,
                    "category": st.category or "",
                    "city": getattr(st, "city", "Kathmandu"),
                    "province": getattr(st, "province", "Bagmati"),
                    "theme_preset": st.theme_preset,
                    "logo_url": st.logo_url,
                    "accent_color": st.accent_color,
                    "role": m.role,
                    "created_at": st.created_at.isoformat(),
                })
        response = Response({"stores": stores_data})
        response["Cache-Control"] = PRIVATE_NO_STORE_CACHE_CONTROL
        return response



class MerchantAuditLogSerializer(serializers.ModelSerializer):
    actor_email = serializers.CharField(source="actor.email", read_only=True)
    actor_name = serializers.CharField(source="actor.full_name", read_only=True)

    class Meta:
        model = MerchantAuditLog
        fields = [
            "id",
            "actor_email",
            "actor_name",
            "action",
            "entity_type",
            "entity_id",
            "details",
            "ip_address",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MerchantAuditLogListView(StoreMerchantMixin, APIView):
    def get(self, request, store_slug):
        if self.member_role != "OWNER":
            return Response(
                {"detail": "Only store owners can view security audit logs."},
                status=status.HTTP_403_FORBIDDEN,
            )
        logs = (
            MerchantAuditLog.objects.for_store(self.store)
            .select_related("actor")
            .order_by("-created_at")[:100]
        )
        return Response(MerchantAuditLogSerializer(logs, many=True).data)


def _validate_and_strip_image(
    uploaded_file,
    *,
    max_size: int,
    size_error: str,
    allowed_formats: tuple[str, ...],
    unsupported_error: str,
) -> tuple[bytes, str, str]:
    """
    Validates uploaded image bytes via Pillow, rejects SVGs, re-encodes to strip EXIF/GPS
    metadata, and returns (cleaned_bytes, extension, mime_type).
    """
    if uploaded_file.size > max_size:
        raise serializers.ValidationError(size_error)

    filename_lower = (uploaded_file.name or "").lower()
    content_type_lower = getattr(uploaded_file, "content_type", "").lower()
    if filename_lower.endswith(".svg") or "svg" in content_type_lower:
        raise serializers.ValidationError("SVG files are not supported. Please upload JPEG, PNG, or WebP.")

    uploaded_file.seek(0)
    try:
        with Image.open(uploaded_file) as img:
            img.verify()
    except Exception:
        raise serializers.ValidationError("Invalid or corrupted image file.")

    # Re-open image since verify() invalidates the image state
    uploaded_file.seek(0)
    try:
        with Image.open(uploaded_file) as img:
            fmt = (img.format or "").upper()
            if fmt not in allowed_formats:
                raise serializers.ValidationError(unsupported_error)

            buf = io.BytesIO()
            if fmt == "JPEG":
                target = img.convert("RGB") if img.mode in ("RGBA", "P", "LA") else img
                target.save(buf, format="JPEG", quality=90)
                ext, mime = ".jpg", "image/jpeg"
            elif fmt == "PNG":
                img.save(buf, format="PNG", optimize=True)
                ext, mime = ".png", "image/png"
            elif fmt == "WEBP":
                img.save(buf, format="WEBP", quality=90)
                ext, mime = ".webp", "image/webp"
            elif fmt == "GIF":
                img.save(buf, format="GIF")
                ext, mime = ".gif", "image/gif"
            else:
                raise serializers.ValidationError(unsupported_error)
    except serializers.ValidationError:
        raise
    except Exception:
        raise serializers.ValidationError("Invalid image format.")

    return buf.getvalue(), ext, mime


class MerchantMediaUploadView(StoreMerchantMixin, APIView):
    """
    Store-prefixed and authenticated image upload for merchant product catalog and branding.
    Enforces rate limiting, Pillow verification, and EXIF stripping, scoping uploads strictly
    to uploads/stores/<store_slug>/products/.
    """
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "media_upload"

    def post(self, request, store_slug):
        uploaded_file = request.FILES.get("file")
        if not uploaded_file:
            return Response({"error": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            cleaned_bytes, ext, mime = _validate_and_strip_image(
                uploaded_file,
                max_size=5 * 1024 * 1024,
                size_error="Image size exceeds 5MB limit.",
                allowed_formats=("JPEG", "PNG", "WEBP", "GIF"),
                unsupported_error="Unsupported image format. Please upload JPG, PNG, WebP, or GIF.",
            )
        except serializers.ValidationError as exc:
            msg = exc.detail if isinstance(exc.detail, str) else exc.detail[0]
            return Response({"error": msg}, status=status.HTTP_400_BAD_REQUEST)

        import re
        import secrets

        clean_slug = re.sub(r"[^a-z0-9_-]", "", self.store.slug.lower())
        if not clean_slug:
            return Response({"error": "Invalid store context."}, status=status.HTTP_400_BAD_REQUEST)

        stem = f"prod_{int(timezone.now().timestamp())}_{secrets.token_hex(8)}"
        filename = f"{stem}{ext}"

        if is_cloudinary_configured():
            sanitized_file = SimpleUploadedFile(filename, cleaned_bytes, content_type=mime)
            try:
                url = upload_store_image_to_cloudinary(
                    uploaded_file=sanitized_file,
                    clean_store_slug=clean_slug,
                    public_id=stem,
                    store_id=self.store.id,
                )
            except CloudinaryUploadError as exc:
                return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        elif is_local_media_allowed():
            base_dir = (settings.BASE_DIR.parent / "frontend" / "public" / "uploads" / "stores" / clean_slug / "products").resolve()
            trusted_root = (settings.BASE_DIR.parent / "frontend" / "public" / "uploads").resolve()

            if not str(base_dir).startswith(str(trusted_root)):
                return Response({"error": "Invalid upload destination."}, status=status.HTTP_400_BAD_REQUEST)

            base_dir.mkdir(parents=True, exist_ok=True)
            file_path = base_dir / filename

            with open(file_path, "wb+") as dest:
                dest.write(cleaned_bytes)

            url = f"/uploads/stores/{clean_slug}/products/{filename}"
        else:
            return Response(
                {"error": "Cloud media storage is not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        MerchantAuditLog.objects.create(
            store=self.store,
            actor=request.user,
            action="MEDIA_UPLOAD",
            entity_type="MediaAsset",
            entity_id=filename,
            details={"filename": filename, "url": url, "size": len(cleaned_bytes)},
            ip_address=get_client_ip(request),
        )

        return Response({
            "success": True,
            "filename": filename,
            "url": url,
            "relativeUrl": url,
        }, status=status.HTTP_201_CREATED)


def process_theme_image(uploaded_file, asset_type: str) -> tuple[bytes, str, str]:
    """
    Validates that uploaded_file is a genuine image (JPEG, PNG, or WebP) using Pillow,
    rejects SVGs, enforces strict size limits (hero: 5MB, logo: 2MB),
    strips EXIF/GPS metadata, and returns (cleaned_bytes, extension, mime_type).
    """
    max_size = 5 * 1024 * 1024 if asset_type == "hero" else 2 * 1024 * 1024
    limit_mb = 5 if asset_type == "hero" else 2
    return _validate_and_strip_image(
        uploaded_file,
        max_size=max_size,
        size_error=f"{asset_type.capitalize()} image size exceeds {limit_mb}MB limit.",
        allowed_formats=("JPEG", "PNG", "WEBP"),
        unsupported_error="Unsupported image format. Please upload JPG, PNG, or WebP.",
    )


class MerchantThemeMediaUploadView(StoreMerchantMixin, APIView):
    """
    Authenticated and store-member-only signed image upload for store branding (hero banner and logo).
    Enforces per-user rate limiting, Pillow-based content verification, EXIF stripping,
    strict size limits (hero: 5MB, logo: 2MB), and stores assets under shopcraft/stores/{store.id}_{slug}/theme/.
    Returns 404 for non-members, keeping RLS intact.
    """
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "theme_media_upload"

    def permission_denied(self, request, message=None, code=None):
        raise Http404("Store not found.")

    def post(self, request, store_slug):
        if self.member_role != "OWNER":
            return Response(
                {"detail": "Only store owners can upload store branding media."},
                status=status.HTTP_403_FORBIDDEN,
            )

        asset_type = str(request.data.get("asset_type") or "hero").strip().lower()
        if asset_type not in ("hero", "logo"):
            return Response({"error": "Invalid asset_type. Must be 'hero' or 'logo'."}, status=status.HTTP_400_BAD_REQUEST)

        uploaded_file = request.FILES.get("file")
        if not uploaded_file:
            return Response({"error": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            cleaned_bytes, ext, mime = process_theme_image(uploaded_file, asset_type)
        except serializers.ValidationError as exc:
            msg = exc.detail if isinstance(exc.detail, str) else exc.detail[0]
            return Response({"error": msg}, status=status.HTTP_400_BAD_REQUEST)

        import re
        import secrets
        from pathlib import Path

        clean_slug = re.sub(r"[^a-z0-9_-]", "", self.store.slug.lower())
        if not clean_slug:
            return Response({"error": "Invalid store context."}, status=status.HTTP_400_BAD_REQUEST)

        stem = f"store_{self.store.id}_{asset_type}_{int(timezone.now().timestamp())}_{secrets.token_hex(6)}"
        filename = f"{stem}{ext}"

        if is_cloudinary_configured():
            try:
                url = upload_theme_image_to_cloudinary(
                    file_bytes=cleaned_bytes,
                    filename=filename,
                    content_type=mime,
                    store_id=self.store.id,
                    clean_store_slug=clean_slug,
                    asset_type=asset_type,
                    public_id=stem,
                )
            except CloudinaryUploadError as exc:
                return Response({"error": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        elif is_local_media_allowed():
            base_dir = (
                settings.BASE_DIR.parent
                / "frontend"
                / "public"
                / "uploads"
                / "stores"
                / f"{self.store.id}_{clean_slug}"
                / "theme"
            ).resolve()
            trusted_root = (settings.BASE_DIR.parent / "frontend" / "public" / "uploads").resolve()

            if not str(base_dir).startswith(str(trusted_root)):
                return Response({"error": "Invalid upload destination."}, status=status.HTTP_400_BAD_REQUEST)

            base_dir.mkdir(parents=True, exist_ok=True)
            file_path = base_dir / filename

            with open(file_path, "wb+") as dest:
                dest.write(cleaned_bytes)

            url = f"/uploads/stores/{self.store.id}_{clean_slug}/theme/{filename}"
        else:
            return Response(
                {"error": "Cloud media storage is not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        MerchantAuditLog.objects.create(
            store=self.store,
            actor=request.user,
            action="MEDIA_UPLOAD",
            entity_type="ThemeAsset",
            entity_id=filename,
            details={
                "asset_type": asset_type,
                "filename": filename,
                "url": url,
                "size": len(cleaned_bytes),
            },
            ip_address=get_client_ip(request),
        )

        full_public_id = f"shopcraft/stores/{self.store.id}_{clean_slug}/theme/{stem}"

        return Response(
            {
                "success": True,
                "filename": filename,
                "url": url,
                "public_id": full_public_id,
            },
            status=status.HTTP_201_CREATED,
        )

class MerchantInventoryListView(StoreMerchantMixin, APIView):
    """
    Store-scoped inventory overview & SKU stock listing for shop owners and staff.
    Supports ?status=all|low|out|tracked and ?q=<search> filtering.
    """

    def get(self, request, store_slug):
        status_filter = str(request.query_params.get("status", "all")).strip().lower()
        q = str(request.query_params.get("q", "")).strip()

        base_qs = (
            Variant.objects.for_store(self.store)
            .select_related("product")
            .filter(is_active=True, product__is_active=True)
        )

        summary_agg = base_qs.aggregate(
            total_variants=Count("id"),
            tracked_count=Count("id", filter=Q(track_inventory=True)),
            low_stock_count=Count(
                "id",
                filter=Q(
                    track_inventory=True,
                    stock_quantity__gt=0,
                    stock_quantity__lte=F("low_stock_threshold"),
                ),
            ),
            out_of_stock_count=Count(
                "id",
                filter=Q(in_stock=False) | Q(track_inventory=True, stock_quantity=0),
            ),
            total_units=Sum("stock_quantity", filter=Q(track_inventory=True)),
        )

        qs = base_qs
        if status_filter == "low":
            qs = qs.filter(
                track_inventory=True,
                stock_quantity__gt=0,
                stock_quantity__lte=F("low_stock_threshold"),
            )
        elif status_filter == "out":
            qs = qs.filter(Q(in_stock=False) | Q(track_inventory=True, stock_quantity=0))
        elif status_filter == "tracked":
            qs = qs.filter(track_inventory=True)

        if q:
            qs = qs.filter(
                Q(product__name__icontains=q)
                | Q(label__icontains=q)
                | Q(sku__icontains=q)
            )

        page, page_size, offset = _page_params(request)
        total = qs.count()
        items_list = list(
            qs.order_by("-track_inventory", "stock_quantity", "product__name", "id")[offset:offset + page_size]
        )
        items = [
            {
                "id": v.id,
                "product_id": v.product_id,
                "product_name": v.product.name,
                "product_slug": v.product.slug,
                "product_image_url": v.product.image_url,
                "label": v.label,
                "sku": v.sku,
                "price_minor": v.price_minor,
                "in_stock": v.in_stock,
                "track_inventory": v.track_inventory,
                "stock_quantity": v.stock_quantity,
                "low_stock_threshold": v.low_stock_threshold,
                "is_low_stock": v.is_low_stock,
                "is_out_of_stock": v.is_out_of_stock,
                "updated_at": v.updated_at.isoformat(),
            }
            for v in items_list
        ]

        return Response({
            "summary": {
                "total_variants": summary_agg["total_variants"] or 0,
                "tracked_count": summary_agg["tracked_count"] or 0,
                "low_stock_count": summary_agg["low_stock_count"] or 0,
                "out_of_stock_count": summary_agg["out_of_stock_count"] or 0,
                "total_units": summary_agg["total_units"] or 0,
            },
            "items": items,
            "pagination": _page_meta(total, page, page_size),
        })


# -----------------------------------------------------------------------------
# Slice 6 Views (Analytics, Discounts, Staff RBAC) & URL Patterns
# -----------------------------------------------------------------------------

from stores.analytics_discounts_api import build_slice6_views

_slice6_views = build_slice6_views(StoreMerchantMixin)
MerchantAnalyticsView = _slice6_views["MerchantAnalyticsView"]
MerchantDiscountListCreateView = _slice6_views["MerchantDiscountListCreateView"]
MerchantDiscountDetailView = _slice6_views["MerchantDiscountDetailView"]
MerchantStaffListCreateView = _slice6_views["MerchantStaffListCreateView"]
MerchantStaffDetailView = _slice6_views["MerchantStaffDetailView"]

from stores.storefront_account_api import (
    StorefrontAccountDetailView,
    StorefrontCustomerOrdersView,
    StorefrontGoogleAuthView,
    StorefrontOTPRequestView,
    StorefrontOTPVerifyView,
)

urlpatterns = [
    # Store Creation & Slug Validation
    path("stores/check-slug/", StoreSlugCheckView.as_view(), name="store_check_slug"),
    path("stores/create/", StoreCreateView.as_view(), name="store_create"),
    path("stores/my-stores/", MerchantMyStoresView.as_view(), name="merchant_my_stores"),
    path("merchant/my-stores/", MerchantMyStoresView.as_view(), name="merchant_my_stores_alt"),

    # Public Storefront
    path("stores/sitemap/", StorePublicSitemapView.as_view(), name="store_public_sitemap"),
    path("stores/<slug:store_slug>/", StoreDetailView.as_view(), name="store_public_detail"),
    path("stores/<slug:store_slug>/catalog/", StoreCatalogView.as_view(), name="store_public_catalog"),
    path("stores/<slug:store_slug>/products/<str:product_ref>/", StorePublicProductDetailView.as_view(), name="store_public_product_detail"),
    path("stores/<slug:store_slug>/account/", StorefrontAccountDetailView.as_view(), name="storefront_account_detail"),
    path("stores/<slug:store_slug>/account/orders/", StorefrontCustomerOrdersView.as_view(), name="storefront_customer_orders"),
    path("stores/<slug:store_slug>/account/otp/request/", StorefrontOTPRequestView.as_view(), name="storefront_otp_request"),
    path("stores/<slug:store_slug>/account/otp/verify/", StorefrontOTPVerifyView.as_view(), name="storefront_otp_verify"),
    path("stores/<slug:store_slug>/account/google/", StorefrontGoogleAuthView.as_view(), name="storefront_google_auth"),
    path("stores/<slug:store_slug>/customer/bootstrap/", CustomerBootstrapView.as_view(), name="store_customer_bootstrap"),
    path("stores/<slug:store_slug>/checkout/quote/", StoreCheckoutQuoteView.as_view(), name="store_checkout_quote"),
    path("stores/<slug:store_slug>/checkout/place/", StoreCheckoutPlaceView.as_view(), name="store_checkout_place"),
    path("stores/<slug:store_slug>/checkout/khalti-verify/", StoreKhaltiVerifyView.as_view(), name="store_khalti_verify"),
    path("stores/<slug:store_slug>/orders/", ShopperOrderListView.as_view(), name="shopper_order_list"),
    path("stores/<slug:store_slug>/orders/<int:order_id>/", ShopperOrderDetailView.as_view(), name="shopper_order_detail"),
    path("stores/<slug:store_slug>/public-orders/<str:order_id>/", StorePublicOrderDetailView.as_view(), name="store_public_order_detail"),
    path("stores/<slug:store_slug>/public-orders/<str:order_id>/pay/", StorePublicOrderPayView.as_view(), name="store_public_order_pay"),

    # Merchant Console
    path("merchant/stores/<slug:store_slug>/overview/", MerchantStoreOverviewView.as_view(), name="merchant_store_overview"),
    path("merchant/stores/<slug:store_slug>/analytics/", MerchantAnalyticsView.as_view(), name="merchant_store_analytics"),
    path("merchant/stores/<slug:store_slug>/discounts/", MerchantDiscountListCreateView.as_view(), name="merchant_discount_list_create"),
    path("merchant/stores/<slug:store_slug>/discounts/<int:discount_id>/", MerchantDiscountDetailView.as_view(), name="merchant_discount_detail"),
    path("merchant/stores/<slug:store_slug>/staff/", MerchantStaffListCreateView.as_view(), name="merchant_staff_list_create"),
    path("merchant/stores/<slug:store_slug>/staff/<int:membership_id>/", MerchantStaffDetailView.as_view(), name="merchant_staff_detail"),
    path("merchant/stores/<slug:store_slug>/settings/", MerchantStoreSettingsView.as_view(), name="merchant_store_settings"),
    path("merchant/stores/<slug:store_slug>/media/upload/", MerchantMediaUploadView.as_view(), name="merchant_media_upload"),
    path("merchant/stores/<slug:store_slug>/media/theme/upload/", MerchantThemeMediaUploadView.as_view(), name="merchant_theme_media_upload"),
    path("merchant/stores/<slug:store_slug>/audit-logs/", MerchantAuditLogListView.as_view(), name="merchant_audit_logs"),
    path("merchant/stores/<slug:store_slug>/products/", MerchantProductListCreateView.as_view(), name="merchant_product_list_create"),
    path("merchant/stores/<slug:store_slug>/products/<int:product_id>/", MerchantProductDetailView.as_view(), name="merchant_product_detail"),
    path("merchant/stores/<slug:store_slug>/products/<int:product_id>/variants/", MerchantVariantListCreateView.as_view(), name="merchant_variant_list_create"),
    path("merchant/stores/<slug:store_slug>/products/<int:product_id>/variants/<int:variant_id>/", MerchantVariantDetailView.as_view(), name="merchant_variant_detail"),
    path("merchant/stores/<slug:store_slug>/inventory/", MerchantInventoryListView.as_view(), name="merchant_inventory_list"),
    path("merchant/stores/<slug:store_slug>/orders/", MerchantOrderListView.as_view(), name="merchant_order_list"),
    path("merchant/stores/<slug:store_slug>/orders/<int:order_id>/", MerchantOrderDetailView.as_view(), name="merchant_order_detail"),
    path("merchant/stores/<slug:store_slug>/orders/<int:order_id>/transition/", MerchantOrderStatusTransitionView.as_view(), name="merchant_order_transition"),
    path("merchant/stores/<slug:store_slug>/customers/", MerchantCustomerListView.as_view(), name="merchant_customer_list"),
    path("merchant/stores/<slug:store_slug>/customers/<int:customer_id>/", MerchantCustomerDetailView.as_view(), name="merchant_customer_detail"),
]
