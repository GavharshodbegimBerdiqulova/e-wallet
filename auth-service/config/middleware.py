import logging

logger = logging.getLogger(__name__)


def correlation_id_middleware(get_response):
    def middleware(request):
        response = get_response(request)
        logger.info(
            "%s %s %s correlation_id=%s",
            request.method,
            request.path,
            response.status_code,
            request.headers.get("X-Correlation-Id", "-"),
        )
        return response

    return middleware
