from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional, Sequence

from django.db.models import QuerySet
from django.utils import timezone


class Role:
    USER = "USER"
    MERCHANT = "MERCHANT"
    ADMIN = "ADMIN"

    CHOICES = (
        (USER, "USER"),
        (MERCHANT, "MERCHANT"),
        (ADMIN, "ADMIN"),
    )


class VehicleStatus:
    DRAFT = "DRAFT"
    UNDER_REVIEW = "UNDER_REVIEW"
    APPROVED = "APPROVED"
    OFFLINE = "OFFLINE"
    SOLD = "SOLD"

    CHOICES = (
        (DRAFT, "DRAFT"),
        (UNDER_REVIEW, "UNDER_REVIEW"),
        (APPROVED, "APPROVED"),
        (OFFLINE, "OFFLINE"),
        (SOLD, "SOLD"),
    )


class TransactionStatus:
    REQUESTED = "REQUESTED"
    MERCHANT_REJECTED = "MERCHANT_REJECTED"
    CANCELED_BY_USER = "CANCELED_BY_USER"
    AUTO_CANCELED_TIMEOUT = "AUTO_CANCELED_TIMEOUT"

    PENDING_PAYMENT = "PENDING_PAYMENT"
    PENDING_DELIVERY = "PENDING_DELIVERY"
    COMPLETED = "COMPLETED"

    CHOICES = (
        (REQUESTED, "REQUESTED"),
        (MERCHANT_REJECTED, "MERCHANT_REJECTED"),
        (CANCELED_BY_USER, "CANCELED_BY_USER"),
        (AUTO_CANCELED_TIMEOUT, "AUTO_CANCELED_TIMEOUT"),
        (PENDING_PAYMENT, "PENDING_PAYMENT"),
        (PENDING_DELIVERY, "PENDING_DELIVERY"),
        (COMPLETED, "COMPLETED"),
    )

    # Only these are considered "进行中有效交易"
    IN_PROGRESS = {REQUESTED, PENDING_PAYMENT, PENDING_DELIVERY}


class DiscountType:
    PERCENT = "PERCENT"
    FIXED = "FIXED"


@dataclass(frozen=True)
class DiscountResult:
    discount_amount: Decimal
    payable_amount: Decimal
    promotion_name: Optional[str]


def pick_best_promotion(
    *,
    vehicle_price: Decimal,
    vehicle_tags: Sequence[str],
    promotions: QuerySet,
):
    """
    Choose one promotion (no stacking):
    - time window
    - min/max price constraint
    - required tag constraint (if configured)
    - highest priority wins
    """
    now = timezone.now()
    candidates = []
    for p in promotions:
        # Time window constraint
        if p.start_at and p.start_at > now:
            continue
        if p.end_at and p.end_at < now:
            continue

        # Price constraint
        if p.min_price is not None and vehicle_price < p.min_price:
            continue
        if p.max_price is not None and vehicle_price > p.max_price:
            continue

        # Tag constraint
        if p.required_vehicle_tag:
            if p.required_vehicle_tag not in vehicle_tags:
                continue

        candidates.append(p)

    if not candidates:
        return None

    candidates.sort(key=lambda x: (x.priority or 0), reverse=True)
    return candidates[0]


def compute_discount(
    *,
    vehicle_price: Decimal,
    discount_type: str,
    discount_value: Decimal,
    max_discount: Optional[Decimal] = None,
) -> DiscountResult:
    if discount_type == DiscountType.PERCENT:
        discount_amount = (vehicle_price * discount_value) / Decimal("100")
    else:
        discount_amount = discount_value

    if max_discount is not None:
        discount_amount = min(discount_amount, max_discount)

    discount_amount = max(Decimal("0"), discount_amount)
    payable_amount = max(Decimal("0"), vehicle_price - discount_amount)
    return DiscountResult(discount_amount=discount_amount, payable_amount=payable_amount, promotion_name=None)

