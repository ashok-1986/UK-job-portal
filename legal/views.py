"""Views for legal pages."""
from django.shortcuts import render
from django.views.decorators.http import require_GET


@require_GET
def privacy(request):
    """Privacy Policy page."""
    return render(request, "legal/privacy.html")


@require_GET
def terms(request):
    """Terms of Service page."""
    return render(request, "legal/terms.html")
