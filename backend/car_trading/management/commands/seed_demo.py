from __future__ import annotations

from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from car_trading.models import Consultation, Favorite, Profile, Promotion, Vehicle
from car_trading.state import DiscountType, Role, VehicleStatus
from car_trading.services import accept_transaction, confirm_delivery, create_transaction, pay_transaction


class Command(BaseCommand):
    help = "Seed demo data for used car trading platform (DEV only)."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Recreate demo data even if exists.")

    @transaction.atomic
    def handle(self, *args, **options):
        force = bool(options.get("force"))

        def get_or_create_user(username: str, password: str):
            if User.objects.filter(username=username).exists():
                u = User.objects.get(username=username)
                if force:
                    u.set_password(password)
                    u.save(update_fields=["password"])
                return u
            return User.objects.create_user(username=username, password=password)

        # Accounts
        admin = get_or_create_user("admin", "admin123")
        merchant = get_or_create_user("merchant", "merchant123")
        user = get_or_create_user("buyer", "buyer123")

        # Profiles/roles
        Profile.objects.update_or_create(user=admin, defaults={"role": Role.ADMIN})
        Profile.objects.update_or_create(user=merchant, defaults={"role": Role.MERCHANT})
        Profile.objects.update_or_create(user=user, defaults={"role": Role.USER})

        # Promotion
        Promotion.objects.update_or_create(
            name="新人优惠",
            defaults={
                "status": Promotion.STATUS_ACTIVE,
                "start_at": timezone.now(),
                "end_at": timezone.now() + timezone.timedelta(days=365),
                "discount_type": DiscountType.PERCENT,
                "discount_value": Decimal("10.00"),
                "min_price": None,
                "max_price": None,
                "max_discount": None,
                "required_vehicle_tag": "新能源",
                "priority": 10,
            },
        )

        # Vehicle (Approved, tradeable)
        v_defaults = {
            "merchant": merchant,
            "title": "2019款 本田雅阁 2.0L",
            "model_name": "Accord",
            "price": Decimal("88000.00"),
            "mileage_km": 65000,
            "transfer_count": 2,
            "description": "车况良好，手续齐全。支持平台交易流程。",
            "vehicle_tags": ["新能源", "精品车"],
            "status": VehicleStatus.APPROVED,
            "trade_quota_total": 5,
            "trade_quota_remaining": 5,
            "active_trade_transaction_id": None,
        }

        existing = Vehicle.objects.filter(title=v_defaults["title"], merchant=merchant).first()
        if existing and not force:
            self.stdout.write(self.style.WARNING("Demo vehicle already exists. Use --force to recreate."))
        else:
            if existing:
                for k, v in v_defaults.items():
                    setattr(existing, k, v)
                existing.save()
            else:
                Vehicle.objects.create(**v_defaults)

        # Demo: favorites + consultations + transactions (so merchant UI has real data)
        v = Vehicle.objects.filter(title=v_defaults["title"], merchant=merchant).first()
        if v:
            # Favorite (buyer -> vehicle)
            Favorite.objects.get_or_create(user=user, vehicle=v)

            # Consultation (buyer -> vehicle) - leave it UNREAD so merchant sees it
            Consultation.objects.get_or_create(
                user=user,
                vehicle=v,
                defaults={"message": "请问这台车的保养记录和事故情况如何？"},
            )

            # Completed transaction: buyer -> accept -> pay -> merchant confirm
            # Only seed if there is no existing COMPLETED transaction for this vehicle.
            existing_completed = v.transactions.filter(status="COMPLETED").exists()
            if not existing_completed:
                t1 = create_transaction(user=user, vehicle_id=v.id)
                accept_transaction(merchant_user=merchant, transaction_id=t1.id)
                pay_transaction(user=user, transaction_id=t1.id, pay_amount=None)
                confirm_delivery(merchant_user=merchant, transaction_id=t1.id)

            # Pending delivery transaction: create after pointer is cleared by the completed one
            existing_pending_delivery = v.transactions.filter(status="PENDING_DELIVERY").exists()
            if not existing_pending_delivery:
                t2 = create_transaction(user=user, vehicle_id=v.id)
                accept_transaction(merchant_user=merchant, transaction_id=t2.id)
                pay_transaction(user=user, transaction_id=t2.id, pay_amount=None)

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
        self.stdout.write("Accounts:")
        self.stdout.write(" - admin / admin123 (ADMIN)")
        self.stdout.write(" - merchant / merchant123 (MERCHANT)")
        self.stdout.write(" - buyer / buyer123 (USER)")

