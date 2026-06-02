from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal
from datetime import timedelta

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from car_trading.models import (
    Contract,
    Address,
    Favorite,
    BrowsingHistory,
    Consultation,
    ApiSessionToken,
    Profile,
    Promotion,
    Transaction as TradeTransaction,
    Vehicle,
    VehicleVerification,
)
from car_trading.services import (
    BusinessError,
    accept_transaction,
    auto_cancel_expired_transactions,
    cancel_transaction,
    confirm_delivery,
    create_transaction,
    ensure_profile,
    get_role,
    pay_transaction,
    reject_transaction,
)
from car_trading.state import TransactionStatus, VehicleStatus
from car_trading.recommender import (
    collect_user_profile_signals,
    get_recommender,
    heuristic_recommend_score,
)


def _json_body(request):
    try:
        return json.loads(request.body.decode("utf-8") or "{}")
    except json.JSONDecodeError:
        return {}


def _require_auth(request):
    if not request.user or not request.user.is_authenticated:
        raise PermissionDenied("未登录")


def _vehicle_to_dict(v: Vehicle, *, include_merchant=True):
    return {
        "id": v.id,
        "title": v.title,
        "model_name": v.model_name,
        "vehicle_type": v.vehicle_type,
        "price": str(v.price),
        "mileage_km": v.mileage_km,
        "transfer_count": v.transfer_count,
        "description": v.description,
        "vehicle_tags": v.vehicle_tags,
        "status": v.status,
        "trade_quota_total": v.trade_quota_total,
        "trade_quota_remaining": v.trade_quota_remaining,
        "active_trade_transaction_id": v.active_trade_transaction_id,
        "vehicle_images": v.vehicle_images or [],
        "merchant_id": v.merchant_id,
        "merchant_username": v.merchant.username if include_merchant else None,
    }


def _transaction_to_dict(t: TradeTransaction, *, for_user: User | None = None):
    # UI-friendly view of the timeline:
    # - use timestamps rather than relying on a PAID status to keep backend simple.
    paid_step = bool(t.paid_at)
    return {
        "id": t.id,
        "status": t.status,
        "user_id": t.user_id,
        "user_username": t.user.username if hasattr(t, "user") and t.user_id else None,
        "merchant_id": t.merchant_id,
        "merchant_username": t.merchant.username if t.merchant_id else None,
        "vehicle": {
            "id": t.vehicle_id,
            "title": t.vehicle.title,
            "price_snapshot": str(t.vehicle_price_snapshot),
        },
        "requested_at": t.requested_at.isoformat(),
        "expires_at": t.expires_at.isoformat(),
        "responded_at": t.responded_at.isoformat() if t.responded_at else None,
        "reject_reason": t.reject_reason,
        "payment": {
            "paid_at": t.paid_at.isoformat() if t.paid_at else None,
            "payment_no": t.payment_no,
            "vehicle_price_snapshot": str(t.vehicle_price_snapshot),
            "discount_amount": str(t.discount_amount),
            "payable_amount": str(t.payable_amount),
            "promotion_name": t.promotion_name,
            "paid_step": paid_step,
        },
        "delivery": {
            "delivered_at": t.delivered_at.isoformat() if t.delivered_at else None,
        },
        "timestamps": {
            "created_at": t.created_at.isoformat(),
            "updated_at": t.updated_at.isoformat(),
        },
    }


