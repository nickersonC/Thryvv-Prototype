"""
Unit tests for MoodProportionsView
"""
from datetime import datetime, timedelta, date
from django.utils import timezone
from django.urls import reverse
from django.core import signing
from rest_framework.test import APITestCase
from rest_framework import status

from analytics.models import (
    Company,
    EndUser,
    Emotion,
    BaselineCheckIn,
    BaselineCheckInEmotion
)

class MoodProportionsViewTests(APITestCase):

    # Population creation and helper functions

    def setUp(self):
        self.url = reverse("mood-proportion-data")

        self.company = Company.objects.create(
            name="TestCo",
            industry="Tech"
        )

        self.user = EndUser.objects.create(
            company=self.company,
            email="user@test.com",
            first_name="Test",
            last_name="User"
        )

        self.positive = Emotion.objects.create(name="Happy", category="positive")
        self.neutral = Emotion.objects.create(name="Okay", category="neutral")
        self.negative = Emotion.objects.create(name="Stressed", category="negative")

        self.today = date.today()

    def create_checkin(self, user, emotion, day):
        dt = timezone.make_aware(
            datetime.combine(day, datetime.min.time())
        )

        checkin = BaselineCheckIn.objects.create(
            user=user,
            checkin_timestamp=dt,
            energy_level=5,
            stress_level=5
        )

        BaselineCheckInEmotion.objects.create(
            checkin=checkin,
            emotion=emotion,
            position=1
        )

    def create_bulk(self, emotion, count, day, user=None):
        user = user or self.user
        for _ in range(count):
            self.create_checkin(user, emotion, day)

    def auth_token(self, company_id):
        return signing.dumps(
            {"company_id": company_id},
            salt="thryvv-company-auth"
        )

    # Tests

    def test_url_resolves(self):
        self.assertEqual(self.url, "/api/mood-proportion-data/")

    def test_requires_dates(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 400)

    def test_returns_200(self):
        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_response_shape(self):
        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        self.assertIn("chart_data", response.data)
        self.assertIn("segments", response.data)
        self.assertIn("alert_text", response.data)

    def test_category_mapping_percentages(self):
        self.create_bulk(self.positive, 10, self.today)
        self.create_bulk(self.neutral, 5, self.today)
        self.create_bulk(self.negative, 5, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertEqual(data["low"], 50)
        self.assertEqual(data["moderate"], 25)
        self.assertEqual(data["high"], 25)


    def test_below_threshold_hidden(self):
        self.create_bulk(self.positive, 10, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertEqual(data["low"], 0)
        self.assertEqual(data["moderate"], 0)
        self.assertEqual(data["high"], 0)

        self.assertIsNotNone(response.data["alert_text"])

    def test_exact_threshold_visible(self):
        self.create_bulk(self.positive, 20, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertEqual(data["low"], 100)

    def test_exact_plus_one_threshold_visible(self):
        self.create_bulk(self.positive, 21, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertEqual(data["low"], 100)

    def test_date_range_filtering(self):
        yesterday = self.today - timedelta(days=1)

        self.create_bulk(self.positive, 20, yesterday)
        self.create_bulk(self.negative, 20, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertEqual(data["high"], 100)
        self.assertEqual(data["low"], 0)

    def test_daily_granularity(self):
        d1 = self.today - timedelta(days=1)
        d2 = self.today

        self.create_bulk(self.positive, 20, d1)
        self.create_bulk(self.negative, 20, d2)

        response = self.client.get(self.url, {
            "start_date": d1,
            "end_date": d2,
            "granularity": "day"
        })

        self.assertEqual(len(response.data["chart_data"]), 2)

    def test_monthly_granularity(self):
        self.create_bulk(self.positive, 20, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today.replace(day=1),
            "end_date": self.today,
            "granularity": "year"
        })

        self.assertEqual(len(response.data["chart_data"]), 1)

    def test_company_scoping_with_token(self):
        other_company = Company.objects.create(
            name="OtherCo",
            industry="Finance"
        )

        other_user = EndUser.objects.create(
            company=other_company,
            email="other@test.com",
            first_name="Other",
            last_name="User"
        )

        self.create_bulk(self.positive, 20, self.today, user=self.user)

        self.create_bulk(self.negative, 20, self.today, user=other_user)

        token = self.auth_token(self.company.id)

        response = self.client.get(
            self.url,
            {
                "start_date": self.today,
                "end_date": self.today
            },
            HTTP_AUTHORIZATION=f"Token {token}"
        )

        data = response.data["chart_data"][0]

        self.assertEqual(data["low"], 100)
        self.assertEqual(data["high"], 0)

    def test_no_data_returns_zeroes(self):
        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertEqual(data["low"], 0)
        self.assertEqual(data["moderate"], 0)
        self.assertEqual(data["high"], 0)

    def test_multiple_emotions_same_checkin(self):
        checkin = BaselineCheckIn.objects.create(
            user=self.user,
            checkin_timestamp=timezone.make_aware(datetime.combine(self.today, datetime.min.time())),
            energy_level=5,
            stress_level=5
        )

        BaselineCheckInEmotion.objects.create(
            checkin=checkin,
            emotion=self.positive,
            position=1
        )

        BaselineCheckInEmotion.objects.create(
            checkin=checkin,
            emotion=self.negative,
            position=2
        )

        self.create_bulk(self.positive, 18, self.today)

        response = self.client.get(self.url, {
            "start_date": self.today,
            "end_date": self.today
        })

        data = response.data["chart_data"][0]

        self.assertTrue(data["low"], 95)
        self.assertTrue(data["high"], 5)