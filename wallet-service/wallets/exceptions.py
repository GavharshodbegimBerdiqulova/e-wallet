from rest_framework.exceptions import APIException


class Unauthorized(APIException):
    status_code = 401
    default_detail = "Avtorizatsiya kerak."


class WalletNotFound(APIException):
    status_code = 404
    default_detail = "Hamyon topilmadi."


class InsufficientFunds(APIException):
    status_code = 422
    default_detail = "Mablag' yetarli emas."


class IdempotencyConflict(APIException):
    status_code = 409
    default_detail = "Bu Idempotency-Key boshqa so'rov uchun ishlatilgan."
