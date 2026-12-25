import json
import logging
import uuid

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def publish_user_registered(user):
    event = {
        "event_id": str(uuid.uuid4()),
        "event_type": "user.registered",
        "user_id": user.id,
        "email": user.email,
    }
    try:
        params = pika.URLParameters(settings.RABBITMQ_URL)
        params.socket_timeout = 3
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        channel.exchange_declare(exchange="ewallet", exchange_type="topic", durable=True)
        channel.basic_publish(
            exchange="ewallet",
            routing_key="user.registered",
            body=json.dumps(event),
            properties=pika.BasicProperties(delivery_mode=2),  # xabar diskda saqlanadi
        )
        connection.close()
    except Exception:
        # RabbitMQ ishlamasa ham ro'yxatdan o'tish buzilmaydi
        logger.exception("user.registered chiqmadi, user_id=%s", user.id)
