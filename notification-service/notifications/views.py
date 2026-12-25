from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from .models import Notification
from .serializers import NotificationSerializer

USER_HEADER = OpenApiParameter("X-User-Id", int, OpenApiParameter.HEADER, required=True)


@extend_schema(
    parameters=[USER_HEADER, OpenApiParameter("is_read", bool), OpenApiParameter("page", int)],
    responses=NotificationSerializer(many=True),
)
@api_view(["GET"])
def my_notifications(request):
    # JWT'ni gateway tekshiradi va foydalanuvchi ID'sini shu header'da yuboradi
    user_id = request.headers.get("X-User-Id", "")
    if not user_id.isdecimal():
        return Response({"detail": "Avtorizatsiya kerak."}, status=401)

    queryset = Notification.objects.filter(user_id=user_id).order_by("-id")
    is_read = request.query_params.get("is_read")
    if is_read is not None:
        if is_read not in ["true", "false"]:
            raise ValidationError({"is_read": ["true yoki false bo'lishi kerak."]})
        queryset = queryset.filter(is_read=is_read == "true")

    paginator = PageNumberPagination()
    paginator.page_size = 10
    page = paginator.paginate_queryset(queryset, request)
    return paginator.get_paginated_response(NotificationSerializer(page, many=True).data)


@extend_schema(parameters=[USER_HEADER], request=None, responses=NotificationSerializer)
@api_view(["POST"])
def mark_read(request, notification_id):
    user_id = request.headers.get("X-User-Id", "")
    if not user_id.isdecimal():
        return Response({"detail": "Avtorizatsiya kerak."}, status=401)

    # user_id bo'yicha ham filtrlanadi: birovning bildirishnomasini o'zgartirib bo'lmaydi
    notification = Notification.objects.filter(id=notification_id, user_id=user_id).first()
    if notification is None:
        return Response({"detail": "Topilmadi."}, status=404)
    notification.is_read = True
    notification.save()
    return Response(NotificationSerializer(notification).data)
