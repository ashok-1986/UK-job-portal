import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase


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
