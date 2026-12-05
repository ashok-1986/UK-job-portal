"""URLs for billing and payments."""
from django.urls import path

from billing import views

app_name = "billing"
urlpatterns = [
    path("checkout/<str:tier>/", views.checkout_start, name="checkout_start"),
    path("checkout/success/", views.checkout_success, name="checkout_success"),
    path("checkout/cancel/", views.checkout_cancel, name="checkout_cancel"),
    path("webhook/sumup/", views.sumup_webhook, name="sumup_webhook"),
]