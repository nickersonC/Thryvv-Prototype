"""
Unit tests for TopicInterestView and related backend components
"""
from tracemalloc import start
from unittest.mock import patch
from analytics.views import TopicInterestView
from datetime import datetime, timedelta, date
from django.test import TestCase, RequestFactory
from django.utils import timezone
from django.core import signing
from analytics.views import TopicInterestView
from analytics.models import (
    Company,
    EndUser,
    CommunityPost,
    ContentTopic,
    Appointment,
    UserCourseEnrollment,
    Course,
    AIChatSession,
)

# Population creation and helper functions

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
        salt="thryvv-company-auth"
    )
    return f"Token {token}"

def dt(y, m, d):
    return timezone.make_aware(datetime(y, m, d, 10, 0))

def api_get(params, company=None):
    factory = RequestFactory()
    request = factory.get("/topic-interest/", params)

    if company:
        request.headers = {"Authorization": auth_header(company)}

    return TopicInterestView.as_view()(request)

# Tests

class TopicInterestViewTests(TestCase):

    def setUp(self):
        self.company = make_company()
        self.user = make_user(self.company)


    def test_missing_dates_returns_400(self):
        resp = api_get({})
        self.assertEqual(resp.status_code, 400)
        self.assertIn("error", resp.data)

    def test_no_data_returns_empty_list(self):
        resp = api_get({
            "start": "2026-01-01",
            "end": "2026-01-31",
        }, self.company)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data, [])

    def test_post_topics_are_counted(self):
        topic = ContentTopic.objects.create(name="Mental Health")

        post = CommunityPost.objects.create(
            user=self.user,
            topic=topic,
            title="t",
            body="b",
            post_type="text",
        )

        CommunityPost.objects.filter(pk=post.pk).update(
            created_at=dt(2026, 1, 10)
        )

        resp = api_get({
            "start": "2026-01-01",
            "end": "2026-02-01",
        }, self.company)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data[0]["name"], "Mental Health")
        self.assertEqual(resp.data[0]["value"], 1)

    def test_combines_same_topic_across_models(self):
        topic = ContentTopic.objects.create(name="Stress")

        post = CommunityPost.objects.create(
            user=self.user,
            topic=topic,
            title="t",
            body="b",
            post_type="text",
        )
        CommunityPost.objects.filter(pk=post.pk).update(
            created_at=dt(2026, 1, 10)
        )

        Appointment.objects.create(
            user=self.user,
            provider_name="Dr X",
            appointment_type="Stress",
            scheduled_for=dt(2026, 1, 12),
            status="completed",
        )

        course = Course.objects.create(
            title="Stress Mgmt",
            instructor="X",
            category="Stress"
        )

        enrollment = UserCourseEnrollment.objects.create(
            user=self.user,
            course=course,
        )
        UserCourseEnrollment.objects.filter(pk=enrollment.pk).update(
            enrolled_at=dt(2026, 1, 15)
        )

        chat = AIChatSession.objects.create(
            user=self.user,
            detected_topic="Stress",
        )
        AIChatSession.objects.filter(pk=chat.pk).update(
            start_time=dt(2026, 1, 18)
        )

        resp = api_get({
            "start": "2026-01-01",
            "end": "2026-02-01",
        }, self.company)

        result = {item["name"]: item["value"] for item in resp.data}

        self.assertEqual(result["Stress"], 4)

    def test_excludes_out_of_range_data(self):
        topic = ContentTopic.objects.create(name="Sleep")

        post = CommunityPost.objects.create(
            user=self.user,
            topic=topic,
            title="t",
            body="b",
            post_type="text",
        )

        CommunityPost.objects.filter(pk=post.pk).update(
            created_at=dt(2025, 12, 31)
        )

        resp = api_get({
            "start": "2026-01-01",
            "end": "2026-02-01",
        }, self.company)

        self.assertEqual(resp.data, [])

    def test_only_counts_users_from_same_company(self):
        other_company = make_company("Other")
        other_user = make_user(other_company, "other@test.com")

        topic = ContentTopic.objects.create(name="Fitness")

        post = CommunityPost.objects.create(
            user=other_user,
            topic=topic,
            title="t",
            body="b",
            post_type="text",
        )

        CommunityPost.objects.filter(pk=post.pk).update(
            created_at=dt(2026, 1, 10)
        )

        resp = api_get({
            "start": "2026-01-01",
            "end": "2026-02-01",
        }, self.company)

        self.assertEqual(resp.data, [])

    def test_invalid_token_returns_empty(self):
        factory = RequestFactory()
        request = factory.get("/topic-interest/", {
            "start": "2026-01-01",
            "end": "2026-02-01",
        })
        request.headers = {"Authorization": "Token invalid"}

        resp = TopicInterestView.as_view()(request)

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data, [])