from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import User
from .serializers import RegisterSerializer, UserSerializer
from .services import register_user


@extend_schema(request=RegisterSerializer, responses={201: UserSerializer})
@api_view(["POST"])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = register_user(**serializer.validated_data)
    return Response(UserSerializer(user).data, status=201)


@extend_schema(
    parameters=[OpenApiParameter("X-User-Id", int, OpenApiParameter.HEADER, required=True)],
    responses=UserSerializer,
)
@api_view(["GET"])
def me(request):
    # JWT'ni gateway tekshiradi va foydalanuvchi ID'sini shu header'da yuboradi
    user_id = request.headers.get("X-User-Id", "")
    if not user_id.isdecimal():
        return Response({"detail": "Avtorizatsiya kerak."}, status=401)
    user = User.objects.filter(id=user_id).first()
    if user is None:
        return Response({"detail": "Foydalanuvchi topilmadi."}, status=404)
    return Response(UserSerializer(user).data)
