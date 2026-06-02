# Generated manually for demo completeness.

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models
import django.utils.timezone


class Migration(migrations.Migration):
    dependencies = [
        ("car_trading", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Address",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("receiver_name", models.CharField(max_length=64)),
                ("phone", models.CharField(max_length=32)),
                ("province", models.CharField(blank=True, default="", max_length=64)),
                ("city", models.CharField(blank=True, default="", max_length=64)),
                ("detail", models.CharField(blank=True, default="", max_length=255)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="addresses", to=settings.AUTH_USER_MODEL),
                ),
            ],
        ),
        migrations.CreateModel(
            name="BrowsingHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("visited_at", models.DateTimeField(default=django.utils.timezone.now)),
                (
                    "user",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="browsing_history", to=settings.AUTH_USER_MODEL),
                ),
                (
                    "vehicle",
                    models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="browsing_users", to="car_trading.vehicle"),
                ),
            ],
            options={
                "unique_together": {("user", "vehicle")},
                "indexes": [
                    models.Index(fields=["user_id", "-visited_at"], name="car_trading_browse_user_id_visite_1f1e3b_idx"),
                ],
            },
        ),
    ]