def _require_admin(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    return None


def _cleanup_expired_deleted_vehicles():
    now = timezone.now()
    Vehicle.objects.filter(deleted_at__isnull=False, delete_after__lte=now).delete()


@csrf_exempt
@require_http_methods(["GET"])
def api_contract_detail(request, transaction_id: int):
    """
    Get contract snapshot info for a given transaction.
    - buyer can view own transactions
    - merchant can view own merchant transactions
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)

    role = get_role(request.user)
    try:
        t = TradeTransaction.objects.select_related("user", "merchant").get(pk=transaction_id)
    except TradeTransaction.DoesNotExist:
        return JsonResponse({"error": "transaction not found"}, status=404)

    if t.user_id != request.user.id and not (role == "MERCHANT" and t.merchant_id == request.user.id):
        return JsonResponse({"error": "forbidden"}, status=403)

    try:
        c = Contract.objects.get(transaction=t)
    except Contract.DoesNotExist:
        return JsonResponse({"error": "contract not found"}, status=404)

    return JsonResponse(
        {
            "contract": {
                "id": c.id,
                "status": c.status,
                "contract_title": c.contract_title,
                "contract_meta": c.contract_meta,
                "created_at": c.created_at.isoformat(),
            }
        }
    )


@csrf_exempt
@require_http_methods(["POST"])
def api_vehicles_create(request):
    """
    Merchant publishes vehicle (default status DRAFT).
    Admin must approve to make it visible in user search.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    body = _json_body(request)
    title = (body.get("title") or "").strip()
    price = body.get("price")
    if not title or price is None:
        return JsonResponse({"error": "title/price required"}, status=400)

    v = Vehicle.objects.create(
        merchant=request.user,
        title=title,
        model_name=(body.get("modelName") or "").strip(),
        vehicle_type=(body.get("vehicleType") or "").strip(),
        price=Decimal(str(price)),
        mileage_km=int(body.get("mileageKm") or 0),
        transfer_count=int(body.get("transferCount") or 0),
        description=(body.get("description") or "").strip(),
        vehicle_tags=body.get("vehicleTags") or [],
        vehicle_images=body.get("vehicleImages") or [],
        status=VehicleStatus.DRAFT,
        trade_quota_total=int(body.get("tradeQuotaTotal") or 1),
        trade_quota_remaining=int(body.get("tradeQuotaTotal") or 1),
    )
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


def _parse_iso_datetime(s: str | None):
    if not s:
        return None
    # Accept "YYYY-MM-DDTHH:mm:ss" and "YYYY-MM-DD HH:mm:ss"
    s = s.replace(" ", "T")
    try:
        dt = datetime.fromisoformat(s)
        # If no timezone info provided, make it aware in project timezone.
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt)
        return dt
    except Exception:
        return None


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_vehicle_approve(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    try:
        v = Vehicle.objects.get(pk=vehicle_id, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)

    # Approving makes it searchable for users.
    v.status = VehicleStatus.APPROVED
    if v.trade_quota_remaining <= 0:
        v.trade_quota_remaining = max(0, v.trade_quota_total)
    v.save(update_fields=["status", "trade_quota_remaining"])
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_vehicle_offline(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    try:
        v = Vehicle.objects.get(pk=vehicle_id, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)
    v.status = VehicleStatus.OFFLINE
    v.save(update_fields=["status"])
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["DELETE"])
def api_admin_vehicle_delete(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    try:
        v = Vehicle.objects.get(pk=vehicle_id, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)

    if TradeTransaction.objects.filter(vehicle=v).exists():
        return JsonResponse({"error": "该车辆已有交易记录，不能删除"}, status=400)

    now = timezone.now()
    v.deleted_at = now
    v.delete_after = now + timedelta(days=30)
    v.active_trade_transaction_id = None
    v.save(update_fields=["deleted_at", "delete_after", "active_trade_transaction_id", "updated_at"])
    return JsonResponse({"ok": True})


@csrf_exempt
@require_http_methods(["GET"])
def api_admin_recycle_vehicles_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    _cleanup_expired_deleted_vehicles()
    qs = Vehicle.objects.select_related("merchant").filter(deleted_at__isnull=False).order_by("-deleted_at")
    items = []
    for v in qs[:200]:
        d = _vehicle_to_dict(v)
        d["merchant_username"] = v.merchant.username
        d["deleted_at"] = v.deleted_at.isoformat() if v.deleted_at else None
        d["delete_after"] = v.delete_after.isoformat() if v.delete_after else None
        items.append(d)
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_recycle_vehicle_restore(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    _cleanup_expired_deleted_vehicles()
    try:
        v = Vehicle.objects.get(pk=vehicle_id, deleted_at__isnull=False)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)
    v.deleted_at = None
    v.delete_after = None
    v.save(update_fields=["deleted_at", "delete_after", "updated_at"])
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["GET"])
def api_admin_vehicles_list(request):
    """
    Admin can list all vehicles (DRAFT/APPROVED/OFFLINE...).
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)

    status = (request.GET.get("status") or "").strip()
    _cleanup_expired_deleted_vehicles()
    qs = Vehicle.objects.select_related("merchant").filter(deleted_at__isnull=True).order_by("-updated_at")
    if status:
        qs = qs.filter(status=status)

    items = []
    for v in qs[:200]:
        d = _vehicle_to_dict(v)
        # For admin table: include merchant username explicitly.
        d["merchant_username"] = v.merchant.username
        items.append(d)

    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_promotions_create(request):
    """
    Admin creates a promotion.
    Discount calculation is applied at transaction accept-time (no stacking).
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)

    body = _json_body(request)
    name = (body.get("name") or "").strip()
    discount_type = (body.get("discountType") or "PERCENT").strip().upper()
    discount_value = body.get("discountValue")
    priority = int(body.get("priority") or 0)
    required_vehicle_tag = (body.get("requiredVehicleTag") or "").strip() or None

    if not name or discount_value is None:
        return JsonResponse({"error": "name/discountValue required"}, status=400)

    promo = Promotion.objects.create(
        name=name,
        status=Promotion.STATUS_ACTIVE,
        start_at=_parse_iso_datetime(body.get("startAt")),
        end_at=_parse_iso_datetime(body.get("endAt")),
        discount_type=discount_type,
        discount_value=Decimal(str(discount_value)),
        min_price=(Decimal(str(body["minPrice"])) if body.get("minPrice") is not None else None),
        max_price=(Decimal(str(body["maxPrice"])) if body.get("maxPrice") is not None else None),
        max_discount=(Decimal(str(body["maxDiscount"])) if body.get("maxDiscount") is not None else None),
        required_vehicle_tag=required_vehicle_tag,
        priority=priority,
    )
    return JsonResponse({"ok": True, "promotion": {"id": promo.id, "name": promo.name}})


