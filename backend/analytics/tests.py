"""
tests.py — AggregateStatsView tests

Each test covers one metric across a meaningful time interval, simulating
exactly what the frontend sends after a user picks a period in TimeSelectorNav.

Seeded data summary:
    2024 (full year)  : engagement=40, sentiment=0.5          <- prior year baseline
    Jan 2025          : engagement=70, mood=6, 3 active users
    Feb 2025          : engagement=85, mood=8, 3 active users
    Mar Week 1 (1-7)  : engagement=50, mood=4, 3 active users
    Mar Week 2 (8-14) : engagement=90, mood=8 (user1+2 only), 3 active users

    Course completions (forced enrolled_at via update() to bypass auto_now_add):
        Dec 2024 : 3/4 completed -> 75%
        Jan 2025 : 2/3 completed -> 66.67%
        Feb 2025 : 1/2 completed -> 50%
        Mar W1   : 0/2 completed -> 0%

Run with:
    python manage.py test analytics --verbosity=2
"""

from datetime import date, timedelta
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from analytics.models import (
    Company, EndUser,
    DailyWellnessMetric, DailyWellnessLog, PhysicalActivity,
    Course, UserCourseEnrollment,
)


# ---------------------------------------------------------------------------
# Seed helpers
# ---------------------------------------------------------------------------

def fill_metric(company, start, end, engagement, sentiment=0.5):
    d = start
    while d <= end:
        DailyWellnessMetric.objects.get_or_create(
            company=company, date=d,
            defaults={'engagement_score': engagement,
                      'sentiment_score': sentiment, 'response_count': 10}
        )
        d += timedelta(days=1)


def fill_mood(user, start, end, mood_score):
    d = start
    while d <= end:
        DailyWellnessLog.objects.get_or_create(
            user=user, date=d,
            defaults={'mood_score': mood_score, 'wellness_score': 50}
        )
        d += timedelta(days=1)


def fill_activity(user, start, end):
    d = start
    while d <= end:
        PhysicalActivity.objects.get_or_create(
            user=user, date=d,
            defaults={'steps_count': 5000,
                      'calories_burned': 2000, 'active_minutes': 30}
        )
        d += timedelta(days=1)


def make_enrollment(user, course, enrolled_date, completed=False):
    """
    Create an enrollment and force enrolled_at to a specific date.
    enrolled_at is auto_now_add=True, so we bypass it with a post-creation
    queryset update() — passing the date to create() is silently ignored by Django.
    """
    enrollment = UserCourseEnrollment.objects.create(
        user=user, course=course,
        status='Completed' if completed else 'In Progress',
        progress_percent=100 if completed else 50,
    )
    UserCourseEnrollment.objects.filter(pk=enrollment.pk).update(
        enrolled_at=timezone.make_aware(
            timezone.datetime(enrolled_date.year,
                              enrolled_date.month, enrolled_date.day)
        )
    )
    return enrollment


def make_url(start, end, granularity, metric):
    return (
        f"/api/aggregate-stats/"
        f"?start_date={start}&end_date={end}"
        f"&granularity={granularity}&metric={metric}"
    )


