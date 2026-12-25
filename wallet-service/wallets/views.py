from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from . import services
from .exceptions import Unauthorized
from .idempotency import run_once
from .profiles import get_profile
from .serializers import (
    RecipientSerializer,
    TopupSerializer,
    TransactionFilterSerializer,
    TransactionSerializer,
    TransferSerializer,
    WalletSerializer,
)

USER_HEADER = OpenApiParameter("X-User-Id", int, OpenApiParameter.HEADER, required=True)
KEY_HEADER = OpenApiParameter("Idempotency-Key", str, OpenApiParameter.HEADER, required=True)


def get_user_id(request):
    # JWT'ni gateway tekshiradi va foydalanuvchi ID'sini shu header'da yuboradi
    user_id = request.headers.get("X-User-Id", "")
    if not user_id.isdecimal():
        raise Unauthorized()
    return int(user_id)


def money_operation(request, endpoint, serializer_class, service):
    user_id = get_user_id(request)
    key = request.headers.get("Idempotency-Key", "")
    if not key or len(key) > 255:
        raise ValidationError({"Idempotency-Key": ["Header majburiy (255 belgigacha)."]})
    serializer = serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    def operation():
        result = service(user_id, **data)
        return 201, TransactionSerializer(result).data

    status, body = run_once(user_id, key, endpoint, data, operation)
    return Response(body, status=status)


@extend_schema(parameters=[USER_HEADER], responses=WalletSerializer)
@api_view(["GET"])
def my_wallet(request):
    wallet = services.get_wallet(get_user_id(request))
    return Response(WalletSerializer(wallet).data)


@extend_schema(parameters=[USER_HEADER, RecipientSerializer], responses=dict)
@api_view(["GET"])
def lookup(request):
    """Pul o'tkazishdan oldin qabul qiluvchini ko'rsatish."""
    sender = services.get_wallet(get_user_id(request))
    serializer = RecipientSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    receiver = services.find_receiver(sender.id, **serializer.validated_data)
    profile = get_profile(receiver.user_id, request.headers.get("X-Correlation-Id", ""))
    return Response({"number": receiver.number, **profile})


@extend_schema(
    parameters=[USER_HEADER, KEY_HEADER], request=TopupSerializer, responses={201: TransactionSerializer}
)
@api_view(["POST"])
def topup(request):
    return money_operation(request, "topup", TopupSerializer, services.topup)


@extend_schema(
    parameters=[USER_HEADER, KEY_HEADER], request=TransferSerializer, responses={201: TransactionSerializer}
)
@api_view(["POST"])
def transfer(request):
    return money_operation(request, "transfer", TransferSerializer, services.transfer)


@extend_schema(
    parameters=[USER_HEADER, TransactionFilterSerializer, OpenApiParameter("page", int)],
    responses=TransactionSerializer(many=True),
)
@api_view(["GET"])
def my_transactions(request):
    wallet = services.get_wallet(get_user_id(request))
    filters = TransactionFilterSerializer(data=request.query_params)
    filters.is_valid(raise_exception=True)
    params = filters.validated_data

    queryset = wallet.transactions.order_by("-id")
    if "type" in params:
        queryset = queryset.filter(type=params["type"])
    if "date_from" in params:
        queryset = queryset.filter(created_at__date__gte=params["date_from"])
    if "date_to" in params:
        queryset = queryset.filter(created_at__date__lte=params["date_to"])

    paginator = PageNumberPagination()
    paginator.page_size = 10
    page = paginator.paginate_queryset(queryset, request)
    return paginator.get_paginated_response(TransactionSerializer(page, many=True).data)
