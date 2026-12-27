from django.urls import path
from . import views
urlpatterns = [
    path("", views.index, name="index"),
    path("api/rates/", views.api_rates, name="api-rates"),
    path("api/convert/", views.api_convert, name="api-convert"),
]
