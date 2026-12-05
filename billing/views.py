"""
Views for SumUp payment integration.
"""
import logging
from decimal import Decimal
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from sumup import Sumup
from sumup.types import Currency

from billing.models import Order, Tier, Entitlement
from jobs.services import EntitlementService

logger = logging.getLogger(__name__)


def get_sumup_client():
    """Get configured SumUp client."""
    return Sumup(api_key=settings.SUMUP_API_KEY)


def get_prices():
    """Return tier prices in pence."""
    return {
        Tier.SINGLE_SCAN: 999,      # £9.99
        Tier.SCAN_CV_PACK: 1699,    # £16.99
        Tier.ACCESS_90_DAY: 1999,   # £19.99
    }


@login_required
@require_GET
def checkout_start(request, tier: str):
    """Create a SumUp checkout session for the given tier."""
    if tier not in dict(Tier.choices):
        return JsonResponse({"error": "Invalid tier"}, status=400)

    if tier == Tier.FREE:
        return redirect("jobs:dashboard")

    prices = get_prices()
    amount_pence = prices.get(tier, 0)
    if not amount_pence:
        return JsonResponse({"error": "Invalid tier"}, status=400)

    # Create order
    order = Order.objects.create(
        user=request.user,
        tier=tier,
        amount_pence=amount_pence,
        currency="GBP",
        status=Order.Status.PENDING,
    )

    # Create SumUp checkout
    sumup = get_sumup_client()
    checkout_reference = f"uksp-{order.id}-{timezone.now().timestamp()}"

    try:
        checkout = sumup.checkouts.create(
            checkout_reference=checkout_reference,
            amount=amount_pence / 100.0,  # SumUp expects amount in major currency units
            currency=Currency.GBP,
            merchant_code=settings.SUMUP_MERCHANT_CODE,
            description=f"UK Sponsorship Portal - {tier.replace('_', ' ').title()}",
            return_url=request.build_absolute_uri(reverse("billing:checkout_success")),
            redirect_url=request.build_absolute_uri(reverse("billing:checkout_success")),
            hosted_checkout={"enabled": True},
        )
    except Exception as e:
        logger.error(f"SumUp checkout creation failed: {e}")
        order.status = Order.Status.FAILED
        order.save()
        return JsonResponse({"error": "Payment service unavailable"}, status=503)

    # Store checkout ID on order
    order.provider = "sumup"
    order.provider_ref = checkout.id
    order.save(update_fields=["provider", "provider_ref"])

    # Redirect to SumUp hosted checkout
    return redirect(checkout.hosted_checkout_url)


@csrf_exempt
@require_POST
def sumup_webhook(request):
    """Handle SumUp webhook notifications."""
    import json
    from sumup import Sumup

    # Verify webhook signature
    signature = request.headers.get("X-Sumup-Signature", "")
    payload = request.body

    sumup = Sumup(api_key=settings.SUMUP_API_KEY)
    try:
        event = sumup.parse_event_notification(payload, signature)
    except Exception as e:
        logger.warning(f"SumUp webhook verification failed: {e}")
        return HttpResponse(status=400)

    # Process event
    if event.event_type == "checkout.completed":
        checkout = event.data
        handle_checkout_completed(checkout)

    return HttpResponse(status=200)


def handle_checkout_completed(checkout):
    """Process a completed checkout."""
    provider_ref = checkout.id
    try:
        order = Order.objects.get(provider_ref=provider_ref)
    except Order.DoesNotExist:
        logger.warning(f"Order not found for checkout {provider_ref}")
        return

    if order.status == Order.Status.PAID:
        return  # Already processed

    # Update order
    order.status = Order.Status.PAID
    order.updated_at = timezone.now()
    order.save(update_fields=["status", "updated_at"])

    # Create or update entitlement
    tier_map = {
        "single_scan": Tier.SINGLE_SCAN,
        "scan_cv_pack": Tier.SCAN_CV_PACK,
        "access_90_day": Tier.ACCESS_90_DAY,
    }
    tier = tier_map.get(checkout.description.lower().replace(" ", "_"))
    if tier:
        expires_at = None
        if tier == Tier.ACCESS_90_DAY:
            expires_at = timezone.now() + timezone.timedelta(days=90)

        Entitlement.objects.update_or_create(
            user=order.user,
            tier=tier,
            defaults={
                "order": order,
                "expires_at": expires_at,
            }
        )


@login_required
@require_GET
def checkout_success(request):
    """Handle successful checkout redirect."""
    checkout_id = request.GET.get("checkout_id")
    if not checkout_id:
        return render(request, "billing/checkout_error.html", {"error": "Missing checkout ID"})

    # Verify payment status
    sumup = Sumup(api_key=settings.SUMUP_API_KEY)
    try:
        checkout = sumup.checkouts.get(checkout_id)
        if checkout.status == "completed":
            # Process will be handled by webhook, but we can show success immediately
            return render(request, "billing/checkout_success.html", {
                "tier": request.GET.get("tier", "single_scan"),
            })
    except Exception:
        pass

    return render(request, "billing/checkout_success.html", {
        "tier": request.GET.get("tier", "single_scan"),
    })


@login_required
@require_GET
def checkout_cancel(request):
    """Handle cancelled checkout."""
    order_id = request.GET.get("order_id")
    if order_id:
        Order.objects.filter(id=order_id, user=request.user, status=Order.Status.PENDING).update(
            status=Order.Status.FAILED
        )
    return render(request, "billing/checkout_cancel.html")