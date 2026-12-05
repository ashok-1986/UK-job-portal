"""Views for job search, company profiles, and salary data."""
from django.db.models import Count, Q
from django.shortcuts import render
from django.views.decorators.http import require_GET

from sponsors.models import CHCompany, CompaniesHouseMatch, Sponsor


@require_GET
def job_search(request):
    """Search sponsors with filters: query, route, band, town."""
    query = request.GET.get("q", "").strip()
    route = request.GET.get("route", "").strip()
    band = request.GET.get("band", "").strip()
    town = request.GET.get("town", "").strip()

    # Base queryset: sponsors with their match data
    sponsors = Sponsor.objects.select_related("ch_match").filter(
        ingest__status="active"
    )

    if query:
        sponsors = sponsors.filter(
            Q(organisation_name__icontains=query) |
            Q(normalised_name__icontains=query)
        )
    if route:
        sponsors = sponsors.filter(route__iexact=route)
    if band:
        sponsors = sponsors.filter(ch_match__band=band)
    if town:
        sponsors = sponsors.filter(town__iexact=town)

    # Facets for filter UI
    routes = Sponsor.objects.filter(ingest__status="active").values_list(
        "route", flat=True
    ).distinct().order_by("route")
    bands = CompaniesHouseMatch.Band.choices
    towns = Sponsor.objects.filter(ingest__status="active").exclude(
        town=""
    ).values_list("town", flat=True).distinct().order_by("town")[:100]

    context = {
        "results": sponsors[:50],  # paginate later
        "total": sponsors.count(),
        "query": query,
        "selected_route": route,
        "selected_band": band,
        "selected_town": town,
        "routes": [r for r in routes if r],
        "bands": bands,
        "towns": [t for t in towns if t],
    }
    return render(request, "jobs/search.html", context)


@require_GET
def company_detail(request, company_number):
    """Company profile with all sponsor routes and match details."""
    try:
        company = CHCompany.objects.get(company_number=company_number)
    except CHCompany.DoesNotExist:
        company = None

    # Find all matches to this company
    matches = CompaniesHouseMatch.objects.select_related("sponsor").filter(
        company_number=company_number
    ) if company else CompaniesHouseMatch.objects.none()

    # Distinct routes this company is licensed for
    routes = matches.values_list("sponsor__route", flat=True).distinct()

    context = {
        "company": company,
        "matches": matches,
        "routes": [r for r in routes if r],
        "match_count": matches.count(),
        "clean_count": matches.filter(band="clean").count(),
        "questionable_count": matches.filter(band="questionable").count(),
        "unmatched_count": matches.filter(band="unmatched").count(),
    }
    return render(request, "jobs/company_detail.html", context)


@require_GET
def salary_index(request):
    """Salary bands by occupation (SOC code) - placeholder for now."""
    # In Phase 4 this will come from a Salary model populated from ONS ASHE data
    # For now, show the SOC occupations we have with a note
    from reference.models import SocOccupation

    occupations = SocOccupation.objects.all().order_by("code")

    context = {
        "occupations": occupations,
        "note": "Salary data will be added from ONS Annual Survey of Hours and Earnings (ASHE). Currently showing occupation codes available for sponsorship.",
    }
    return render(request, "jobs/salaries.html", context)


@require_GET
def company_index(request):
    """List of all companies with sponsor matches, paginated."""
    # Aggregate match counts per company_number from CompaniesHouseMatch
    from django.db.models import Count, Q
    match_aggregates = CompaniesHouseMatch.objects.exclude(
        company_number=""
    ).values("company_number").annotate(
        match_count=Count("id"),
        clean_count=Count("id", filter=Q(band="clean")),
    ).filter(match_count__gt=0).order_by("-match_count")

    # Get company details for the aggregated company_numbers
    company_numbers = [m["company_number"] for m in match_aggregates]
    companies = CHCompany.objects.filter(company_number__in=company_numbers)

    # Build a lookup dict for match counts
    match_lookup = {m["company_number"]: m for m in match_aggregates}

    # Filter by query
    query = request.GET.get("q", "").strip()
    if query:
        companies = companies.filter(name__icontains=query)

    # Attach match counts to company objects for template
    for company in companies:
        m = match_lookup.get(company.company_number)
        if m:
            company.match_count = m["match_count"]
            company.clean_count = m["clean_count"]
        else:
            company.match_count = 0
            company.clean_count = 0

    context = {
        "companies": companies[:100],  # paginate later
        "total": companies.count(),
        "query": query,
    }
    return render(request, "jobs/company_index.html", context)
