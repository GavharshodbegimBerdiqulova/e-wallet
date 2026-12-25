from django.urls import path

from . import views

urlpatterns = [
    path("api/v1/wallets/my", views.my_wallet),
    path("api/v1/wallets/lookup", views.lookup),
    path("api/v1/wallets/my/topup", views.topup),
    path("api/v1/wallets/my/transactions", views.my_transactions),
    path("api/v1/transfers", views.transfer),
]
