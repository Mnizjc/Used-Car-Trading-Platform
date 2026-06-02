from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("car_trading", "0005_vehicle_images"),
    ]

    operations = [
        migrations.AddField(
            model_name="vehicle",
            name="vehicle_type",
            field=models.CharField(max_length=32, blank=True, default=""),
        ),
    ]

