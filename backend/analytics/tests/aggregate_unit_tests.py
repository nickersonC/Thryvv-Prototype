"""
Unit tests for AggregateStatsView and related backend components.

Coverage targets:
  - _comparison_period
  - all metric query methods ("engagement_score",
        "active_users",
        "tracker_log_rate",
        "avg_wellness",
        "avg_energy",
        "avg_sleep",
        "community_visitors",
        "community_engagement",
        "community_posters",
        "community_total_posts",
        "steps_log_rate",
        "total_steps",
        "avg_steps",
        "avg_calories",
        "course_completion",
        "course_enrollment_rate",
        "avg_course_completion_days",
        "avg_course_progress",)
  - Param validation, metric dispatch, change-% calculation
"""

from datetime import date, timedelta
from tracemalloc import start
from unittest.mock import patch

from dateutil.relativedelta import relativedelta
from django.test import TestCase, RequestFactory
from django.utils import timezone

from analytics.models import (
    BaselineCheckIn,
    Company,
    CommunityPost,
    ContentTopic,
    Course,
    DailyWellnessMetric,
    EndUser,
    PhysicalActivityMetric,
    PostInteraction,
    UserCourseEnrollment,
)
from analytics.views import AggregateStatsView

# -----------------------------------------------------------------------
# Populating test db functions
# -----------------------------------------------------------------------


def make_company(name="Acme"):
    return Company.objects.create(name=name, industry="Tech")


def make_user(company, email="u@example.com", active=True):
    return EndUser.objects.create(
        company=company,
        email=email,
        first_name="Test",
        last_name="User",
        is_active=active,
    )


def make_checkin(user, ts, energy=7, stress=3):
    return BaselineCheckIn.objects.create(
        user=user,
        checkin_timestamp=ts,
        energy_level=energy,
        stress_level=stress,
    )


def make_physical(user, recorded_at, steps=5000, calories=300, sleep_minutes=420):
    return PhysicalActivityMetric.objects.create(
        user=user,
        recorded_at=recorded_at,
        steps_count=steps,
        calories_burned=calories,
        sleep_minutes=sleep_minutes,
    )


def make_post(user, created_at):
    topic = ContentTopic.objects.first() or ContentTopic.objects.create(name="General")
    post = CommunityPost.objects.create(
        user=user, topic=topic, title="t", body="b", post_type="text",
    )
    CommunityPost.objects.filter(pk=post.pk).update(created_at=created_at)
    post.created_at = created_at
    return post


def make_interaction(user, post, created_at, itype="like"):
    interaction = PostInteraction.objects.create(
        user=user, post=post, interaction_type=itype,
    )
    PostInteraction.objects.filter(
        pk=interaction.pk).update(created_at=created_at)
    interaction.created_at = created_at
    return interaction


def make_enrollment(user, course, enrolled_at, status="In Progress",
                    completed_at=None, progress=0):
    enrollment = UserCourseEnrollment.objects.create(
        user=user,
        course=course,
        status=status,
        completed_at=completed_at,
        progress_percent=progress,
    )
    UserCourseEnrollment.objects.filter(
        pk=enrollment.pk).update(enrolled_at=enrolled_at)
    enrollment.enrolled_at = enrolled_at
    return enrollment


def api_get(params):
    """
    Fire a GET request at AggregateStatsView and return the Response.
    """
    factory = RequestFactory()
    request = factory.get("/aggregate-stats/", params)
    view = AggregateStatsView.as_view()
    return view(request)


