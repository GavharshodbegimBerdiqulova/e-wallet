from django.db import migrations, models

import wallets.models


def fill_numbers(apps, schema_editor):
    for wallet in apps.get_model("wallets", "Wallet").objects.all():
        wallet.number = wallets.models.new_wallet_number()
        wallet.save(update_fields=["number"])


class Migration(migrations.Migration):
    dependencies = [("wallets", "0001_initial")]

    # eski hamyonlarga ham alohida raqam berish uchun uch qadam
    operations = [
        migrations.AddField("wallet", "number", models.CharField(max_length=16, null=True)),
        migrations.RunPython(fill_numbers, migrations.RunPython.noop),
        migrations.AlterField(
            "wallet", "number",
            models.CharField(default=wallets.models.new_wallet_number, max_length=16, unique=True),
        ),
    ]
