from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("car_trading", "0007_profile_display_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="vehicle",
            name="delete_after",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
        migrations.AddField(
            model_name="vehicle",
            name="deleted_at",
            field=models.DateTimeField(blank=True, db_index=True, null=True),
        ),
    ]
