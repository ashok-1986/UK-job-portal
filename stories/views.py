"""Views for stories, notes and editorial content."""
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import render
from django.views.decorators.http import require_GET


# In Phase 4 these will come from a model. For now, hardcoded but realistic
# content that matches the portal's purpose.
STORIES = [
    {
        "url": "/stories/what-the-register-says/",
        "link_label": "Read the note",
        "meta": "2026-12-04",
        "title": "What the register actually says",
        "copy": "A short explanation of the columns and what they do not mean.",
        "thumb": "/static/images/thumb-register.svg",
        "thumb_alt": "Register columns and what they mean",
    },
    {
        "url": "/stories/how-the-names-were-matched/",
        "link_label": "Read the note",
        "meta": "2026-12-05",
        "title": "How the names were matched",
        "copy": "The bands, the thresholds and what a questionable match means.",
        "thumb": "/static/images/thumb-matching.svg",
        "thumb_alt": "Name matching process and thresholds",
    },
    {
        "url": "/stories/why-a-licence-is-not-a-job-offer/",
        "link_label": "Read the note",
        "meta": "2026-12-06",
        "title": "Why a licence is not a job offer",
        "copy": "The legal difference between holding a licence and making an offer of sponsorship.",
        "thumb": "/static/images/thumb-licence.svg",
        "thumb_alt": "Licence vs job offer distinction",
    },
]

INDEX_CARD = {
    "url": "/stories/",
    "eyebrow": "All notes",
    "title": "Every note we have written",
    "action": "Open the collection",
}


@login_not_required
@require_GET
def stories_index(request):
    """The collection index — all notes, with the index card as the final item."""
    context = {"stories": STORIES, "index_card": INDEX_CARD}
    return render(request, "stories/index.html", context)


@login_not_required
@require_GET
def story_detail(request, slug):
    """Individual story page."""
    # In Phase 4 this will be a model lookup. For now, find by slug.
    story_map = {s["url"].split("/")[-2]: s for s in STORIES}
    story = story_map.get(slug)
    if story is None:
        # Will be handled by 404 middleware in production
        story = STORIES[0]
    context = {"story": story}
    return render(request, "stories/detail.html", context)
