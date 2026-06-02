from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("car_trading", "0006_vehicle_type"),
    ]

    operations = [
        migrations.AddField(
            model_name="profile",
            name="display_name",
            field=models.CharField(max_length=64, blank=True, default=""),
        ),
    ]

