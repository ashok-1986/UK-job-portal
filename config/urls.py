from django.urls import include, path

from config import views

urlpatterns = [
    path("", views.home, name="home"),
    path("api/health/", views.health, name="health"),
    path("", include("accounts.urls")),
]
