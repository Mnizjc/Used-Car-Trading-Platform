from __future__ import annotations

from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone
import secrets

from car_trading.state import DiscountType, Role, TransactionStatus, VehicleStatus


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=16, choices=Role.CHOICES, default=Role.USER)
    display_name = models.CharField(max_length=64, blank=True, default="")
    phone = models.CharField(max_length=32, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Profile<{self.user_id}:{self.role}>"


class Vehicle(models.Model):
    merchant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="vehicles")

    title = models.CharField(max_length=200)
    model_name = models.CharField(max_length=120, blank=True, default="")
    # For UI classification: EV/轿车/SUV/MPV/跑车/皮卡/微面/微卡...
    vehicle_type = models.CharField(max_length=32, blank=True, default="")
    price = models.DecimalField(max_digits=12, decimal_places=2)
    mileage_km = models.PositiveIntegerField(default=0)
    transfer_count = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True, default="")

    # MVP: store vehicle images as base64 data URLs (frontend uploads).
    # In production, should move to object storage and store URL list.
    vehicle_images = models.JSONField(default=list, blank=True)

    # A lightweight tag system for promotion matching.
    vehicle_tags = models.JSONField(default=list, blank=True)

    status = models.CharField(max_length=20, choices=VehicleStatus.CHOICES, default=VehicleStatus.DRAFT)
    trade_quota_total = models.PositiveIntegerField(default=1)
    trade_quota_remaining = models.PositiveIntegerField(default=1)

    # Single "active trade" pointer for concurrency.
    active_trade_transaction_id = models.BigIntegerField(null=True, blank=True, db_index=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)
    delete_after = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"Vehicle<{self.id}:{self.title}>"


class VehicleVerification(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="verifications")
    status = models.CharField(max_length=20, choices=VehicleStatus.CHOICES, default=VehicleStatus.UNDER_REVIEW)
    overall_score = models.PositiveIntegerField(null=True, blank=True)
    report_meta = models.JSONField(default=dict, blank=True)
    submitted_at = models.DateTimeField(default=timezone.now)
    audited_at = models.DateTimeField(null=True, blank=True)
    auditor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="audited_vehicle_verifications")


class Promotion(models.Model):
    """
    Used for transaction accept-time discount calculation (no stacking).
    """

    STATUS_ACTIVE = "ACTIVE"
    STATUS_INACTIVE = "INACTIVE"

    PROMO_STATUS_CHOICES = (
        (STATUS_ACTIVE, "ACTIVE"),
        (STATUS_INACTIVE, "INACTIVE"),
    )

    name = models.CharField(max_length=120)
    status = models.CharField(max_length=12, choices=PROMO_STATUS_CHOICES, default=STATUS_ACTIVE)

    start_at = models.DateTimeField(null=True, blank=True)
    end_at = models.DateTimeField(null=True, blank=True)

    discount_type = models.CharField(max_length=12, choices=((DiscountType.PERCENT, "PERCENT"), (DiscountType.FIXED, "FIXED")))
    discount_value = models.DecimalField(max_digits=12, decimal_places=2)

    min_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    max_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    max_discount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)

    # Simple scope:
    required_vehicle_tag = models.CharField(max_length=64, null=True, blank=True)

    priority = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)


class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favorites")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="favorited_by")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = [("user", "vehicle")]
        indexes = [
            models.Index(fields=["user_id"]),
            models.Index(fields=["vehicle_id"]),
        ]


class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="transactions")
    merchant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="merchant_transactions")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="transactions")

    status = models.CharField(max_length=24, choices=TransactionStatus.CHOICES, default=TransactionStatus.REQUESTED)

    requested_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(default=timezone.now)
    responded_at = models.DateTimeField(null=True, blank=True)

    reject_reason = models.CharField(max_length=512, blank=True, default="")

    # Payment (simulated)
    paid_at = models.DateTimeField(null=True, blank=True)
    payment_no = models.CharField(max_length=64, blank=True, default="")

    # Delivery
    delivered_at = models.DateTimeField(null=True, blank=True)

    # Amount snapshot (固化在 accept 时刻)
    vehicle_price_snapshot = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    promotion_name = models.CharField(max_length=120, blank=True, default="")

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["vehicle_id", "status"]),
            models.Index(fields=["user_id", "status"]),
        ]


class Contract(models.Model):
    STATUS_GENERATED = "GENERATED"
    STATUS_ACTIVE = "ACTIVE"
    STATUS_CLOSED = "CLOSED"

    status = models.CharField(max_length=24, default=STATUS_GENERATED)
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE, related_name="contract")
    created_at = models.DateTimeField(default=timezone.now)

    # Keep it simple: just snapshot key info for UI display.
    contract_title = models.CharField(max_length=200, blank=True, default="")
    contract_meta = models.JSONField(default=dict, blank=True)


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    receiver_name = models.CharField(max_length=64)
    phone = models.CharField(max_length=32)
    province = models.CharField(max_length=64, blank=True, default="")
    city = models.CharField(max_length=64, blank=True, default="")
    detail = models.CharField(max_length=255, blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Address<{self.user_id}:{self.receiver_name}>"


class BrowsingHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="browsing_history")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="browsing_users")
    visited_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = [("user", "vehicle")]
        indexes = [
            models.Index(fields=["user_id", "-visited_at"]),
        ]

    def __str__(self):
        return f"Browse<{self.user_id}:{self.vehicle_id}>"


class ConsultationStatus:
    UNREAD = "UNREAD"
    REPLIED = "REPLIED"

    CHOICES = (
        (UNREAD, "UNREAD"),
        (REPLIED, "REPLIED"),
    )


class Consultation(models.Model):
    """
    User consults a vehicle before/without creating a transaction.
    Merchant can reply and manage consultation records.
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="consultations")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="consultations")

    message = models.TextField()
    reply_message = models.TextField(blank=True, default="")
    status = models.CharField(max_length=12, choices=ConsultationStatus.CHOICES, default=ConsultationStatus.UNREAD)

    created_at = models.DateTimeField(default=timezone.now)
    replied_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Consultation<{self.id}:user={self.user_id},vehicle={self.vehicle_id}>"


class ApiSessionToken(models.Model):
    """
    Tab-scoped API token:
    - frontend stores token in sessionStorage (per-tab)
    - backend validates Authorization: Bearer <token>
    """

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="api_tokens")
    token = models.CharField(max_length=64, unique=True, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["user_id", "-created_at"]),
            models.Index(fields=["token"]),
        ]

    @staticmethod
    def new_token() -> str:
        return secrets.token_hex(24)