@csrf_exempt
@require_http_methods(["GET"])
def api_admin_users_list(request):
    denied = _require_admin(request)
    if denied:
        return denied

    keyword = (request.GET.get("keyword") or "").strip()
    role = (request.GET.get("role") or "").strip().upper()
    is_active = (request.GET.get("isActive") or "").strip()

    qs = User.objects.all().order_by("-date_joined")
    if keyword:
        qs = qs.filter(username__icontains=keyword)
    if is_active in ["true", "false", "1", "0"]:
        qs = qs.filter(is_active=is_active in ["true", "1"])

    # Role filter is stored in Profile
    if role in ["USER", "MERCHANT", "ADMIN"]:
        qs = qs.filter(profile__role=role)

    items = []
    for u in qs.select_related("profile")[:300]:
        try:
            prof = u.profile
            u_role = prof.role
            phone = prof.phone or ""
        except Exception:
            u_role = "USER"
            phone = ""
        items.append(
            {
                "id": u.id,
                "username": u.username,
                "role": u_role,
                "phone": phone,
                "is_active": bool(u.is_active),
                "date_joined": u.date_joined.isoformat() if u.date_joined else None,
            }
        )
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_user_update(request, user_id: int):
    denied = _require_admin(request)
    if denied:
        return denied

    body = _json_body(request)
    role = (body.get("role") or "").strip().upper()
    phone = body.get("phone")
    is_active = body.get("isActive")

    try:
        u = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return JsonResponse({"error": "user not found"}, status=404)

    # Block modifying self to reduce accidental lock-out in MVP
    if u.id == request.user.id and (is_active is False or str(is_active).lower() in ["false", "0"]):
        return JsonResponse({"error": "不能禁用当前登录管理员账号"}, status=400)

    if is_active is not None:
        u.is_active = bool(is_active) if isinstance(is_active, bool) else str(is_active).lower() in ["true", "1"]
        u.save(update_fields=["is_active"])

    prof = ensure_profile(u)
    if role in ["USER", "MERCHANT", "ADMIN"]:
        prof.role = role
    if phone is not None:
        prof.phone = (str(phone) or "").strip()[:32]
    prof.save(update_fields=["role", "phone"])

    return JsonResponse({"ok": True, "user": {"id": u.id, "username": u.username, "role": prof.role, "is_active": u.is_active}})


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_user_create(request):
    denied = _require_admin(request)
    if denied:
        return denied

    body = _json_body(request)
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""
    role = (body.get("role") or "USER").strip().upper()
    phone = (body.get("phone") or "").strip()
    is_active = body.get("isActive")

    if not username or not password:
        return JsonResponse({"error": "username/password required"}, status=400)

    if User.objects.filter(username=username).exists():
        return JsonResponse({"error": "username already exists"}, status=400)

    if role not in ["USER", "MERCHANT", "ADMIN"]:
        role = "USER"

    if phone and len(phone) > 32:
        return JsonResponse({"error": "phone too long"}, status=400)

    u = User.objects.create_user(username=username, password=password)
    if is_active is not None:
        u.is_active = bool(is_active) if isinstance(is_active, bool) else str(is_active).lower() in ["true", "1"]
        u.save(update_fields=["is_active"])

    prof = ensure_profile(u)
    prof.role = role
    if phone:
        prof.phone = phone
        prof.save(update_fields=["role", "phone"])
    else:
        prof.save(update_fields=["role"])

    return JsonResponse(
        {
            "ok": True,
            "user": {
                "id": u.id,
                "username": u.username,
                "role": prof.role,
                "phone": prof.phone or "",
                "is_active": u.is_active,
            },
        }
    )


