from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("car_trading", "0004_api_session_token"),
    ]

    operations = [
        migrations.AddField(
            model_name="vehicle",
            name="vehicle_images",
            field=models.JSONField(blank=True, default=list),
        ),
    ]