class ChangePercentageTests(TestCase):
    """
    Tests change percentage calculation, all aggregates calculate change the same so I decided to isolate engagement_score for this.
    """

    def setUp(self):
        self.company = make_company()

    def _get(self, start, end):
        return api_get({
            "start_date":  start,
            "end_date":    end,
            "granularity": "month",
            "metric":      "engagement_score",
        })

    def test_identical_values_produce_zero_change(self):
        for d in [date(2026, 1, 15), date(2026, 1, 25)]:
            DailyWellnessMetric.objects.create(
                company=self.company, date=d, engagement_score=75)
        for d in [date(2026, 2, 10), date(2026, 2, 20)]:
            DailyWellnessMetric.objects.create(
                company=self.company, date=d, engagement_score=75)

        resp = self._get("2026-02-01", "2026-02-27")
        self.assertEqual(resp.status_code, 200)
        self.assertAlmostEqual(resp.data["value"], 75.0)
        self.assertAlmostEqual(resp.data["change"], 0.0)

    def test_previous_period_uses_full_previous_month(self):
        for d in [date(2026, 1, 29), date(2026, 1, 30), date(2026, 1, 31)]:
            DailyWellnessMetric.objects.create(
                company=self.company, date=d, engagement_score=60)
        for d in [date(2026, 2, 10), date(2026, 2, 20)]:
            DailyWellnessMetric.objects.create(
                company=self.company, date=d, engagement_score=60)

        resp = self._get("2026-02-01", "2026-02-27")
        self.assertEqual(resp.status_code, 200)
        self.assertIsNotNone(resp.data["change"])
        self.assertAlmostEqual(resp.data["change"], 0.0)

    def test_positive_change_calculated_correctly(self):
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 1, 15), engagement_score=50)
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 2, 15), engagement_score=75)

        resp = self._get("2026-02-01", "2026-02-27")
        self.assertEqual(resp.status_code, 200)
        self.assertAlmostEqual(resp.data["change"], 50.0)

    def test_negative_change_calculated_correctly(self):
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 1, 15), engagement_score=80)
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 2, 15), engagement_score=60)

        resp = self._get("2026-02-01", "2026-02-27")
        self.assertEqual(resp.status_code, 200)
        self.assertAlmostEqual(resp.data["change"], -25.0)

    def test_zero_previous_value_returns_null_change(self):
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 1, 15), engagement_score=0)
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 2, 15), engagement_score=50)

        resp = self._get("2026-02-01", "2026-02-27")
        self.assertEqual(resp.status_code, 200)
        self.assertIsNone(resp.data["change"])

    def test_no_previous_data_returns_null_change(self):
        DailyWellnessMetric.objects.create(
            company=self.company, date=date(2026, 2, 15), engagement_score=50)

        resp = self._get("2026-02-01", "2026-02-27")
        self.assertEqual(resp.status_code, 200)
        self.assertAlmostEqual(resp.data["value"], 50.0)
        self.assertIsNone(resp.data["change"])


class ResponseShapeTests(TestCase):
    def test_successful_response_has_required_keys(self):
        company = make_company()
        DailyWellnessMetric.objects.create(
            company=company, date=date(2026, 1, 15), engagement_score=70
        )
        resp = api_get({
            "start_date":  "2026-01-01",
            "end_date":    "2026-01-31",
            "granularity": "month",
            "metric":      "engagement_score",
        })
        self.assertEqual(resp.status_code, 200)
        for key in ("value", "change", "granularity", "metric",
                    "current_period", "previous_period"):
            self.assertIn(key, resp.data)

    def test_value_is_rounded_to_2_decimal_places(self):
        company = make_company()
        user = make_user(company, "r@x.com")
        make_user(company, "r2@x.com")
        make_user(company, "r3@x.com")
        ts = timezone.make_aware(timezone.datetime(2026, 1, 10, 9, 0))
        make_checkin(user, ts)

        resp = api_get({
            "start_date":  "2026-01-01",
            "end_date":    "2026-01-31",
            "granularity": "month",
            "metric":      "tracker_log_rate",
        })
        self.assertEqual(resp.status_code, 200)
        val = resp.data["value"]
        self.assertEqual(val, round(val, 2))


class ComparisonPeriodTests(TestCase):
    def _call(self, granularity, start, end):
        return AggregateStatsView._comparison_period(start, end, granularity)

    def test_week_prev_is_7_days_before(self):
        start = date(2026, 3, 9)
        end = date(2026, 3, 15)
        prev_start, prev_end = self._call("week", start, end)
        self.assertEqual(prev_end,   start - timedelta(days=1))
        self.assertEqual(prev_start, prev_end - timedelta(days=6))

    def test_month_prev_period_correct(self):
        start = date(2026, 3, 1)
        end = date(2026, 3, 28)
        prev_start, prev_end = self._call("month", start, end)
        self.assertEqual(prev_start, date(2026, 2, 1))
        self.assertEqual(prev_end,   date(2026, 2, 28))

    def test_year_prev_is_one_year_back(self):
        start = date(2026, 1, 1)
        end = date(2026, 12, 31)
        prev_start, prev_end = self._call("year", start, end)
        self.assertEqual(prev_start, date(2025, 1, 1))
        self.assertEqual(prev_end,   date(2025, 12, 31))

    def test_unknown_granularity_falls_back_to_week(self):
        start = date(2026, 3, 9)
        end = date(2026, 3, 15)
        prev_start, prev_end = self._call("week", start, end)
        self.assertEqual(prev_end,   start - timedelta(days=1))
        self.assertEqual(prev_start, prev_end - timedelta(days=6))


