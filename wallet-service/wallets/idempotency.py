import hashlib
import json

from django.db import IntegrityError, transaction

from .exceptions import IdempotencyConflict
from .models import IdempotencyRecord


def run_once(user_id, key, endpoint, data, operation):
    """operation() faqat bir marta bajariladi. Qaytaradi: (status, body)."""
    request_hash = hashlib.sha256(json.dumps([endpoint, data], sort_keys=True).encode()).hexdigest()
    try:
        # kalit va pul operatsiyasi bitta tranzaksiyada: biri bekor bo'lsa, ikkalasi ham bekor
        with transaction.atomic():
            # parallel takroriy so'rov shu qatorda birinchisi tugashini kutadi
            record = IdempotencyRecord.objects.create(
                user_id=user_id,
                key=key,
                endpoint=endpoint,
                request_hash=request_hash,
                response_status=0,
                response_body={},
            )
            record.response_status, record.response_body = operation()
            record.save()
    except IntegrityError:
        record = IdempotencyRecord.objects.filter(user_id=user_id, key=key).first()
        if record is None:
            raise
        if record.request_hash != request_hash:
            raise IdempotencyConflict()
    return record.response_status, record.response_body
