from __future__ import annotations

from decimal import Decimal

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from datetime import timedelta

from car_trading.models import Contract, Favorite, Promotion, Profile, Transaction as TradeTransaction, Vehicle
from car_trading.state import DiscountType, Role, TransactionStatus, VehicleStatus, pick_best_promotion


class BusinessError(Exception):
    pass


def ensure_profile(user: User) -> Profile:
    prof, _ = Profile.objects.get_or_create(
        user=user,
        defaults={"role": Role.USER, "display_name": ""},
    )
    return prof


def get_role(user: User) -> str:
    return ensure_profile(user).role


def require_role(user: User, *roles: str) -> None:
    role = get_role(user)
    if role not in roles:
        raise BusinessError("无权限访问")


def _vehicle_is_tradeable(v: Vehicle) -> None:
    if v.status != VehicleStatus.APPROVED:
        raise BusinessError("车辆未通过审核或不可交易")
    if v.trade_quota_remaining <= 0:
        raise BusinessError("该商家可交易名额不足")


def _restore_vehicle_to_approved_if_offline(v: Vehicle) -> None:
    """
    If merchant downed a vehicle during an active trade, automatically restore it
    after the trade pointer is cleared (cancel/reject/confirm/auto-cancel).

    For this MVP: restored status becomes UNDER_REVIEW, so admin must approve
    before it becomes tradeable (APPROVED).
    """
    if v.status == VehicleStatus.OFFLINE:
        # After a trade ends, if merchant had set the vehicle to OFFLINE,
        # restore it to UNDER_REVIEW so admin must approve before it becomes tradeable.
        v.status = VehicleStatus.UNDER_REVIEW
        v.save(update_fields=["status"])


def _get_active_transaction_if_any(vehicle: Vehicle):
    tid = vehicle.active_trade_transaction_id
    if not tid:
        return None
    try:
        t = TradeTransaction.objects.get(pk=tid)
    except TradeTransaction.DoesNotExist:
        return None
    return t


def create_transaction(*, user: User, vehicle_id: int) -> TradeTransaction:
    now = timezone.now()
    expires_at = now + timedelta(hours=12)
    with transaction.atomic():
        try:
            v = Vehicle.objects.select_for_update().get(pk=vehicle_id, deleted_at__isnull=True)
        except Vehicle.DoesNotExist:
            raise BusinessError("车辆不存在或已删除")
        _vehicle_is_tradeable(v)

        active = _get_active_transaction_if_any(v)
        if active and active.status in TransactionStatus.IN_PROGRESS:
            raise BusinessError("该车辆已有进行中的交易，请前往交易详情查看")

        t = TradeTransaction.objects.create(
            user=user,
            merchant=v.merchant,
            vehicle=v,
            status=TransactionStatus.REQUESTED,
            requested_at=now,
            expires_at=expires_at,
        )
        # Claim single active trade pointer
        v.active_trade_transaction_id = t.id
        v.save(update_fields=["active_trade_transaction_id"])
        return t


def cancel_transaction(*, user: User, transaction_id: int) -> TradeTransaction:
    now = timezone.now()
    with transaction.atomic():
        t = TradeTransaction.objects.select_for_update().select_related("vehicle").get(pk=transaction_id)
        if t.user_id != user.id:
            raise BusinessError("无权限取消该交易")
        if t.status != TransactionStatus.REQUESTED:
            raise BusinessError("当前状态不可取消")

        t.status = TransactionStatus.CANCELED_BY_USER
        t.responded_at = now
        t.save(update_fields=["status", "responded_at"])

        v = t.vehicle
        if v.active_trade_transaction_id == t.id:
            v.active_trade_transaction_id = None
            v.save(update_fields=["active_trade_transaction_id"])
            _restore_vehicle_to_approved_if_offline(v)

        return t


def reject_transaction(*, merchant_user: User, transaction_id: int, reason: str) -> TradeTransaction:
    now = timezone.now()
    with transaction.atomic():
        t = TradeTransaction.objects.select_for_update().select_related("vehicle").get(pk=transaction_id)
        require_merchant_matches(merchant_user, t)
        if t.status != TransactionStatus.REQUESTED:
            raise BusinessError("当前状态不可拒绝")

        t.status = TransactionStatus.MERCHANT_REJECTED
        t.responded_at = now
        t.reject_reason = (reason or "").strip()
        t.save(update_fields=["status", "responded_at", "reject_reason"])

        v = t.vehicle
        if v.active_trade_transaction_id == t.id:
            v.active_trade_transaction_id = None
            v.save(update_fields=["active_trade_transaction_id"])
            _restore_vehicle_to_approved_if_offline(v)
        return t


def require_merchant_matches(merchant_user: User, t: TradeTransaction) -> None:
    prof_role = get_role(merchant_user)
    if prof_role != Role.MERCHANT:
        # Admin could handle in backend later; for now only MERCHANT
        raise BusinessError("无权限处理订单")
    if t.merchant_id != merchant_user.id:
        raise BusinessError("无权限处理该商家订单")


def _select_promotion_for_vehicle(v: Vehicle):
    promotions = Promotion.objects.filter(status=Promotion.STATUS_ACTIVE)
    best = pick_best_promotion(
        vehicle_price=v.price,
        vehicle_tags=v.vehicle_tags or [],
        promotions=promotions,
    )
    return best


