import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def get_profile(user_id, correlation_id=""):
    """Ism va rasmni auth-service'dan ichki HTTP orqali oladi."""
    try:
        response = requests.get(
            f"{settings.AUTH_SERVICE_URL}/internal/users/{user_id}/profile",
            headers={"X-Correlation-Id": correlation_id},
            timeout=3,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        # auth ishlamasa ham pul o'tkazish mumkin, faqat ism va rasm ko'rinmaydi
        logger.exception("Profil olinmadi, user_id=%s", user_id)
        return {"first_name": "", "last_name": "", "avatar": ""}
