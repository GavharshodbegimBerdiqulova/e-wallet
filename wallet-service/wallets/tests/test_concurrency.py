from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from django.db import connection
from django.test import TransactionTestCase

from wallets.exceptions import InsufficientFunds
from wallets.idempotency import run_once
from wallets.models import Wallet
from wallets.services import open_wallet, topup, transfer


def run_parallel(functions):
    def call(function):
        try:
            return function()
        except InsufficientFunds:
            return "yetarli emas"
        finally:
            connection.close()  # har bir thread o'z ulanishini yopadi

    with ThreadPoolExecutor(max_workers=len(functions)) as pool:
        return list(pool.map(call, functions))


@patch("wallets.services.publish", new=lambda *args: None)
class ConcurrencyTests(TransactionTestCase):
    def setUp(self):
        open_wallet(1, "ali@test.uz")
        open_wallet(2, "vali@test.uz")

    def balances(self):
        return list(Wallet.objects.order_by("user_id").values_list("balance", flat=True))

    def test_50_parallel_transfers(self):
        topup(1, 3000)  # 50 ta so'rovdan faqat 30 tasiga yetadi
        results = run_parallel([lambda: transfer(1, "vali@test.uz", 100)] * 50)
        self.assertEqual(results.count("yetarli emas"), 20)
        self.assertEqual(self.balances(), [0, 3000])

    def test_opposite_transfers_no_deadlock(self):
        topup(1, 1000)
        topup(2, 1000)
        run_parallel(
            [lambda: transfer(1, "vali@test.uz", 10), lambda: transfer(2, "ali@test.uz", 10)] * 25
        )
        self.assertEqual(self.balances(), [1000, 1000])

    def test_parallel_same_key_runs_once(self):
        def request():
            def operation():
                topup(1, 100)
                return 201, {}

            return run_once(1, "bir-xil-kalit", "topup", {"amount": 100}, operation)

        run_parallel([request] * 10)
        self.assertEqual(self.balances(), [100, 0])
