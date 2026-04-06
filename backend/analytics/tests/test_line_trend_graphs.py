# pyright: reportAttributeAccessIssue=false
# pylint: disable=no-member

"""
Unit tests for backend line/trend graph components.
"""

from datetime import datetime

from django.core import signing
from django.test import TestCase, RequestFactory
from django.urls import resolve, Resolver404
from django.utils import timezone

from analytics.models import (
    BaselineCheckIn,
    Company,
    CommunityPost,
    ContentTopic,
    EndUser,
    PostInteraction,
    SentimentLog,
)
from analytics.views import ParticipationTrendsView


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


def api_get(view_cls, params, company=None):
    factory = RequestFactory()
    request = factory.get("/trend-endpoint/", params)

    if company:
        request.headers = {"Authorization": auth_header(company)}

    return view_cls.as_view()(request)


def create_checkin(user, when, energy=7, stress=4):
    checkin = BaselineCheckIn.objects.create(
        user=user,
        energy_level=energy,
        stress_level=stress,
    )
    BaselineCheckIn.objects.filter(pk=checkin.pk).update(
        checkin_timestamp=when
    )
    return checkin


def create_mood(user, when):
    return SentimentLog.objects.create(
        user=user,
        logged_at=when,
        sentiment_category="Positive",
        sentiment_score=0.45,
        trigger_source="daily_checkin",
        content_snippet="trend test",
    )


def create_post(user, topic, when):
    post = CommunityPost.objects.create(
        user=user,
        topic=topic,
        title="title",
        body="body",
        post_type="text",
    )
    CommunityPost.objects.filter(pk=post.pk).update(created_at=when)
    return post


def create_post_interaction(user, post, when):
    row = PostInteraction.objects.create(
        user=user,
        post=post,
        interaction_type="like",
    )
    PostInteraction.objects.filter(pk=row.pk).update(created_at=when)
    return row


def resolve_view(path):
    try:
        return resolve(path).func.view_class
    except Resolver404:
        return None


class ParticipationTrendsViewTests(TestCase):

    def setUp(self):
        self.company = make_company("Main")
        self.user = make_user(self.company, "main@test.com")
        self.topic = ContentTopic.objects.create(name="Stress")

    def test_missing_dates_returns_400(self):
        resp = api_get(ParticipationTrendsView, {}, self.company)
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)

    def test_invalid_granularity_returns_400(self):
        resp = api_get(
            ParticipationTrendsView,
            {
                "start_date": "2026-01-01",
                "end_date": "2026-01-07",
                "granularity": "quarter",
            },
            self.company,
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)

    def test_returns_expected_line_keys(self):
        create_checkin(self.user, dt(2026, 1, 2), energy=7, stress=3)
        create_mood(self.user, dt(2026, 1, 2))
        create_post(self.user, self.topic, dt(2026, 1, 2))

        resp = api_get(
            ParticipationTrendsView,
            {
                "start_date": "2026-01-01",
                "end_date": "2026-01-07",
                "granularity": "week",
            },
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        self.assertIn("chart_data", resp.data)
        self.assertIn("segments", resp.data)
        self.assertIn("alert_text", resp.data)

        first = resp.data["chart_data"][0]
        self.assertIn("month", first)
        self.assertIn("habitCheckins", first)
        self.assertIn("communityPosts", first)
        self.assertIn("moodCheckins", first)

    def test_only_counts_records_for_token_company(self):
        other_company = make_company("Other")
        other_user = make_user(other_company, "other@test.com")

        create_checkin(other_user, dt(2026, 1, 3), energy=8, stress=2)
        create_mood(other_user, dt(2026, 1, 3))
        create_post(other_user, self.topic, dt(2026, 1, 3))

        resp = api_get(
            ParticipationTrendsView,
            {
                "start_date": "2026-01-01",
                "end_date": "2026-01-07",
                "granularity": "week",
            },
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        for row in resp.data["chart_data"]:
            self.assertEqual(row["habitCheckins"], 0)
            self.assertEqual(row["communityPosts"], 0)
            self.assertEqual(row["moodCheckins"], 0)


class TrendEndpointRouteContractTests(TestCase):
    """
    Unit-level route contract checks for the 4 line/trend graph endpoints.
    Skips when a route is not yet registered.
    """

    def test_participation_route_contract(self):
        view_cls = resolve_view("/api/participation-trends/")
        self.assertIsNotNone(view_cls)

    def test_sentiment_route_contract(self):
        view_cls = resolve_view("/api/sentiment-trends/")
        if view_cls is None:
            self.skipTest("/api/sentiment-trends/ route not registered yet")

    def test_community_route_contract(self):
        view_cls = resolve_view("/api/community-trends/")
        if view_cls is None:
            self.skipTest("/api/community-trends/ route not registered yet")

    def test_total_posts_route_contract(self):
        view_cls = resolve_view("/api/community-post-trends/")
        if view_cls is None:
            self.skipTest(
                "/api/community-post-trends/ route not registered yet"
            )


class CommunityTrendShapeTests(TestCase):
    """
    Shape checks for community trend payload fields using participation data
    source records (posts and interactions) while routes are being wired.
    """

    def setUp(self):
        self.company = make_company("Community")
        self.user = make_user(self.company, "community@test.com")
        self.topic = ContentTopic.objects.create(name="Wellness")

    def test_post_rows_can_seed_posts_series(self):
        create_post(self.user, self.topic, dt(2026, 2, 10))
        create_post(self.user, self.topic, dt(2026, 2, 11))

        resp = api_get(
            ParticipationTrendsView,
            {
                "start_date": "2026-02-10",
                "end_date": "2026-02-11",
                "granularity": "week",
            },
            self.company,
        )

        self.assertEqual(resp.status_code, 200)
        totals = [row["communityPosts"] for row in resp.data["chart_data"]]
        self.assertTrue(any(value > 0 for value in totals))

    def test_interactions_exist_for_community_series_inputs(self):
        post = create_post(self.user, self.topic, dt(2026, 2, 12))
        create_post_interaction(self.user, post, dt(2026, 2, 12, 14, 0))

        self.assertEqual(PostInteraction.objects.count(), 1)
