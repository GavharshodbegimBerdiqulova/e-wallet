import logging
import uuid

import jwt
from django.conf import settings
from django.http import JsonResponse

logger = logging.getLogger(__name__)

# tokensiz ochiq yo'llar, qolgan hamma /api/v1/... token talab qiladi
OPEN_PATHS = {"/api/v1/auth/register", "/api/v1/auth/login", "/api/v1/auth/refresh"}


def get_user_id(request):
    """Token to'g'ri bo'lsa foydalanuvchi ID'sini, aks holda None qaytaradi."""
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    try:
        payload = jwt.decode(
            header.removeprefix("Bearer "),
            settings.JWT_SIGNING_KEY,
            algorithms=["HS256"],
            options={"require": ["exp", "user_id", "token_type"]},
        )
    except jwt.InvalidTokenError:
        return None
    # refresh token bilan API'ga kirib bo'lmaydi
    if payload["token_type"] != "access":
        return None
    return str(payload["user_id"])


def gateway_middleware(get_response):
    def middleware(request):
        request.correlation_id = str(uuid.uuid4())
        request.user_id = None

        response = None
        if request.path.startswith("/api/v1/") and request.path not in OPEN_PATHS:
            request.user_id = get_user_id(request)
            if request.user_id is None:
                response = JsonResponse({"detail": "Token yo'q yoki yaroqsiz."}, status=401)
        if response is None:
            response = get_response(request)

        response["X-Correlation-Id"] = request.correlation_id
        logger.info(
            "%s %s %s correlation_id=%s",
            request.method,
            request.path,
            response.status_code,
            request.correlation_id,
        )
        return response

    return middleware
