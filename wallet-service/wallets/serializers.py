from rest_framework import serializers

from .models import Transaction, Wallet

MAX_AMOUNT = 10**12  # bitta operatsiya uchun yuqori chegara (tiyinda)


class TopupSerializer(serializers.Serializer):
    amount = serializers.IntegerField(min_value=1, max_value=MAX_AMOUNT)


class RecipientSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    number = serializers.RegexField(r"^[0-9]{16}$", required=False)

    def validate(self, data):
        if ("email" in data) == ("number" in data):
            raise serializers.ValidationError("Email yoki hamyon raqamidan bittasini yuboring.")
        return data


class TransferSerializer(RecipientSerializer, TopupSerializer):
    pass


class WalletSerializer(serializers.ModelSerializer):
    class Meta:
        model = Wallet
        fields = ["id", "number", "email", "balance", "created_at"]


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ["id", "type", "amount", "balance_after", "reference_id", "created_at"]


class TransactionFilterSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=Transaction.Type.choices, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
