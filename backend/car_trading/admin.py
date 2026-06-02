from django.contrib import admin

from car_trading.models import (
    Address,
    ApiSessionToken,
    BrowsingHistory,
    Consultation,
    Contract,
    Favorite,
    Profile,
    Promotion,
    Transaction,
    Vehicle,
    VehicleVerification,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone")
    list_filter = ("role",)
    search_fields = ("user__username", "phone")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "merchant",
        "status",
        "price",
        "mileage_km",
        "transfer_count",
        "trade_quota_remaining",
        "active_trade_transaction_id",
        "updated_at",
    )
    list_filter = ("status",)
    search_fields = ("title", "model_name", "merchant__username")


@admin.register(VehicleVerification)
class VehicleVerificationAdmin(admin.ModelAdmin):
    list_display = ("id", "vehicle", "status", "overall_score", "submitted_at", "audited_at")
    list_filter = ("status",)
    search_fields = ("vehicle__title", "vehicle__merchant__username")


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "status",
        "vehicle",
        "user",
        "merchant",
        "payable_amount",
        "requested_at",
        "responded_at",
        "paid_at",
        "delivered_at",
        "updated_at",
    )
    list_filter = ("status",)
    search_fields = ("vehicle__title", "user__username", "merchant__username", "payment_no")


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ("id", "vehicle", "user", "status", "created_at", "replied_at")
    list_filter = ("status",)
    search_fields = ("vehicle__title", "user__username", "message", "reply_message")


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "status", "discount_type", "discount_value", "required_vehicle_tag", "priority")
    list_filter = ("status", "discount_type")
    search_fields = ("name", "required_vehicle_tag")


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ("id", "status", "transaction", "created_at", "contract_title")
    list_filter = ("status",)
    search_fields = ("contract_title", "transaction__id")


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "vehicle", "created_at")
    search_fields = ("user__username", "vehicle__title")


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "receiver_name", "phone", "province", "city", "updated_at")
    search_fields = ("user__username", "receiver_name", "phone")


@admin.register(BrowsingHistory)
class BrowsingHistoryAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "vehicle", "visited_at")
    search_fields = ("user__username", "vehicle__title")


@admin.register(ApiSessionToken)
class ApiSessionTokenAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "token", "created_at", "expires_at", "revoked_at")
    search_fields = ("user__username", "token")

