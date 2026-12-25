import logging

import requests
from django.conf import settings
from django.http import HttpResponse, JsonResponse

logger = logging.getLogger(__name__)

# yo'lning birinchi qismi -> qaysi servis
ROUTES = {
    "auth": "auth",
    "users": "auth",
    "wallets": "wallet",
    "transfers": "wallet",
    "notifications": "notification",
}

# mijozdan faqat shu header'lar o'tadi, shuning uchun soxta X-User-Id servisga yetib bormaydi
FORWARD_HEADERS = ["Content-Type", "Accept", "Idempotency-Key"]


def proxy(request, path):
    service = ROUTES.get(path.split("/")[0])
    if service is None:
        return JsonResponse({"detail": "Topilmadi."}, status=404)

    headers = {name: request.headers[name] for name in FORWARD_HEADERS if name in request.headers}
    headers["Host"] = request.get_host()  # pagination havolalari gateway manzili bilan chiqadi
    headers["X-Correlation-Id"] = request.correlation_id
    if request.user_id:
        headers["X-User-Id"] = request.user_id

    try:
        response = requests.request(
            request.method,
            settings.SERVICES[service] + request.get_full_path(),
            data=request.body,
            headers=headers,
            timeout=10,
            allow_redirects=False,
        )
    except requests.RequestException:
        logger.exception("%s servisi javob bermadi", service)
        return JsonResponse({"detail": "Servis vaqtincha ishlamayapti."}, status=502)

    return HttpResponse(
        response.content,
        status=response.status_code,
        content_type=response.headers.get("Content-Type"),
    )
