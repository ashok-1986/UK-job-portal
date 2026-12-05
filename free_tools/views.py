"""
Free tools for traffic and lead generation:
- Visa Runway Planner
- Plain-word Register Pages (SEO)
"""
import json
from datetime import date, timedelta
from django.contrib.auth.decorators import login_not_required, login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from django.urls import reverse

from sponsors.models import Sponsor
from sponsors.stats import index_facts


@login_not_required
@require_GET
def visa_runway_planner(request):
    """Visa Runway Planner: calculate how long a visa holder can stay/work."""
    # Get query params
    visa_type = request.GET.get("visa_type", "graduate")  # graduate, skilled_worker, student
    visa_expiry = request.GET.get("visa_expiry")  # YYYY-MM-DD
    graduation_date = request.GET.get("graduation_date")  # YYYY-MM-DD

    today = date.today()
    result = {"visa_type": visa_type, "today": today.isoformat()}

    if visa_expiry:
        try:
            expiry = date.fromisoformat(visa_expiry)
            days_left = (expiry - today).days
            months_left = days_left / 30.44
            result["days_left"] = max(0, days_left)
            result["months_left"] = round(max(0, months_left), 1)
            result["expired"] = days_left < 0
            result["expiry_date"] = visa_expiry

            # Calculate key milestones
            if not result["expired"]:
                # 3 months warning
                warning_date = expiry - timedelta(days=90)
                if warning_date > today:
                    result["warning_in_days"] = (warning_date - today).days
                else:
                    result["warning_passed"] = True

                # 1 month warning
                warning_date_30 = expiry - timedelta(days=30)
                if warning_date_30 > today:
                    result["warning_30_in_days"] = (warning_date_30 - today).days

        except ValueError:
            result["error"] = "Invalid visa_expiry format. Use YYYY-MM-DD."

    if visa_type == "graduate" and graduation_date:
        try:
            grad = date.fromisoformat(graduation_date)
            # Graduate visa: 2 years (3 years for PhD)
            # Assume 2 years unless PhD
            visa_end = grad + timedelta(days=730)  # 2 years
            result["visa_end_date"] = visa_end.isoformat()
            result["visa_duration_years"] = 2

            if "days_left" not in result:
                days_left = (visa_end - date.today()).days
                result["days_left"] = max(0, days_left)
                result["months_left"] = round(max(0, days_left / 30.44), 1)

        except ValueError:
            result["error"] = "Invalid graduation_date format. Use YYYY-MM-DD."

    # Add contextual advice
    if result.get("days_left", 0) < 180 and not result.get("expired", False):
        result["advice"] = "Your visa expires in less than 6 months. Start job hunting now or prepare visa extension."
    elif result.get("expired"):
        result["advice"] = "Your visa has expired. You must leave the UK or have a valid application pending."

    # Add sponsor search link
    result["sponsor_search_url"] = reverse("jobs:search")

    return render(request, "free_tools/visa_runway.html", {
        "result": result,
        "visa_types": ["graduate", "skilled_worker", "student"],
    })


@login_not_required
@require_GET
def plain_register_page(request, soc_code=None):
    """Plain-word register pages for SEO - one page per SOC occupation."""
    from reference.models import SocOccupation, SocDegreeMap, SocSkillMap

    if soc_code:
        try:
            occupation = SocOccupation.objects.get(code=soc_code)
        except SocOccupation.DoesNotExist:
            return render(request, "free_tools/404.html", status=404)

        # Get degree maps
        degree_maps = SocDegreeMap.objects.filter(soc=occupation).select_related("soc")
        skill_maps = SocSkillMap.objects.filter(soc=occupation).select_related("soc")

        # Get live sponsor count for this occupation
        # This would need a mapping from SOC code to route - simplified for now
        sponsor_count = 0  # Would need route->SOC mapping

        context = {
            "occupation": occupation,
            "degree_maps": degree_maps,
            "skill_maps": skill_maps,
            "sponsor_count": sponsor_count,
            "page_title": f"{occupation.title} (SOC {occupation.code}) - UK Sponsorship Portal",
            "meta_description": f"Find UK employers licensed to sponsor {occupation.title} roles. See which companies hire for SOC {occupation.code}.",
        }
        return render(request, "free_tools/occupation_page.html", context)

    # List all occupations
    occupations = SocOccupation.objects.all().order_by("title")

    # Group by first letter for navigation
    from collections import defaultdict
    grouped = defaultdict(list)
    for occ in occupations:
        first = occ.title[0].upper()
        grouped[first].append(occ)

    return render(request, "free_tools/occupation_index.html", {
        "grouped": dict(sorted(grouped.items())),
        "page_title": "Browse Occupations - UK Sponsorship Portal",
        "meta_description": "Browse all UK Standard Occupational Classification (SOC 2020) codes. Find which employers sponsor each occupation.",
    })


@login_not_required
@require_GET
def sponsor_register_plain(request):
    """Plain-word register page for SEO - explains the register in plain English."""
    facts = index_facts()

    context = {
        "facts": facts,
        "page_title": "UK Register of Licensed Sponsors - Plain English Guide",
        "meta_description": "Understand the UK Register of Licensed Sponsors in plain English. What it is, what it tells you, and how to use it for job hunting.",
    }
    return render(request, "free_tools/register_plain.html", context)