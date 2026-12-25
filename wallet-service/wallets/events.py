import json
import logging
import uuid

import pika
from django.conf import settings

logger = logging.getLogger(__name__)


def publish(event_type, data):
    event = {"event_id": str(uuid.uuid4()), "event_type": event_type, **data}
    try:
        params = pika.URLParameters(settings.RABBITMQ_URL)
        params.socket_timeout = 3
        connection = pika.BlockingConnection(params)
        channel = connection.channel()
        channel.exchange_declare(exchange="ewallet", exchange_type="topic", durable=True)
        channel.basic_publish(
            exchange="ewallet",
            routing_key=event_type,
            body=json.dumps(event),
            properties=pika.BasicProperties(delivery_mode=2),  # xabar diskda saqlanadi
        )
        connection.close()
    except Exception:
        # pul operatsiyasi allaqachon saqlangan, event xatosi uni buzmasligi kerak
        logger.exception("Event chiqmadi: %s", event)
