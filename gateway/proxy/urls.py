from django.urls import re_path

from . import views

urlpatterns = [
    re_path(r"^api/v1/(?P<path>.*)$", views.proxy),
]
