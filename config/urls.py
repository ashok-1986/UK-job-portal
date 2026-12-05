from django.urls import include, path

from config import views

urlpatterns = [
    path("", views.home, name="home"),
    path("api/health/", views.health, name="health"),
    path("jobs/", include("jobs.urls")),
    path("stories/", include("stories.urls")),
    path("", include("accounts.urls")),
]