def print_result(label, start, end, granularity, metric, status, data):
    print(f"\n{'='*60}")
    print(f"  [INTERVAL]  {label}")
    print(f"              granularity={granularity}  metric={metric}")
    print(f"              selected: {start} to {end}")
    print(f"  [STATUS]    {status}")
    print(f"  [RESPONSE]")
    print(f"    value          : {data.get('value')}")
    print(f"    change         : {data.get('change')}%")
    print(f"    current_period : {data.get('current_period')}")
    print(f"    previous_period: {data.get('previous_period')}")
    if 'message' in data:
        print(f"    message        : {data['message']}")
    print(f"{'='*60}")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class AggregateStatsViewTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.company = Company.objects.create(name="Test Corp", industry="Tech")
        cls.user1 = EndUser.objects.create(
            company=cls.company, email="u1@test.com", first_name="U1", last_name="T")
        cls.user2 = EndUser.objects.create(
            company=cls.company, email="u2@test.com", first_name="U2", last_name="T")
        cls.user3 = EndUser.objects.create(
            company=cls.company, email="u3@test.com", first_name="U3", last_name="T")

        cls.w1 = (date(2025, 3, 1),  date(2025, 3, 7))
        cls.w2 = (date(2025, 3, 8),  date(2025, 3, 14))
        cls.jan = (date(2025, 1, 1),  date(2025, 1, 31))
        cls.feb = (date(2025, 2, 1),  date(2025, 2, 28))
        cls.mar = (date(2025, 3, 1),  date(2025, 3, 31))

        # Engagement (DailyWellnessMetric)
        fill_metric(cls.company, date(2024, 1, 1),
                    date(2024, 12, 31), engagement=40.0)
        fill_metric(cls.company, *cls.jan, engagement=70.0)
        fill_metric(cls.company, *cls.feb, engagement=85.0)
        fill_metric(cls.company, *cls.w1,  engagement=50.0)
        fill_metric(cls.company, *cls.w2,  engagement=90.0)
        fill_metric(cls.company, date(2025, 3, 15),
                    date(2025, 3, 31), engagement=65.0)

        # Mood (DailyWellnessLog) — also counted toward active_users
        for u in [cls.user1, cls.user2, cls.user3]:
            fill_mood(u, *cls.jan, mood_score=6)
            fill_mood(u, *cls.feb, mood_score=8)
            fill_mood(u, *cls.w1,  mood_score=4)
        fill_mood(cls.user1, *cls.w2, mood_score=9)
        fill_mood(cls.user2, *cls.w2, mood_score=7)
        # user3 has no mood log in w2 — tests partial-coverage averaging

        # Physical activity — adds to active_users independently of mood logs
        fill_activity(cls.user2, *cls.w1)  # user2 also has activity in w1
        # user3 active in w2 via activity only
        fill_activity(cls.user3, *cls.w2)

        # Course completions
        cls.course = Course.objects.create(
            title="Wellness 101", instructor="Dr. A",
            category="Mental Health", total_lessons=10, duration_minutes=60
        )
        make_enrollment(cls.user1, cls.course, date(
            2024, 12, 1), completed=True)
        make_enrollment(cls.user2, cls.course, date(
            2024, 12, 1), completed=True)
        make_enrollment(cls.user3, cls.course, date(
            2024, 12, 1), completed=True)
        make_enrollment(cls.user1, cls.course, date(
            2025, 1, 15), completed=True)   # Jan: 2/3
        make_enrollment(cls.user2, cls.course, date(
            2025, 1, 15), completed=True)
        make_enrollment(cls.user3, cls.course, date(
            2025, 1, 15), completed=False)
        make_enrollment(cls.user1, cls.course, date(
            2025, 2, 15), completed=True)   # Feb: 1/2
        make_enrollment(cls.user2, cls.course, date(
            2025, 2, 15), completed=False)
        make_enrollment(cls.user1, cls.course, date(
            2025, 3, 5),  completed=False)  # W1:  0/2
        make_enrollment(cls.user2, cls.course, date(
            2025, 3, 5),  completed=False)

    def setUp(self):
        self.client = APIClient()

    def _call(self, start, end, granularity, metric):
        url = make_url(start, end, granularity, metric)
        r = self.client.get(url)
        return r.status_code, r.json()

    # Engagement score

    def test_engagement_week_positive_change(self):
        """
        Week 2 (90) vs Week 1 (50).
        Confirms a week-granularity interval correctly computes a positive change.
        Expected change: (90-50)/50*100 = +80%
        """
        s, e = self.w2
        sc, data = self._call(s, e, 'week', 'engagement_score')
        print_result("Engagement — week interval", s, e,
                     'week', 'engagement_score', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 90.0, places=1)
        self.assertAlmostEqual(data['change'], 80.0, places=1)

    def test_engagement_month_positive_change(self):
        """
        February (85) vs January (70).
        Confirms a month-granularity interval correctly computes a positive change.
        Expected change: (85-70)/70*100 = +21.43%
        """
        s, e = self.feb
        sc, data = self._call(s, e, 'month', 'engagement_score')
        print_result("Engagement — month interval", s, e,
                     'month', 'engagement_score', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 85.0, places=1)
        self.assertAlmostEqual(data['change'], 21.43, places=1)

    def test_engagement_year_positive_change(self):
        """
        2025 (partial, avg > 40) vs 2024 (40).
        Confirms a year-granularity interval computes a positive year-over-year change.
        """
        s, e = date(2025, 1, 1), date(2025, 12, 31)
        sc, data = self._call(s, e, 'year', 'engagement_score')
        print_result("Engagement — year interval", s, e,
                     'year', 'engagement_score', sc, data)
        self.assertEqual(sc, 200)
        self.assertGreater(data['value'], 40.0)
        self.assertGreater(data['change'], 0)

    # Active users

    def test_active_users_counts_both_wellness_and_activity_logs(self):
        """
        Week 2: user1+user2 have wellness logs, user3 has a physical activity log only.
        Confirms the union logic — a user counts as active if they appear in
        either DailyWellnessLog or PhysicalActivity, not just one table.
        Expected: 3 active users.
        """
        s, e = self.w2
        sc, data = self._call(s, e, 'week', 'active_users')
        print_result("Active Users — union of both tables",
                     s, e, 'week', 'active_users', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 3.0, places=0)

    def test_active_users_month_interval(self):
        """
        January: all 3 users have wellness logs.
        Confirms active_users works correctly over a month-granularity interval.
        Expected: 3 active users.
        """
        s, e = self.jan
        sc, data = self._call(s, e, 'month', 'active_users')
        print_result("Active Users — month interval", s,
                     e, 'month', 'active_users', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 3.0, places=0)

    # Overall mood

    def test_mood_averages_only_users_with_logs(self):
        """
        Week 2: user1=9, user2=7, user3 has no log at all.
        Confirms the average excludes users with no entry rather than treating
        them as zero. Expected avg: (9+7)/2 = 8.0
        Previous week (Week 1) avg = 4.0 -> change = +100%
        """
        s, e = self.w2
        sc, data = self._call(s, e, 'week', 'overall_mood')
        print_result("Overall Mood — partial user coverage",
                     s, e, 'week', 'overall_mood', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 8.0, places=1)
        self.assertAlmostEqual(data['change'], 100.0, places=1)

    def test_mood_month_interval(self):
        """
        February: all 3 users, mood=8. January: all 3 users, mood=6.
        Confirms mood works correctly over a month-granularity interval.
        Expected change: (8-6)/6*100 = +33.33%
        """
        s, e = self.feb
        sc, data = self._call(s, e, 'month', 'overall_mood')
        print_result("Overall Mood — month interval", s,
                     e, 'month', 'overall_mood', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 8.0, places=1)
        self.assertAlmostEqual(data['change'], 33.33, places=1)

    # Course completion

    def test_course_completion_percentage_calculation(self):
        """
        January: 2 out of 3 enrollments completed -> 66.67%.
        Previous month (Dec 2024): 3/3 completed -> 100%.
        Confirms the percentage calculation and cross-month comparison are correct.
        Expected change: (66.67-100)/100*100 = -33.33%
        """
        s, e = self.jan
        sc, data = self._call(s, e, 'month', 'course_completion')
        print_result("Course Completion — percentage calculation",
                     s, e, 'month', 'course_completion', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 66.67, places=1)
        self.assertLess(data['change'], 0)

    def test_course_completion_zero_percent(self):
        """
        Week 1 Mar: 0 out of 2 enrollments completed -> 0%.
        Confirms 0% is returned as a value (not null) when enrollments exist
        but none are completed.
        """
        s, e = self.w1
        sc, data = self._call(s, e, 'week', 'course_completion')
        print_result("Course Completion — zero percent", s,
                     e, 'week', 'course_completion', sc, data)
        self.assertEqual(sc, 200)
        self.assertAlmostEqual(data['value'], 0.0, places=1)

    # No data

    def test_empty_period_returns_null_for_all_metrics(self):
        """
        A date range with no seeded rows should return value: null and change: null
        for every metric — not a crash, not a zero, and not a 500 error.
        """
        s, e = date(2010, 1, 1), date(2010, 1, 31)
        for metric in ('engagement_score', 'active_users', 'overall_mood', 'course_completion'):
            sc, data = self._call(s, e, 'month', metric)
            print_result(f"Empty period — {metric}",
                         s, e, 'month', metric, sc, data)
            self.assertEqual(
                sc, 200, msg=f"{metric} should return 200 for empty period")
            self.assertIsNone(
                data['value'], msg=f"{metric} value should be null for empty period")
            self.assertIsNone(
                data['change'], msg=f"{metric} change should be null for empty period")

    # Comparison window boundaries

    def test_comparison_windows_shift_correctly(self):
        """
        Checks that the previous_period dates in the response are exactly right
        for all three granularities — the shift logic must use calendar boundaries,
        not naive day offsets (e.g. month must give Feb 1-28, not Feb 2-Mar 1).
        """
        cases = [
            (self.w2,                          'week',  '2025-03-01', '2025-03-07'),
            (self.mar,                          'month', '2025-02-01', '2025-02-28'),
            ((date(2025, 1, 1), date(2025, 12, 31)),
             'year',  '2024-01-01', '2024-12-31'),
        ]
        for (s, e), gran, exp_start, exp_end in cases:
            _, data = self._call(s, e, gran, 'engagement_score')
            print_result(f"Boundary — {gran}", s, e,
                         gran, 'engagement_score', 200, data)
            self.assertEqual(data['previous_period']['start'], exp_start,
                             msg=f"{gran} previous start wrong")
            self.assertEqual(data['previous_period']['end'], exp_end,
                             msg=f"{gran} previous end wrong")

    # Validation

    def test_invalid_params_return_400(self):
        """
        Confirms the endpoint rejects clearly bad input before touching the DB.
        Covers: missing required param, unsupported granularity, unsupported metric.
        """
        bad_requests = [
            # Missing start_date
            "/api/aggregate-stats/?end_date=2025-03-15&granularity=week&metric=engagement_score",
            # granularity=day is not supported
            make_url(*self.w1, 'day', 'engagement_score'),
            # mood_score is not a supported metric name
            make_url(*self.w1, 'week', 'mood_score'),
        ]
        for url in bad_requests:
            r = self.client.get(url)
            print_result(f"Validation — {url.split('?')[1][:40]}",
                         None, None, '?', '?', r.status_code, r.json())
            self.assertEqual(r.status_code, 400,
                             msg=f"Expected 400 for: {url}")
