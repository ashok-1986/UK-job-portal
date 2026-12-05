"""Views for job search, company profiles, role discovery, and candidate dashboard."""
from collections import Counter
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_GET, require_http_methods

from reference.models import SocDegreeMap, SocOccupation, SocSkillMap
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
        "results": sponsors[:50],
        "total": sponsors.count(),
        "query": query,
        "selected_route": route,
        "selected_band": band,
        "selected_town": town,
        "routes": [r for r in routes if r],
        "bands": CompaniesHouseMatch.Band.choices,
        "towns": [t for t in towns if t],
    }
    return render(request, "jobs/search.html", context)


@require_GET
def role_discover(request):
    """Role discovery: degree + skills → 3–5 role families with SOC codes + reasoning."""
    degree = request.GET.get("degree", "").strip()
    skills = request.GET.get("skills", "").strip()

    role_families = []
    if degree or skills:
        soc_candidates = Counter()

        if degree:
            degree_maps = SocDegreeMap.objects.filter(
                degree_subject__icontains=degree
            ).select_related("soc")
            for dm in degree_maps:
                soc_candidates[dm.soc_id] += 2

        if skills:
            skill_list = [s.strip() for s in skills.split(",") if s.strip()]
            skill_maps = SocSkillMap.objects.filter(
                skill__icontains=skills
            ).select_related("soc")
            for sm in skill_maps:
                soc_candidates[sm.soc_id] += 1

        # Get top 5 SOC codes by score
        top_soc_ids = [soc_id for soc_id, _ in soc_candidates.most_common(5)]

        role_families = []
        for soc_id in top_soc_ids:
            try:
                occ = SocOccupation.objects.get(code=soc_id)
                # Get degree reasons
                degree_reasons = list(SocDegreeMap.objects.filter(
                    soc_id=soc_id
                ).values_list("degree_subject", "reason")[:3])
                # Get skill reasons
                skill_reasons = list(SocSkillMap.objects.filter(
                    soc_id=soc_id
                ).values_list("skill", "reason")[:3])

                role_families.append({
                    "code": occ.code,
                    "title": occ.title,
                    "degree_reasons": degree_reasons,
                    "skill_reasons": skill_reasons,
                })
            except SocOccupation.DoesNotExist:
                pass

    context = {
        "degree": degree,
        "skills": skills,
        "role_families": role_families,
    }
    return render(request, "jobs/role_discover.html", context)


@require_GET
def shortlist(request):
    """Shortlist: ranked sponsors filtered by selected role families + location + band."""
    # Get selected role families from session or GET
    role_codes = request.GET.getlist("role_code")
    if not role_codes and request.session.get("selected_roles"):
        role_codes = request.session.get("selected_roles", [])

    # Store in session for persistence
    if role_codes:
        request.session["selected_roles"] = role_codes

    location = request.GET.get("location", "").strip()
    band = request.GET.get("band", "").strip()

    # Get SOC codes for selected roles
    soc_codes = []
    if role_codes:
        occupations = SocOccupation.objects.filter(code__in=role_codes).values_list("code", flat=True)
        soc_codes = list(occupations)

    # Base queryset: sponsors with match data, active version
    sponsors = Sponsor.objects.select_related("ch_match").filter(
        ingest__status="active"
    )

    # Filter by role: sponsors whose route matches selected SOC codes
    if soc_codes:
        # This is a simplified approach - in production you'd map routes to SOC codes
        # For now, we'll filter by route containing keywords from role titles
        from django.db.models import Q
        role_titles = SocOccupation.objects.filter(code__in=soc_codes).values_list("title", flat=True)
        q_objects = Q()
        for title in role_titles:
            keywords = title.lower().split()
            for kw in keywords:
                if len(kw) > 2:
                    q_objects |= Q(route__icontains=kw)
        sponsors = sponsors.filter(q_objects)

    # Location filter
    location = request.GET.get("location", "").strip()
    if location:
        sponsors = sponsors.filter(
            Q(town__icontains=location) | Q(county__icontains=location)
        )

    # Band filter
    band = request.GET.get("band", "").strip()
    if band:
        sponsors = sponsors.filter(ch_match__band=band)

    # Facets for filter UI
    routes = Sponsor.objects.filter(ingest__status="active").values_list(
        "route", flat=True
    ).distinct().order_by("route")
    bands = CompaniesHouseMatch.Band.choices
    towns = Sponsor.objects.filter(ingest__status="active").exclude(
        town=""
    ).values_list("town", flat=True).distinct().order_by("town")[:100]

    # Get role families for display
    selected_roles = SocOccupation.objects.filter(code__in=role_codes) if role_codes else []

    context = {
        "results": sponsors[:50],
        "total": sponsors.count(),
        "selected_roles": list(SocOccupation.objects.filter(code__in=role_codes)),
        "selected_location": location,
        "selected_band": band,
        "routes": [r for r in Sponsor.objects.filter(ingest__status="active").values_list("route", flat=True).distinct() if r],
        "bands": CompaniesHouseMatch.Band.choices,
        "towns": [t for t in Sponsor.objects.filter(ingest__status="active").exclude(town="").values_list("town", flat=True).distinct().order_by("town")[:100] if t],
        "all_role_families": SocOccupation.objects.all().order_by("title"),
    }
    return render(request, "jobs/shortlist.html", context)


@login_required
def dashboard(request):
    """Candidate dashboard: applications pipeline, saved roles, profile completion."""
    from accounts.models import Profile
    from django.db.models import Count

    profile = request.user.profile
    is_full_time = profile.mode == Profile.Mode.FULL_TIME

    # Get user's applications (would need an Application model in production)
    # For now, show placeholder data
    applications = {
        "applied": [],
        "in_review": [],
        "decision": [],
    }

    # Saved roles (would need a SavedRole model)
    saved_roles = []

    # Profile completion %
    profile_completion = 82  # placeholder

    context = {
        "is_full_time": is_full_time,
        "applications": applications,
        "saved_roles": saved_roles,
        "profile_completion": profile_completion,
        "user": request.user,
    }
    return render(request, "jobs/dashboard.html", context)


@login_required
@require_http_methods(["GET", "POST"])
def cv_pack(request):
    """CV Pack: upload CV + JD → match score, missing skills, tailored draft."""
    if request.method == "POST":
        cv_file = request.FILES.get("cv_file")
        job_description = request.POST.get("job_description", "").strip()

        if cv_file and job_description:
            # In production: parse CV, extract skills, match against JD
            # For now, return placeholder results
            context = {
                "match_score": 78,
                "missing_skills": ["AWS", "Kubernetes", "CI/CD"],
                "matched_skills": ["Python", "Django", "PostgreSQL", "REST APIs"],
                "tailored_cv_draft": "Tailored CV draft would appear here...",
                "job_description": job_description,
            }
            return render(request, "jobs/cv_pack_result.html", context)

    return render(request, "jobs/cv_pack.html")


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
        "companies": companies[:100],
        "total": companies.count(),
        "query": query,
    }
    return render(request, "jobs/company_index.html", context)