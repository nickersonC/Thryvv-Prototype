"""
Unit tests for CourseCompletionProportionsView
"""

from datetime import datetime
from django.test import TestCase, RequestFactory
from django.core.signing import Signer
from django.utils import timezone
from django.core import signing
from analytics.views import CourseCompletionProportionsView
from analytics.models import (
    Company,
    EndUser,
    UserCourseEnrollment,
    Course,
)

# Population creation and helper functions

def make_company(name="Test Company"):
    return Company.objects.create(name=name)

def make_user(company, email=None):
    email = email or f"test_{company.id}_{EndUser.objects.count()}@test.com"
    return EndUser.objects.create(company=company, email=email)

def make_course(title="Sample Course"):
    return Course.objects.create(
        title=title,
        instructor="Instructor",
        category="General"
    )

def create_token_for_company(company):
    return signing.dumps(
        {"company_id": company.id},
        salt="thryvv-company-auth"
    )

def create_enrollment(user, progress, dt):
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt)

    e = UserCourseEnrollment.objects.create(
        user=user,
        course=make_course(),
        progress_percent=progress,
    )
    UserCourseEnrollment.objects.filter(id=e.id).update(enrolled_at=dt)
    e.refresh_from_db()
    return e


def get_day(chart, label):
    return next(d for d in chart if d["month"] == label)

# Tests

class CourseCompletionProportionsViewTests(TestCase):

    def setUp(self):
        self.company = make_company()
        self.user = make_user(self.company)

        self.other_company = make_company("Other")
        self.other_user = make_user(self.other_company)

    def api_get(self, params, user=None):
        factory = RequestFactory()
        request = factory.get("/course-completion-proportion-data/", params)

        if user:
            token = "Token " + create_token_for_company(user.company)
            request.headers = {"Authorization": token}
        else:
            request.headers = {}

        return CourseCompletionProportionsView.as_view()(request)

    def test_missing_dates_returns_400(self):
        resp = self.api_get({})
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)

    def test_no_enrollments_returns_empty_chart(self):
        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]

        self.assertTrue(all(
            d["low"] == 0 and d["moderate"] == 0 and d["high"] == 0
            for d in chart
        ))

    def test_single_enrollment_high_segment(self):
        create_enrollment(self.user, 20, datetime(2026, 1, 15))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]
        day = get_day(chart, "15 Jan")

        self.assertEqual(day["high"], 100)
        self.assertEqual(day["moderate"], 0)
        self.assertEqual(day["low"], 0)

    def test_multiple_enrollments_aggregate_percentages(self):
        create_enrollment(self.user, 10, datetime(2026, 1, 5))
        create_enrollment(self.user, 50, datetime(2026, 1, 5))
        create_enrollment(self.user, 80, datetime(2026, 1, 5))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]
        day = get_day(chart, "05 Jan")

        self.assertEqual(day["high"], 33)
        self.assertEqual(day["moderate"], 33)
        self.assertEqual(day["low"], 33)

    def test_multiple_periods(self):
        create_enrollment(self.user, 20, datetime(2026, 1, 5))
        create_enrollment(self.user, 50, datetime(2026, 1, 15))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]

        self.assertEqual(len(chart), 31)

        day_5 = get_day(chart, "05 Jan")
        day_15 = get_day(chart, "15 Jan")

        self.assertEqual(day_5["high"], 100)
        self.assertEqual(day_15["moderate"], 100)

    def test_company_isolation(self):
        create_enrollment(self.other_user, 10, datetime(2026, 1, 10))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        total_counts = sum(
            sum(d[k] for k in ["low", "moderate", "high"])
            for d in resp.data["chart_data"]
        )

        self.assertEqual(total_counts, 0)

    def test_alert_triggers_when_peak_high_over_50(self):
        create_enrollment(self.user, 10, datetime(2026, 1, 10))
        create_enrollment(self.user, 15, datetime(2026, 1, 10))
        create_enrollment(self.user, 50, datetime(2026, 1, 10))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        self.assertIsNotNone(resp.data["alert_text"])

    def test_enrollment_on_start_and_end_dates(self):
        create_enrollment(self.user, 20, datetime(2026, 1, 1))
        create_enrollment(self.user, 50, datetime(2026, 1, 31))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]

        day_start = get_day(chart, "01 Jan")
        day_end = get_day(chart, "31 Jan")

        self.assertEqual(sum(day_start[k] for k in ["low","moderate","high"]), 100)
        self.assertEqual(sum(day_end[k] for k in ["low","moderate","high"]), 100)

    def test_enrollment_on_start_minus_one_and_end_plus_one_dates(self):
        create_enrollment(self.user, 20, datetime(2025, 12, 31))
        create_enrollment(self.user, 50, datetime(2026, 2, 1))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]

        total_counts = sum(sum(d[k] for k in ["low", "moderate", "high"]) for d in chart)
        self.assertEqual(total_counts, 0)

    def test_enrollment_on_start_plus_one_and_end_minus_one_dates(self):
        create_enrollment(self.user, 20, datetime(2026, 1, 2))
        create_enrollment(self.user, 50, datetime(2026, 1, 30))

        resp = self.api_get(
            {"start": "2026-01-01", "end": "2026-01-31"},
            self.user
        )

        chart = resp.data["chart_data"]

        first_day = get_day(chart, "02 Jan")
        second_day = get_day(chart, "30 Jan")

        self.assertEqual(sum(first_day[k] for k in ["low","moderate","high"]), 100)
        self.assertEqual(sum(second_day[k] for k in ["low","moderate","high"]), 100)

    def test_granularity_year(self):
        create_enrollment(self.user, 20, datetime(2026, 1, 10))
        create_enrollment(self.user, 50, datetime(2026, 6, 10))

        resp = self.api_get(
            {
                "start": "2026-01-01",
                "end": "2026-12-31",
                "granularity": "year"
            },
            self.user
        )

        chart = resp.data["chart_data"]

        self.assertEqual(len(chart), 12)

        jan = next(d for d in chart if d["month"] == "Jan 2026")
        jun = next(d for d in chart if d["month"] == "Jun 2026")

        self.assertEqual(sum(jan[k] for k in ["low","moderate","high"]), 100)
        self.assertEqual(sum(jun[k] for k in ["low","moderate","high"]), 100)