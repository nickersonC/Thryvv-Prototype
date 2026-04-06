# pyright: reportAttributeAccessIssue=false
# pyright: reportMissingImports=false
# pylint: disable=no-member,import-error

"""
Unit tests for backend distribution graph components.
"""

from datetime import datetime

from django.core import signing
from django.test import RequestFactory, TestCase
from django.utils import timezone

from analytics.models import (
    BaselineCheckIn,
    Company,
    EndUser,
    PhysicalActivityMetric,
    SentimentLog,
)
from analytics.views import PhysicalDistributionView, SentimentDistributionView


def make_company(name="Acme"):
    return Company.objects.create(name=name, industry="Tech")


def make_user(company, email="u@test.com", active=True):
    return EndUser.objects.create(
        company=company,
        email=email,
        first_name="Test",
        last_name="User",
        is_active=active,
    )


def auth_header(company):
    token = signing.dumps(
        {"company_id": company.id},
        salt="thryvv-company-auth",
    )
    return f"Token {token}"


def dt(y, m, d, h=10, mi=0):
    return timezone.make_aware(datetime(y, m, d, h, mi))


def api_get(view_cls, path, params, company=None):
    factory = RequestFactory()
    request = factory.get(path, params)

    if company:
        request.headers = {"Authorization": auth_header(company)}

    return view_cls.as_view()(request)


def create_checkin(user, when, energy=7, stress=4):
    row = BaselineCheckIn.objects.create(
        user=user,
        energy_level=energy,
        stress_level=stress,
    )
    BaselineCheckIn.objects.filter(pk=row.pk).update(checkin_timestamp=when)
    return row


def create_physical(
    user,
    when,
    steps=9000,
    bpm=62,
    calories=520,
    sleep_minutes=430,
):
    row = PhysicalActivityMetric.objects.create(
        user=user,
        recorded_at=when,
        steps_count=steps,
        heart_rate_bpm=bpm,
        calories_burned=calories,
        sleep_minutes=sleep_minutes,
        active_minutes=40,
    )
    PhysicalActivityMetric.objects.filter(pk=row.pk).update(recorded_at=when)
    return row


def create_sentiment(user, when, score=0.3):
    row = SentimentLog.objects.create(
        user=user,
        logged_at=when,
        sentiment_category="Positive",
        sentiment_score=score,
        trigger_source="daily_checkin",
        content_snippet="distribution test",
    )
    SentimentLog.objects.filter(pk=row.pk).update(logged_at=when)
    return row


class SentimentDistributionViewTests(TestCase):

    def setUp(self):
        self.company = make_company("Main")
        self.user = make_user(self.company, "main@test.com")

    def test_missing_dates_returns_400(self):
        resp = api_get(
            SentimentDistributionView,
            "/api/sentiment-distribution/",
            {},
            self.company,
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)

    def test_returns_expected_metric_shapes(self):
        when = dt(2026, 1, 10)
        create_checkin(self.user, when, energy=8, stress=3)
        create_physical(self.user, when, sleep_minutes=450)
        create_sentiment(self.user, when, score=0.6)

        resp = api_get(
            SentimentDistributionView,
            "/api/sentiment-distribution/",
            {"start_date": "2026-01-01", "end_date": "2026-01-31"},
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.data, list)
        self.assertEqual(len(resp.data), 3)

        keys = {item["key"] for item in resp.data}
        self.assertEqual(keys, {"sleepQuality", "mood", "energy"})

        for metric in resp.data:
            self.assertIn("label", metric)
            self.assertIn("unit", metric)
            self.assertIn("mean", metric)
            self.assertIn("median", metric)
            self.assertIn("data", metric)
            self.assertEqual(len(metric["data"]), 5)

    def test_only_counts_records_for_token_company(self):
        other_company = make_company("Other")
        other_user = make_user(other_company, "other@test.com")

        when = dt(2026, 1, 12)
        create_checkin(other_user, when, energy=10, stress=1)
        create_physical(other_user, when, sleep_minutes=480)
        create_sentiment(other_user, when, score=1.0)

        resp = api_get(
            SentimentDistributionView,
            "/api/sentiment-distribution/",
            {"start_date": "2026-01-01", "end_date": "2026-01-31"},
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        for metric in resp.data:
            self.assertEqual(metric["mean"], 0)
            self.assertEqual(metric["median"], 0)
            self.assertTrue(
                all(bucket["count"] == 0 for bucket in metric["data"])
            )


class PhysicalDistributionViewTests(TestCase):

    def setUp(self):
        self.company = make_company("Physical")
        self.user = make_user(self.company, "physical@test.com")

    def test_missing_dates_returns_400(self):
        resp = api_get(
            PhysicalDistributionView,
            "/api/physical-distribution/",
            {},
            self.company,
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)

    def test_returns_expected_metric_shapes(self):
        create_physical(
            self.user,
            dt(2026, 2, 4),
            steps=10500,
            bpm=58,
            calories=760,
            sleep_minutes=420,
        )

        resp = api_get(
            PhysicalDistributionView,
            "/api/physical-distribution/",
            {"start_date": "2026-02-01", "end_date": "2026-02-28"},
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        self.assertIsInstance(resp.data, list)
        self.assertEqual(len(resp.data), 4)

        keys = {item["key"] for item in resp.data}
        self.assertEqual(keys, {"steps", "bpm", "water", "calories"})

        water = next(item for item in resp.data if item["key"] == "water")
        self.assertIn("No water intake", water["alertText"])

        calories = next(
            item for item in resp.data if item["key"] == "calories"
        )
        self.assertTrue(
            any(
                bin_row["bin"].endswith("+")
                for bin_row in calories["data"]
            )
        )

    def test_only_counts_records_for_token_company(self):
        other_company = make_company("Other")
        other_user = make_user(other_company, "other-physical@test.com")
        create_physical(other_user, dt(2026, 2, 10), steps=13000, calories=900)

        resp = api_get(
            PhysicalDistributionView,
            "/api/physical-distribution/",
            {"start_date": "2026-02-01", "end_date": "2026-02-28"},
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        for metric in resp.data:
            if metric["key"] == "water":
                continue
            self.assertEqual(metric["mean"], 0)
            self.assertEqual(metric["median"], 0)
            self.assertTrue(
                all(bucket["count"] == 0 for bucket in metric["data"])
            )
