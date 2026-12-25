from rest_framework import serializers

from .models import Transaction, Wallet

MAX_AMOUNT = 10**12  # bitta operatsiya uchun yuqori chegara (tiyinda)


class TopupSerializer(serializers.Serializer):
    amount = serializers.IntegerField(min_value=1, max_value=MAX_AMOUNT)


class TransferSerializer(TopupSerializer):
    email = serializers.EmailField()


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ["id", "email", "balance", "created_at"]


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ["id", "type", "amount", "balance_after", "reference_id", "created_at"]


class TransactionFilterSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=Transaction.Type.choices, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
