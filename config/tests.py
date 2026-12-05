import re
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.urls import get_resolver, reverse


def routes(patterns, prefix=""):
    for p in patterns:
        if hasattr(p, "url_patterns"):
            yield from routes(p.url_patterns, prefix + (f"{p.namespace}:" if p.namespace else ""))
        else:
            yield prefix + (p.name or str(p.pattern)), p.callback


class DenyByDefaultTests(SimpleTestCase):
    # Every page not listed here must require login. Adding a public page means adding it here, on purpose.
    PUBLIC = {
        "home", "health", "waitlist",
        "register", "login", "check_email", "verify_email",
        "password_reset", "password_reset_done", "password_reset_confirm", "password_reset_complete",
        "jobs:search", "jobs:role_discover", "jobs:shortlist", "jobs:company_index", "jobs:company_detail",
        "jobs:vacancy_detail",
        "disciplines:index", "disciplines:degree_detail", "disciplines:skill_detail", "disciplines:occupation_detail",
        "free_tools:visa_runway", "free_tools:register_plain", "free_tools:occupation_index",
        "free_tools:occupation_detail",
        "stories:index", "stories:detail", "legal:privacy", "legal:terms",
        "billing:sumup_webhook",
    }

    def test_login_is_required_unless_a_view_opts_out(self):
        self.assertIn("django.contrib.auth.middleware.LoginRequiredMiddleware", settings.MIDDLEWARE)
        public = {name for name, view in routes(get_resolver().url_patterns) if getattr(view, "login_required", True) is False}
        self.assertEqual(public, self.PUBLIC)


class PlatformTests(TestCase):
    def test_health_is_public_and_ok(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_security_headers_on_every_response(self):
        for url in ("/", "/api/health/", "/does-not-exist/"):
            with self.subTest(url=url):
                response = self.client.get(url)
                csp = response["Content-Security-Policy"]
                self.assertIn("default-src 'none'", csp)
                self.assertIn("frame-ancestors 'none'", csp)
                self.assertIn("base-uri 'none'", csp)
                self.assertNotIn("unsafe", csp)
                self.assertIn("script-src 'self'", csp)
                self.assertEqual(response["X-Frame-Options"], "DENY")
                self.assertEqual(response["X-Content-Type-Options"], "nosniff")
                self.assertEqual(response["Referrer-Policy"], "same-origin")
                self.assertEqual(response["Cross-Origin-Opener-Policy"], "same-origin")
                self.assertIn("camera=()", response["Permissions-Policy"])

    def test_templates_need_nothing_the_csp_blocks(self):
        for path in Path(settings.BASE_DIR, "templates").rglob("*.html"):
            text = path.read_text(encoding="utf-8")
            with self.subTest(template=path.name):
                for tag in re.findall(r"<script\b[^>]*>", text):
                    self.assertIn("src=", tag)  # external files only
                self.assertNotRegex(text, r"\son[a-z]+=")  # no inline event handlers
                self.assertNotRegex(text, r"\sstyle=")  # no inline styles

    def test_menu_works_without_javascript(self):
        response = self.client.get("/")
        self.assertContains(response, 'popovertarget="account-sheet"')  # native popover opens it
        self.assertContains(response, 'id="account-sheet"')
        self.assertContains(response, 'type="module"')

    def test_nav_labels_say_what_each_page_is(self):
        response = self.client.get("/")
        self.assertContains(response, f'<a class="masthead-link" href="{reverse("jobs:role_discover")}">Your roles</a>')
        self.assertContains(response, f'<a class="masthead-link" href="{reverse("jobs:search")}">Sponsors</a>')
        self.assertContains(response, f'<a class="masthead-link" href="{reverse("stories:index")}">Guides</a>')
        self.assertNotContains(response, ">Jobs</a>")  # the register lists licences, not jobs

    def test_pages_dropped_from_the_nav_are_still_linked(self):
        self.assertContains(self.client.get(reverse("jobs:search")), f'href="{reverse("jobs:company_index")}"')
        self.assertContains(self.client.get(reverse("jobs:role_discover")), f'href="{reverse("disciplines:index")}"')

    def test_current_page_is_marked_on_namespaced_routes(self):
        response = self.client.get(reverse("jobs:search"))
        self.assertContains(response, f'href="{reverse("jobs:search")}" aria-current="page"')

    def test_old_occupation_pages_redirect_to_disciplines(self):
        self.assertRedirects(self.client.get(reverse("free_tools:occupation_index")), reverse("disciplines:index"), status_code=301)
        self.assertRedirects(
            self.client.get(reverse("free_tools:occupation_detail", args=["2134"])),
            reverse("disciplines:occupation_detail", args=["2134"]), status_code=301, fetch_redirect_response=False,
        )

    def test_disciplines_do_not_claim_the_register_lists_occupations(self):
        response = self.client.get(reverse("disciplines:index"))
        self.assertContains(response, "not an official list")
        self.assertNotContains(response, "on the sponsor register")  # the register has no occupation codes

    def test_footer_links_the_free_tools(self):
        footer = self.client.get("/").content.decode().split('class="footer-links"', 1)[1]
        for name in ("free_tools:register_plain", "free_tools:visa_runway"):
            self.assertIn(f'href="{reverse(name)}"', footer, name)

    def test_phone_menu_carries_the_section_links(self):
        sheet = self.client.get("/").content.decode().split('id="account-sheet"', 1)[1].split("</nav>", 1)[0]
        for name in ("jobs:role_discover", "jobs:search", "stories:index"):
            self.assertIn(f'href="{reverse(name)}"', sheet, name)
