import base64
import binascii

from rest_framework import serializers

from .models import User


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,  # parol javobda hech qachon qaytmaydi
        trim_whitespace=False,  # paroldagi bo'shliqlar o'zgartirilmaydi
    )
    first_name = serializers.CharField(max_length=50, required=False)
    last_name = serializers.CharField(max_length=50, required=False)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "avatar", "created_at"]


class PublicProfileSerializer(serializers.ModelSerializer):
    """Boshqa foydalanuvchiga ko'rsatiladigan ma'lumot."""

    class Meta:
        model = User
        fields = ["first_name", "last_name", "avatar"]


class ProfileSerializer(PublicProfileSerializer):
    def validate_avatar(self, value):
        if value == "":
            return value  # rasmni o'chirish
        if len(value) > 150_000:
            raise serializers.ValidationError("Rasm juda katta.")
        header, _, encoded = value.partition(",")
        magic = {"data:image/jpeg;base64": b"\xff\xd8\xff", "data:image/png;base64": b"\x89PNG"}
        try:
            content = base64.b64decode(encoded, validate=True)
        except binascii.Error:
            content = b""
        if header not in magic or not content.startswith(magic[header]):
            raise serializers.ValidationError("Faqat JPEG yoki PNG rasm.")
        return value
