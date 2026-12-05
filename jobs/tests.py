"""Entitlement lookup, the CV Pack gate, and the vacancy page."""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.tests import make_user
from billing.models import Entitlement, Tier
from jobs.models import Vacancy
from jobs.services import EntitlementService


class TierForTests(TestCase):
    def test_highest_active_tier_wins_and_expired_ones_do_not_count(self):
        user = make_user()
        self.assertEqual(EntitlementService.tier_for(user), Tier.FREE)
        Entitlement.objects.create(user=user, tier=Tier.SINGLE_SCAN)
        Entitlement.objects.create(user=user, tier=Tier.ACCESS_90_DAY, expires_at=timezone.now() - timedelta(days=1))
        self.assertEqual(EntitlementService.tier_for(user), Tier.SINGLE_SCAN)
        Entitlement.objects.create(user=user, tier=Tier.SCAN_CV_PACK)
        self.assertEqual(EntitlementService.tier_for(user), Tier.SCAN_CV_PACK)


class CvPackGateTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.force_login(self.user)

    def test_free_user_is_offered_the_tiers_that_unlock_it(self):
        response = self.client.get(reverse("jobs:cv_pack"))
        self.assertContains(response, reverse("billing:checkout_start", args=[Tier.SCAN_CV_PACK]))
        self.assertContains(response, "£16.99")
        self.assertNotContains(response, 'name="cv_file"')

    def test_paid_user_gets_the_upload_form(self):
        Entitlement.objects.create(user=self.user, tier=Tier.SCAN_CV_PACK)
        self.assertContains(self.client.get(reverse("jobs:cv_pack")), 'name="cv_file"')

    def test_dashboard_sees_the_paid_tier(self):
        Entitlement.objects.create(user=self.user, tier=Tier.ACCESS_90_DAY, expires_at=timezone.now() + timedelta(days=5))
        response = self.client.get(reverse("jobs:dashboard"))
        self.assertEqual(response.context["current_tier"], Tier.ACCESS_90_DAY)
        self.assertTrue(response.context["can_access_cv"])


class VacancyDetailTests(TestCase):
    def test_vacancy_page_is_public_and_renders(self):
        vacancy = Vacancy.objects.create(
            external_id="ex-1", source=Vacancy.Source.MANUAL, title="Graduate Data Analyst",
            company_name="Example Analytics Ltd", description="Fake vacancy for tests.",
        )
        response = self.client.get(reverse("jobs:vacancy_detail", args=[vacancy.pk]))
        self.assertContains(response, "Graduate Data Analyst")

    def test_missing_vacancy_is_404(self):
        self.assertEqual(self.client.get(reverse("jobs:vacancy_detail", args=[999999])).status_code, 404)
