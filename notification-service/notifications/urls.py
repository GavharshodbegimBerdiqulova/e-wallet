from django.urls import path

from . import views

urlpatterns = [
    path("api/v1/notifications/my", views.my_notifications),
    path("api/v1/notifications/<int:notification_id>/read", views.mark_read),
]