def accept_transaction(*, merchant_user: User, transaction_id: int) -> TradeTransaction:
    now = timezone.now()
    with transaction.atomic():
        t = TradeTransaction.objects.select_for_update().select_related("vehicle").get(pk=transaction_id)
        require_merchant_matches(merchant_user, t)
        if t.status != TransactionStatus.REQUESTED:
            raise BusinessError("当前状态不可接受")

        v = t.vehicle
        # If merchant set OFFLINE during this pending trade, still allow accept
        # for the specific active pointer.
        if v.status != VehicleStatus.APPROVED and v.active_trade_transaction_id != t.id:
            raise BusinessError("车辆未通过审核或不可交易")
        if v.trade_quota_remaining <= 0:
            raise BusinessError("该商家可交易名额不足")

        # (b) Accept-time quota deduction
        v.trade_quota_remaining = max(0, v.trade_quota_remaining - 1)
        v.save(update_fields=["trade_quota_remaining"])

        promo = _select_promotion_for_vehicle(v)
        if promo:
            if promo.discount_type == DiscountType.PERCENT:
                discount_amount = (v.price * promo.discount_value) / Decimal("100")
            else:
                discount_amount = promo.discount_value

            if promo.max_discount is not None:
                discount_amount = min(discount_amount, promo.max_discount)

            discount_amount = max(Decimal("0"), discount_amount)
        else:
            discount_amount = Decimal("0")

        payable_amount = max(Decimal("0"), v.price - discount_amount)

        # Create contract record (simplified)
        Contract.objects.create(
            transaction=t,
            status=Contract.STATUS_GENERATED,
            contract_title=f"二手车交易合同（{v.title}）",
            contract_meta={
                "vehicle_id": v.id,
                "user_id": t.user_id,
                "merchant_id": t.merchant_id,
                "promotion": {"id": promo.id, "name": promo.name} if promo else None,
            },
        )

        t.vehicle_price_snapshot = v.price
        t.discount_amount = discount_amount
        t.payable_amount = payable_amount
        t.promotion_name = promo.name if promo else ""

        t.status = TransactionStatus.PENDING_PAYMENT
        t.responded_at = now
        t.save(
            update_fields=[
                "status",
                "responded_at",
                "vehicle_price_snapshot",
                "discount_amount",
                "payable_amount",
                "promotion_name",
            ]
        )
        return t


def pay_transaction(*, user: User, transaction_id: int, pay_amount=None) -> TradeTransaction:
    now = timezone.now()
    with transaction.atomic():
        t = TradeTransaction.objects.select_for_update().get(pk=transaction_id)
        if t.user_id != user.id:
            raise BusinessError("无权限支付该交易")
        if t.status != TransactionStatus.PENDING_PAYMENT:
            raise BusinessError("当前状态不可支付")

        # (optional) strict amount check
        if pay_amount is not None:
            if Decimal(str(pay_amount)) != t.payable_amount:
                raise BusinessError("应付金额不匹配")

        t.paid_at = now
        t.payment_no = f"SIM-{t.id}-{int(now.timestamp())}"
        t.status = TransactionStatus.PENDING_DELIVERY
        t.save(update_fields=["status", "paid_at", "payment_no"])
        return t


def confirm_delivery(*, merchant_user: User, transaction_id: int, delivery_note: str = "") -> TradeTransaction:
    now = timezone.now()
    with transaction.atomic():
        t = TradeTransaction.objects.select_for_update().select_related("vehicle").get(pk=transaction_id)
        require_merchant_matches(merchant_user, t)
        if t.status != TransactionStatus.PENDING_DELIVERY:
            raise BusinessError("当前状态不可确认交付")

        t.delivered_at = now
        t.status = TransactionStatus.COMPLETED
        t.save(update_fields=["delivered_at", "status"])

        v = t.vehicle
        if v.active_trade_transaction_id == t.id:
            v.active_trade_transaction_id = None
            v.save(update_fields=["active_trade_transaction_id"])
            _restore_vehicle_to_approved_if_offline(v)

        # delivery_note can be stored later in another table; for now only ignore
        return t


def auto_cancel_expired_transactions(*, batch_size: int = 200) -> int:
    """
    For dev: run as a management command or manual endpoint.
    Cancels REQUESTED transactions that exceed expires_at.
    """
    now = timezone.now()
    qs = TradeTransaction.objects.filter(status=TransactionStatus.REQUESTED, expires_at__lte=now).order_by("expires_at")[:batch_size]
    count = 0
    for t in qs:
        try:
            # Use services to keep pointer clearing consistent
            with transaction.atomic():
                t_locked = TradeTransaction.objects.select_for_update().select_related("vehicle").get(pk=t.pk)
                if t_locked.status != TransactionStatus.REQUESTED:
                    continue
                t_locked.status = TransactionStatus.AUTO_CANCELED_TIMEOUT
                t_locked.responded_at = now
                t_locked.reject_reason = "商家未在 12 小时内响应，系统已自动取消"
                t_locked.save(update_fields=["status", "responded_at", "reject_reason"])
                v = t_locked.vehicle
                if v.active_trade_transaction_id == t_locked.id:
                    v.active_trade_transaction_id = None
                    v.save(update_fields=["active_trade_transaction_id"])
                    _restore_vehicle_to_approved_if_offline(v)
                count += 1
        except TradeTransaction.DoesNotExist:
            continue
    return count

