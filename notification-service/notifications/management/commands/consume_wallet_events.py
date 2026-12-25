import time

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "wallet.# eventlari va DLQ"

    def handle(self, *args, **options):
        # TODO: RabbitMQ'ga ulanib, eventlarni o'qish.
        self.stdout.write("consume_wallet_events: hali yozilmagan")
        while True:
            time.sleep(60)
