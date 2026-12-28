import json
import logging

import pika
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import DataError, IntegrityError, close_old_connections

from notifications.services import handle_event

logger = logging.getLogger(__name__)

QUEUE = "notification.wallet_events"
DEAD_QUEUE = "notification.wallet_events.dlq"


def on_message(channel, method, properties, body):
    close_old_connections()
    try:
        handle_event(json.loads(body))
    except (ValueError, KeyError, TypeError, OverflowError, RecursionError, DataError, IntegrityError):
        # yaroqsiz xabar DLQ'ga ketadi, consumer ishlashda davom etadi
        logger.exception("Yaroqsiz xabar: %r", body)
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return
    # ack faqat bazaga saqlangandan keyin
    channel.basic_ack(delivery_tag=method.delivery_tag)


class Command(BaseCommand):
    help = "wallet.# eventlaridan bildirishnoma yaratadi"

    def handle(self, *args, **options):
        connection = pika.BlockingConnection(pika.URLParameters(settings.RABBITMQ_URL))
        channel = connection.channel()
        channel.exchange_declare(exchange="ewallet", exchange_type="topic", durable=True)
        channel.queue_declare(queue=DEAD_QUEUE, durable=True)
        channel.queue_declare(
            queue=QUEUE,
            durable=True,
            arguments={"x-dead-letter-exchange": "", "x-dead-letter-routing-key": DEAD_QUEUE},
        )
        channel.queue_bind(queue=QUEUE, exchange="ewallet", routing_key="wallet.#")
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=QUEUE, on_message_callback=on_message)
        logger.info("wallet eventlari kutilmoqda")
        channel.start_consuming()
