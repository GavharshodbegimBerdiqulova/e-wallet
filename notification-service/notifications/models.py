from django.db import models


class Notification(models.Model):
    user_id = models.BigIntegerField(db_index=True)
    title = models.CharField(max_length=100)
    message = models.CharField(max_length=500)
    payload = models.JSONField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class ProcessedEvent(models.Model):
    event_id = models.CharField(max_length=64, unique=True)  # takroriy eventni aniqlash uchun
    processed_at = models.DateTimeField(auto_now_add=True)