@csrf_exempt
@require_http_methods(["GET"])
def api_admin_transactions_list(request):
    denied = _require_admin(request)
    if denied:
        return denied

    status = (request.GET.get("status") or "").strip()
    keyword = (request.GET.get("keyword") or "").strip()
    vehicle_id = (request.GET.get("vehicleId") or "").strip()

    qs = (
        TradeTransaction.objects.select_related("user", "merchant", "vehicle", "vehicle__merchant")
        .all()
        .order_by("-created_at")
    )
    if status:
        qs = qs.filter(status=status)
    if vehicle_id:
        try:
            qs = qs.filter(vehicle_id=int(vehicle_id))
        except Exception:
            pass
    if keyword:
        from django.db.models import Q

        qs = qs.filter(
            Q(vehicle__title__icontains=keyword)
            | Q(user__username__icontains=keyword)
            | Q(merchant__username__icontains=keyword)
        )

    items = [_transaction_to_dict(t, for_user=request.user) for t in qs[:300]]
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["GET"])
def api_admin_transaction_detail(request, transaction_id: int):
    denied = _require_admin(request)
    if denied:
        return denied

    try:
        t = (
            TradeTransaction.objects.select_related("user", "merchant", "vehicle", "vehicle__merchant")
            .get(pk=transaction_id)
        )
    except TradeTransaction.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)

    return JsonResponse({"transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["POST"])
def api_register(request):
    body = _json_body(request)
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""
    role = (body.get("role") or "USER").strip().upper()
    if not username or not password:
        return JsonResponse({"error": "username/password required"}, status=400)
    if User.objects.filter(username=username).exists():
        return JsonResponse({"error": "username already exists"}, status=400)
    if role not in ["USER", "MERCHANT"]:
        return JsonResponse({"error": "role must be USER or MERCHANT"}, status=400)
    u = User.objects.create_user(username=username, password=password)
    prof = ensure_profile(u)
    prof.role = role
    prof.save(update_fields=["role"])
    return JsonResponse({"ok": True, "user_id": u.id, "role": prof.role})


@csrf_exempt
@require_http_methods(["POST"])
def api_auth_login(request):
    body = _json_body(request)
    username = (body.get("username") or "").strip()
    password = body.get("password") or ""
    u = authenticate(request, username=username, password=password)
    if not u:
        return JsonResponse({"error": "用户名或密码错误"}, status=401)
    if not u.is_active:
        return JsonResponse({"error": "账号已被禁用"}, status=403)
    role = get_role(u)
    token = ApiSessionToken.objects.create(
        user=u,
        token=ApiSessionToken.new_token(),
        expires_at=timezone.now() + timedelta(days=7),
    )
    return JsonResponse({"ok": True, "user_id": u.id, "role": role, "token": token.token, "token_expires_at": token.expires_at.isoformat()})


@csrf_exempt
@require_http_methods(["POST"])
def api_auth_logout(request):
    tok = getattr(request, "api_token", None)
    if tok and tok.revoked_at is None:
        tok.revoked_at = timezone.now()
        tok.save(update_fields=["revoked_at"])
    return JsonResponse({"ok": True})


@require_http_methods(["GET"])
def api_me(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    # expose phone for personal center
    phone = ""
    display_name = ""
    try:
        phone = request.user.profile.phone
    except Exception:
        phone = ""
    try:
        display_name = request.user.profile.display_name
    except Exception:
        display_name = ""
    if not display_name:
        display_name = request.user.username
    return JsonResponse(
        {
            "user_id": request.user.id,
            "username": request.user.username,
            "role": role,
            "displayName": display_name,
            "phone": phone,
        }
    )


@csrf_exempt
@require_http_methods(["POST"])
def api_me_profile_update(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    body = _json_body(request)
    phone = (body.get("phone") or "").strip()
    if phone and len(phone) > 32:
        return JsonResponse({"error": "phone too long"}, status=400)
    # Block username editing: username is immutable login identifier.
    if "username" in body:
        return JsonResponse({"error": "username cannot be edited"}, status=400)

    display_name = body.get("displayName", None)
    if display_name is not None:
        display_name = (str(display_name) or "").strip()

    prof = ensure_profile(request.user)
    prof.phone = phone
    if display_name is not None:
        prof.display_name = display_name

    update_fields = ["phone"]
    if display_name is not None:
        update_fields.append("display_name")
    prof.save(update_fields=update_fields)

    return JsonResponse({"ok": True, "phone": prof.phone, "displayName": prof.display_name})


@csrf_exempt
@require_http_methods(["GET"])
def api_vehicles_list(request):
    # Minimal search:
    # - only approved vehicles
    # - optional price range filters
    _cleanup_expired_deleted_vehicles()
    qs = Vehicle.objects.filter(status=VehicleStatus.APPROVED, deleted_at__isnull=True).order_by("-updated_at")
    min_price = request.GET.get("minPrice")
    max_price = request.GET.get("maxPrice")
    if min_price:
        qs = qs.filter(price__gte=Decimal(min_price))
    if max_price:
        qs = qs.filter(price__lte=Decimal(max_price))

    # Multi-condition filters (for "vehicle search")
    model_name = (request.GET.get("modelName") or "").strip()
    keyword = (request.GET.get("keyword") or "").strip()
    sort = (request.GET.get("sort") or "").strip().lower()
    from django.db.models import Q
    if keyword:
        # keyword searches across common fields to support "车辆检索" multi维筛选
        qs = qs.filter(
            Q(title__icontains=keyword)
            | Q(model_name__icontains=keyword)
            | Q(description__icontains=keyword)
            | Q(merchant__username__icontains=keyword)
        )
    if model_name:
        # model_name stored as a plain string, so we do a contains match
        qs = qs.filter(model_name__icontains=model_name)

    mileage_min = request.GET.get("mileageMin")
    mileage_max = request.GET.get("mileageMax")
    if mileage_min:
        qs = qs.filter(mileage_km__gte=int(mileage_min))
    if mileage_max:
        qs = qs.filter(mileage_km__lte=int(mileage_max))

    transfer_count = request.GET.get("transferCount")
    if transfer_count:
        qs = qs.filter(transfer_count=int(transfer_count))

    vehicle_type = (request.GET.get("vehicleType") or "").strip()
    if vehicle_type:
        qs = qs.filter(vehicle_type=vehicle_type)

    tags = request.GET.get("vehicleTags")
    wanted_tags = []
    if tags:
        # tags input is comma-separated; JSONField contains list of strings.
        wanted_tags = [t.strip() for t in tags.split(",") if t.strip()]

    # Sorting for non-recommend modes (keep paging consistent).
    if sort and sort != "recommend":
        if sort == "pricedesc":
            qs = qs.order_by("-price")
        elif sort == "priceasc":
            qs = qs.order_by("price")
        elif sort == "mileageasc":
            qs = qs.order_by("mileage_km")
        elif sort == "updateddesc":
            qs = qs.order_by("-updated_at")

    page = int(request.GET.get("page") or 1)
    page_size = int(request.GET.get("pageSize") or 10)
    start = (page - 1) * page_size

    # Personalized recommendation (neural-first, heuristic fallback):
    # - Keep current MVP candidate limiting for performance.
    # - When neural artifacts exist, use them to re-rank and return explain fields.
    if sort == "recommend" and request.user.is_authenticated:
        # Evaluate only first N candidates for MVP performance.
        candidates = list(qs[: max(200, start + page_size)])
        if wanted_tags:
            candidates = [
                v for v in candidates if set(v.vehicle_tags or []).intersection(set(wanted_tags))
            ]

        cand_ids = [int(v.id) for v in candidates]
        fav_tags, avg_price, favorited_vehicle_ids, browsed_vehicle_ids = collect_user_profile_signals(
            request.user, wanted_vehicle_ids=cand_ids
        )

        rec = get_recommender()
        neural_scores = {}
        if rec.is_available():
            neural_scores = rec.score_user_candidates(user_id=request.user.id, candidate_vehicle_ids=cand_ids)

        def final_score(v: Vehicle) -> float:
            h = heuristic_recommend_score(fav_tags=fav_tags, avg_price=avg_price, vehicle=v)
            return float(neural_scores.get(int(v.id), h))

        candidates.sort(key=final_score, reverse=True)
        items = candidates[start : start + page_size]

        result_items = []
        for v in items:
            base = _vehicle_to_dict(v)
            score = final_score(v)
            reasons = rec.explain_for_vehicle(
                user_id=request.user.id,
                vehicle=v,
                user_fav_tags=fav_tags,
                avg_price=avg_price,
                favorited_vehicle_ids=favorited_vehicle_ids,
                browsed_vehicle_ids=browsed_vehicle_ids,
            )
            base["recommendScore"] = score
            base["recommendReasons"] = reasons
            result_items.append(base)

        return JsonResponse({"items": result_items, "page": page, "pageSize": page_size})

    candidates = list(qs[: max(200, start + page_size)])
    if wanted_tags:
        candidates = [v for v in candidates if set(v.vehicle_tags or []).intersection(set(wanted_tags))]
    items = candidates[start : start + page_size]
    return JsonResponse({"items": [_vehicle_to_dict(v) for v in items], "page": page, "pageSize": page_size})


@csrf_exempt
@require_http_methods(["GET"])
def api_vehicles_detail(request, vehicle_id: int):
    try:
        _cleanup_expired_deleted_vehicles()
        v = Vehicle.objects.select_related("merchant").get(pk=vehicle_id, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)

    can_trade = False
    if request.user.is_authenticated:
        can_trade = v.status == VehicleStatus.APPROVED and v.trade_quota_remaining > 0
        # If user already has an active trade, we can disable.
        if request.user:
            # Vehicle-level constraint is enforced in create endpoint anyway.
            pass

    # Record browsing history for authenticated users (used by personal center).
    if request.user.is_authenticated:
        try:
            BrowsingHistory.objects.update_or_create(
                user=request.user,
                vehicle=v,
                defaults={"visited_at": timezone.now()},
            )
        except Exception:
            # In case tables are not migrated yet, avoid breaking vehicle detail.
            pass

    return JsonResponse({"vehicle": _vehicle_to_dict(v), "can_trade": can_trade})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def api_addresses_list_create(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)

    if request.method == "GET":
        qs = Address.objects.filter(user=request.user).order_by("-updated_at")[:50]
        items = [
            {
                "id": a.id,
                "receiver_name": a.receiver_name,
                "phone": a.phone,
                "province": a.province,
                "city": a.city,
                "detail": a.detail,
            }
            for a in qs
        ]
        return JsonResponse({"items": items})

    body = _json_body(request)
    address_id = body.get("addressId")
    receiver_name = (body.get("receiverName") or "").strip()
    phone = (body.get("phone") or "").strip()
    province = (body.get("province") or "").strip()
    city = (body.get("city") or "").strip()
    detail = (body.get("detail") or "").strip()

    if not receiver_name or not phone or not detail:
        return JsonResponse({"error": "receiverName/phone/detail required"}, status=400)

    if address_id:
        a = Address.objects.filter(pk=int(address_id), user=request.user).first()
        if not a:
            return JsonResponse({"error": "address not found"}, status=404)
    else:
        a = Address(user=request.user, receiver_name=receiver_name, phone=phone)

    a.receiver_name = receiver_name
    a.phone = phone
    a.province = province
    a.city = city
    a.detail = detail
    a.save()

    return JsonResponse({"ok": True, "address": {"id": a.id}})


@csrf_exempt
@require_http_methods(["DELETE"])
def api_address_delete(request, address_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    Address.objects.filter(pk=address_id, user=request.user).delete()
    return JsonResponse({"ok": True})


@csrf_exempt
@require_http_methods(["GET"])
def api_browsing_history_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)

    qs = BrowsingHistory.objects.filter(user=request.user).select_related("vehicle", "vehicle__merchant").order_by("-visited_at")[:20]
    items = []
    for b in qs:
        v = b.vehicle
        items.append(
            {
                "vehicleId": v.id,
                "title": v.title,
                "price": str(v.price),
                "mileage_km": v.mileage_km,
                "visited_at": b.visited_at.isoformat(),
            }
        )
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["GET"])
def api_favorites_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "USER":
        return JsonResponse({"error": "forbidden"}, status=403)
    favs = Favorite.objects.filter(user=request.user).select_related("vehicle", "vehicle__merchant").order_by("-created_at")
    return JsonResponse(
        {"items": [{"favorite_id": f.id, "vehicle": _vehicle_to_dict(f.vehicle)} for f in favs]}
    )


@csrf_exempt
@require_http_methods(["POST"])
def api_favorites_create(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "USER":
        return JsonResponse({"error": "forbidden"}, status=403)
    try:
        v = Vehicle.objects.get(pk=vehicle_id, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    Favorite.objects.get_or_create(user=request.user, vehicle=v)
    return JsonResponse({"ok": True})


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def api_favorites_delete(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "USER":
        return JsonResponse({"error": "forbidden"}, status=403)
    Favorite.objects.filter(user=request.user, vehicle_id=vehicle_id).delete()
    return JsonResponse({"ok": True})


@csrf_exempt
@require_http_methods(["POST"])
def api_transactions_create(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "USER":
        return JsonResponse({"error": "forbidden"}, status=403)
    body = _json_body(request)
    vehicle_id = body.get("vehicleId")
    if not vehicle_id:
        return JsonResponse({"error": "vehicleId required"}, status=400)
    try:
        t = create_transaction(user=request.user, vehicle_id=int(vehicle_id))
    except BusinessError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True, "transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["GET"])
def api_transactions_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role == "MERCHANT":
        qs = (
            TradeTransaction.objects.filter(merchant=request.user)
            .select_related("vehicle", "vehicle__merchant")
            .order_by("-created_at")
        )
    else:
        qs = (
            TradeTransaction.objects.filter(user=request.user)
            .select_related("vehicle", "vehicle__merchant")
            .order_by("-created_at")
        )
    items = [_transaction_to_dict(t, for_user=request.user) for t in qs]
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["GET"])
def api_transactions_detail(request, transaction_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    try:
        t = TradeTransaction.objects.select_related("vehicle", "vehicle__merchant").get(pk=transaction_id)
    except TradeTransaction.DoesNotExist:
        return JsonResponse({"error": "not found"}, status=404)

    # For simplicity:
    # - user can view own transactions
    # - merchant can view own merchant transactions
    role = get_role(request.user)
    if t.user_id != request.user.id and not (role == "MERCHANT" and t.merchant_id == request.user.id):
        return JsonResponse({"error": "forbidden"}, status=403)

    return JsonResponse({"transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["POST"])
def api_transactions_cancel(request, transaction_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "USER":
        return JsonResponse({"error": "forbidden"}, status=403)
    try:
        t = cancel_transaction(user=request.user, transaction_id=transaction_id)
    except BusinessError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True, "transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["POST"])
def api_transactions_accept(request, transaction_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)
    try:
        t = accept_transaction(merchant_user=request.user, transaction_id=transaction_id)
    except BusinessError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True, "transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["POST"])
def api_transactions_reject(request, transaction_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)
    body = _json_body(request)
    reason = body.get("reason") or ""
    try:
        t = reject_transaction(merchant_user=request.user, transaction_id=transaction_id, reason=reason)
    except BusinessError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True, "transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["POST"])
def api_transactions_pay(request, transaction_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "USER":
        return JsonResponse({"error": "forbidden"}, status=403)
    body = _json_body(request)
    pay_amount = body.get("payAmount", None)
    try:
        t = pay_transaction(user=request.user, transaction_id=transaction_id, pay_amount=pay_amount)
    except BusinessError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True, "transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["POST"])
def api_transactions_confirm_delivery(request, transaction_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)
    body = _json_body(request)
    delivery_note = body.get("deliveryNote") or ""
    try:
        t = confirm_delivery(merchant_user=request.user, transaction_id=transaction_id, delivery_note=delivery_note)
    except BusinessError as e:
        return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"ok": True, "transaction": _transaction_to_dict(t, for_user=request.user)})


@csrf_exempt
@require_http_methods(["GET"])
def api_merchant_vehicles_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    _cleanup_expired_deleted_vehicles()
    qs = Vehicle.objects.filter(merchant=request.user, deleted_at__isnull=True).order_by("-updated_at")
    items = []

    # Enrich each vehicle with:
    # - favorites count
    # - consultation summary
    # - transaction progress summary
    for v in qs[:200]:
        d = _vehicle_to_dict(v)

        try:
            favorites_count = Favorite.objects.filter(vehicle=v).count()
        except Exception:
            favorites_count = 0

        try:
            consultations_total = Consultation.objects.filter(vehicle=v).count()
            consultations_unread = Consultation.objects.filter(vehicle=v, status="UNREAD").count()
        except Exception:
            consultations_total = 0
            consultations_unread = 0

        # Transaction progress
        try:
            txs = TradeTransaction.objects.filter(vehicle=v, merchant=request.user)
            trade_progress = {
                "requested": txs.filter(status=TransactionStatus.REQUESTED).count(),
                "pending_payment": txs.filter(status=TransactionStatus.PENDING_PAYMENT).count(),
                "pending_delivery": txs.filter(status=TransactionStatus.PENDING_DELIVERY).count(),
                "completed": txs.filter(status=TransactionStatus.COMPLETED).count(),
                "rejected": txs.filter(status=TransactionStatus.MERCHANT_REJECTED).count(),
                "cancelled": txs.filter(status__in=[TransactionStatus.CANCELED_BY_USER, TransactionStatus.AUTO_CANCELED_TIMEOUT]).count(),
            }
            # Latest status for quick UI
            latest = txs.order_by("-updated_at").first()
            latest_status = latest.status if latest else ""
        except Exception:
            trade_progress = {
                "requested": 0,
                "pending_payment": 0,
                "pending_delivery": 0,
                "completed": 0,
                "rejected": 0,
                "cancelled": 0,
            }
            latest_status = ""

        d["favorites_count"] = favorites_count
        d["consultations_total"] = consultations_total
        d["consultations_unread"] = consultations_unread
        d["trade_progress"] = trade_progress
        d["latest_transaction_status"] = latest_status

        items.append(d)

    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["POST"])
def api_merchant_vehicle_offline(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    v.status = VehicleStatus.OFFLINE
    v.save(update_fields=["status"])
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["POST"])
def api_merchant_vehicle_online(request, vehicle_id: int):
    """
    Merchant requests to bring an OFFLINE vehicle back.
    The vehicle will move to UNDER_REVIEW and require admin approval to become APPROVED.
    Disallowed when vehicle has an active trade pointer.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    if v.active_trade_transaction_id:
        return JsonResponse({"error": "车辆正在交易中，暂不能上架"}, status=400)

    # Merchant "online" should require admin approval:
    # move to UNDER_REVIEW so only admin approve makes it APPROVED (tradeable).
    v.status = VehicleStatus.UNDER_REVIEW
    v.save(update_fields=["status"])
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["DELETE"])
def api_merchant_vehicle_delete(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    if TradeTransaction.objects.filter(vehicle=v).exists():
        return JsonResponse({"error": "该车辆已有交易记录，不能删除"}, status=400)

    now = timezone.now()
    v.deleted_at = now
    v.delete_after = now + timedelta(days=30)
    v.active_trade_transaction_id = None
    v.save(update_fields=["deleted_at", "delete_after", "active_trade_transaction_id", "updated_at"])
    return JsonResponse({"ok": True})


@csrf_exempt
@require_http_methods(["GET"])
def api_merchant_recycle_vehicles_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)
    _cleanup_expired_deleted_vehicles()
    qs = Vehicle.objects.filter(merchant=request.user, deleted_at__isnull=False).order_by("-deleted_at")
    items = []
    for v in qs[:200]:
        d = _vehicle_to_dict(v)
        d["deleted_at"] = v.deleted_at.isoformat() if v.deleted_at else None
        d["delete_after"] = v.delete_after.isoformat() if v.delete_after else None
        items.append(d)
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["POST"])
def api_merchant_recycle_vehicle_restore(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)
    _cleanup_expired_deleted_vehicles()
    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=False)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)
    v.deleted_at = None
    v.delete_after = None
    v.save(update_fields=["deleted_at", "delete_after", "updated_at"])
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["POST"])
def api_merchant_vehicle_update(request, vehicle_id: int):
    """
    Merchant updates vehicle parameters.
    Rule: if the vehicle is in active trade, block editing to keep snapshot consistency.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    body = _json_body(request)
    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    if v.active_trade_transaction_id:
        return JsonResponse({"error": "车辆正在进行交易，暂不能修改信息"}, status=400)

    # Update fields (keep it simple)
    title = (body.get("title") or "").strip()
    if title:
        v.title = title
    if body.get("modelName") is not None:
        v.model_name = (body.get("modelName") or "").strip()
    if body.get("vehicleType") is not None:
        v.vehicle_type = (body.get("vehicleType") or "").strip()
    if body.get("price") is not None:
        v.price = Decimal(str(body.get("price")))
    if body.get("mileageKm") is not None:
        v.mileage_km = int(body.get("mileageKm"))
    if body.get("transferCount") is not None:
        v.transfer_count = int(body.get("transferCount"))
    if body.get("description") is not None:
        v.description = (body.get("description") or "").strip()
    if body.get("vehicleTags") is not None:
        v.vehicle_tags = body.get("vehicleTags") or []
    if body.get("vehicleImages") is not None:
        v.vehicle_images = body.get("vehicleImages") or []

    # trade quota total: only update when not in active trade
    if body.get("tradeQuotaTotal") is not None:
        v.trade_quota_total = int(body.get("tradeQuotaTotal") or 1)
        v.trade_quota_remaining = v.trade_quota_total

    v.save()
    return JsonResponse({"ok": True, "vehicle": _vehicle_to_dict(v)})


@csrf_exempt
@require_http_methods(["POST"])
def api_user_vehicle_consult_create(request, vehicle_id: int):
    """
    User consults a vehicle (no transaction yet).
    Merchant can reply and manage consultation records.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    # any non-admin can consult in MVP
    role = get_role(request.user)
    if role not in ["USER", "MERCHANT"]:
        return JsonResponse({"error": "forbidden"}, status=403)

    body = _json_body(request)
    message = (body.get("message") or "").strip()
    if not message:
        return JsonResponse({"error": "message required"}, status=400)

    try:
        v = Vehicle.objects.get(pk=vehicle_id, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)
    try:
        c = Consultation.objects.create(user=request.user, vehicle=v, message=message)
    except Exception as e:
        return JsonResponse({"error": "consultation module not ready, please run migrate"}, status=500)

    return JsonResponse({"ok": True, "consultation": {"id": c.id, "status": c.status, "created_at": c.created_at.isoformat()}})


@csrf_exempt
@require_http_methods(["GET"])
def api_user_consultations_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) == "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)

    try:
        qs = (
            Consultation.objects.filter(user=request.user)
            .select_related("vehicle")
            .order_by("-created_at")
        )
        items = []
        for c in qs[:200]:
            items.append(
                {
                    "id": c.id,
                    "vehicle_id": c.vehicle_id,
                    "vehicle_title": c.vehicle.title,
                    "vehicle_images": c.vehicle.vehicle_images or [],
                    "message": c.message,
                    "reply_message": c.reply_message,
                    "status": c.status,
                    "created_at": c.created_at.isoformat(),
                    "replied_at": c.replied_at.isoformat() if c.replied_at else None,
                }
            )
    except Exception:
        items = []
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["GET"])
def api_merchant_consultations_list(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    vehicle_id = request.GET.get("vehicleId")
    try:
        qs = Consultation.objects.filter(vehicle__merchant=request.user).select_related("user", "vehicle").order_by("-created_at")
        if vehicle_id:
            qs = qs.filter(vehicle_id=int(vehicle_id))

        items = []
        for c in qs[:200]:
            items.append(
                {
                    "id": c.id,
                    "vehicle_id": c.vehicle_id,
                    "vehicle_title": c.vehicle.title,
                    "vehicle_images": c.vehicle.vehicle_images or [],
                    "user_id": c.user_id,
                    "user_username": c.user.username,
                    "message": c.message,
                    "reply_message": c.reply_message,
                    "status": c.status,
                    "created_at": c.created_at.isoformat(),
                    "replied_at": c.replied_at.isoformat() if c.replied_at else None,
                }
            )
    except Exception:
        items = []
    return JsonResponse({"items": items})


@csrf_exempt
@require_http_methods(["POST"])
def api_merchant_consultation_reply(request, consultation_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    body = _json_body(request)
    reply_message = (body.get("replyMessage") or "").strip()
    if not reply_message:
        return JsonResponse({"error": "replyMessage required"}, status=400)

    try:
        c = Consultation.objects.select_related("vehicle").get(pk=consultation_id)
    except Consultation.DoesNotExist:
        return JsonResponse({"error": "consultation not found"}, status=404)
    except Exception:
        return JsonResponse({"error": "consultation module not ready, please run migrate"}, status=500)

    if c.vehicle.merchant_id != request.user.id:
        return JsonResponse({"error": "forbidden"}, status=403)

    c.reply_message = reply_message
    c.status = "REPLIED"
    c.replied_at = timezone.now()
    c.save(update_fields=["reply_message", "status", "replied_at"])

    return JsonResponse(
        {
            "ok": True,
            "consultation": {
                "id": c.id,
                "status": c.status,
                "replied_at": c.replied_at.isoformat() if c.replied_at else None,
            },
        }
    )


@csrf_exempt
@require_http_methods(["POST"])
def api_merchant_vehicle_verifications_create(request, vehicle_id: int):
    """
    Merchant submits a verification report.
    For MVP: store report_meta and keep status UNDER_REVIEW.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    body = _json_body(request)
    overall_score = body.get("overallScore", None)
    report_meta = body.get("reportMeta", {}) or {}

    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    ver = VehicleVerification.objects.create(
        vehicle=v,
        status=VehicleStatus.UNDER_REVIEW,
        overall_score=(int(overall_score) if overall_score is not None else None),
        report_meta=report_meta if isinstance(report_meta, dict) else {"raw": report_meta},
        submitted_at=timezone.now(),
    )
    return JsonResponse({"ok": True, "verification": {"id": ver.id, "status": ver.status}})


@csrf_exempt
@require_http_methods(["GET"])
def api_merchant_vehicle_verifications_list(request, vehicle_id: int):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    if get_role(request.user) != "MERCHANT":
        return JsonResponse({"error": "forbidden"}, status=403)

    try:
        v = Vehicle.objects.get(pk=vehicle_id, merchant=request.user, deleted_at__isnull=True)
    except Vehicle.DoesNotExist:
        return JsonResponse({"error": "vehicle not found"}, status=404)

    qs = VehicleVerification.objects.filter(vehicle=v).order_by("-submitted_at")[:50]
    items = [
        {
            "id": x.id,
            "status": x.status,
            "overall_score": x.overall_score,
            "report_meta": x.report_meta,
            "submitted_at": x.submitted_at.isoformat(),
            "audited_at": x.audited_at.isoformat() if x.audited_at else None,
        }
        for x in qs
    ]
    return JsonResponse({"items": items})


# Dev-only: a manual trigger for timeout cancellation (avoid Celery complexity).
@csrf_exempt
@require_http_methods(["POST"])
def api_dev_cancel_expired(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "unauthorized"}, status=401)
    role = get_role(request.user)
    if role != "ADMIN":
        return JsonResponse({"error": "forbidden"}, status=403)
    count = auto_cancel_expired_transactions()
    return JsonResponse({"ok": True, "cancelled": count})

