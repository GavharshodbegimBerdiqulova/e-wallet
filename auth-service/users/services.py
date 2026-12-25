from django.db import IntegrityError, transaction
from rest_framework.exceptions import ValidationError

from .events import publish_user_registered
from .models import User


def register_user(email, password, **fields):
    try:
        with transaction.atomic():
            user = User.objects.create_user(email, password, **fields)
            # event faqat foydalanuvchi bazaga saqlangandan keyin chiqadi
            transaction.on_commit(lambda: publish_user_registered(user))
    except IntegrityError:
        # email bazada unique, ikkita parallel so'rovda ham bittasi o'tadi
        raise ValidationError({"email": ["Bu email allaqachon ro'yxatdan o'tgan."]})
    return user