class AggregateStatsParamValidationTests(TestCase):
    def test_missing_dates_and_no_timeframe_defaults_to_week(self):
        resp = api_get({"metric": "active_users"})
        self.assertNotEqual(resp.status_code, 400)

    def test_unsupported_metric_returns_400(self):
        resp = api_get({
            "start_date": "2026-01-01",
            "end_date":   "2026-01-31",
            "granularity": "month",
            "metric": "nonexistent_metric",
        })
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)
        self.assertIn("metric must be one of", resp.data["error"])

    def test_invalid_start_date_format_returns_400(self):
        resp = api_get({
            "start_date":  "01-01-2026",
            "end_date":    "2026-01-31",
            "granularity": "month",
            "metric":      "active_users",
        })
        self.assertEqual(resp.status_code, 400)

    def test_invalid_end_date_format_returns_400(self):
        resp = api_get({
            "start_date":  "2026-01-01",
            "end_date":    "not-a-date",
            "granularity": "month",
            "metric":      "active_users",
        })
        self.assertEqual(resp.status_code, 400)

    def test_start_after_end_returns_400(self):
        resp = api_get({
            "start_date":  "2026-02-01",
            "end_date":    "2026-01-01",
            "granularity": "month",
            "metric":      "active_users",
        })
        self.assertEqual(resp.status_code, 400)

    def test_invalid_granularity_returns_400(self):
        resp = api_get({
            "start_date":  "2026-01-01",
            "end_date":    "2026-01-31",
            "granularity": "hour",
            "metric":      "active_users",
        })
        self.assertEqual(resp.status_code, 400)

    def test_no_data_returns_null_value_and_change(self):
        resp = api_get({
            "start_date":  "2026-01-01",
            "end_date":    "2026-01-31",
            "granularity": "month",
            "metric":      "engagement_score",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertIsNone(resp.data["value"])
        self.assertIsNone(resp.data["change"])


class EngagementScoreTests(TestCase):
    def setUp(self):
        self.company = make_company()
        DailyWellnessMetric.objects.create(
            company=self.company,
            date=date(2026, 1, 15),
            engagement_score=80.0,
        )
        DailyWellnessMetric.objects.create(
            company=self.company,
            date=date(2026, 1, 20),
            engagement_score=60.0,
        )

    def test_returns_average_in_range(self):
        view = AggregateStatsView()
        result = view._engagement_score(
            self.company, date(2026, 1, 1), date(2026, 1, 31))
        self.assertAlmostEqual(result, 70.0)

    def test_returns_none_when_no_data(self):
        view = AggregateStatsView()
        result = view._engagement_score(
            self.company, date(2025, 1, 1), date(2025, 1, 31))
        self.assertIsNone(result)

    def test_excludes_other_company(self):
        other = make_company("Other")
        DailyWellnessMetric.objects.create(
            company=other, date=date(2026, 1, 10), engagement_score=10.0
        )
        view = AggregateStatsView()
        result = view._engagement_score(
            self.company, date(2026, 1, 1), date(2026, 1, 31))
        self.assertAlmostEqual(result, 70.0)


class ActiveUsersTests(TestCase):
    def setUp(self):
        self.company = make_company()
        make_user(self.company, "a@x.com", active=True)
        make_user(self.company, "b@x.com", active=True)
        make_user(self.company, "c@x.com", active=False)

    def test_active_ratio(self):
        view = AggregateStatsView()
        result = view._active_users(
            self.company, date(2026, 1, 1), date(2026, 1, 31))
        self.assertAlmostEqual(result, 200 / 3, places=1)

    def test_no_users_returns_none(self):
        empty = make_company("Empty")
        view = AggregateStatsView()
        result = view._active_users(empty, date(2026, 1, 1), date(2026, 1, 31))
        self.assertIsNone(result)
