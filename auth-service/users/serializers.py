from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,  # parol javobda hech qachon qaytmaydi
        trim_whitespace=False,  # paroldagi bo'shliqlar o'zgartirilmaydi
    )
