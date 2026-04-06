"""
Unit tests for CourseCompletionCardView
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
    Course,
    UserCourseEnrollment
)


class CourseCompletionCardViewTests(APITestCase):

    # Setup and build population

    def setUp(self):
        self.url = reverse("course-completion-percentage-data")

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

        self.today = date.today()

        self.course1 = Course.objects.create(title="Course 1")
        self.course2 = Course.objects.create(title="Course 2")
        self.course3 = Course.objects.create(title="Course 3")
        self.course4 = Course.objects.create(title="Course 4")

    def auth_token(self, company_id):
        return signing.dumps(
            {"company_id": company_id},
            salt="thryvv-company-auth"
        )

    def auth_headers(self):
        token = self.auth_token(self.company.id)
        return {"HTTP_AUTHORIZATION": f"Token {token}"}

    def enroll(self, course, status="Completed", day=None, user=None):
        """
        Create enrollment with correct timestamp (fixes auto_now_add issue)
        """
        user = user or self.user
        day = day or self.today

        dt = timezone.make_aware(datetime.combine(day, datetime.min.time()))

        enrollment = UserCourseEnrollment.objects.create(
            user=user,
            course=course,
            status=status
        )

        enrollment.enrolled_at = dt
        enrollment.save(update_fields=["enrolled_at"])

        return enrollment

    def bulk_enroll(self, course, completed, total, day=None, user=None):
        day = day or self.today
        user = user or self.user

        for _ in range(completed):
            self.enroll(course, "Completed", day, user)

        for _ in range(total - completed):
            self.enroll(course, "In Progress", day, user)

    # Course Completion Unit Tests

    def test_requires_auth(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 401)

    def test_returns_200_with_auth(self):
        response = self.client.get(self.url, **self.auth_headers())
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_response_shape(self):
        response = self.client.get(self.url, **self.auth_headers())

        self.assertIn("topCompleted", response.data)
        self.assertIn("leastCompleted", response.data)

    def test_completion_rate_calculation(self):
        self.bulk_enroll(self.course1, completed=5, total=10)

        response = self.client.get(self.url, **self.auth_headers())

        course = response.data["topCompleted"][0]
        self.assertEqual(course["completionRate"], 50.0)

    def test_top_courses_ordering(self):
        self.bulk_enroll(self.course1, 9, 10)
        self.bulk_enroll(self.course2, 5, 10)
        self.bulk_enroll(self.course3, 2, 10)

        response = self.client.get(self.url, **self.auth_headers())

        top = response.data["topCompleted"]

        self.assertEqual(top[0]["name"], "Course 1")
        self.assertEqual(top[1]["name"], "Course 2")
        self.assertEqual(top[2]["name"], "Course 3")

    def test_least_courses_ordering(self):
        self.bulk_enroll(self.course1, 9, 10)
        self.bulk_enroll(self.course2, 5, 10)
        self.bulk_enroll(self.course3, 1, 10)

        response = self.client.get(self.url, **self.auth_headers())

        least = response.data["leastCompleted"]

        self.assertEqual(least[0]["name"], "Course 3")
        self.assertEqual(least[1]["name"], "Course 2")

    def test_only_top_three_returned(self):
        self.bulk_enroll(self.course1, 9, 10)
        self.bulk_enroll(self.course2, 8, 10)
        self.bulk_enroll(self.course3, 7, 10)
        self.bulk_enroll(self.course4, 6, 10)

        response = self.client.get(self.url, **self.auth_headers())

        self.assertEqual(len(response.data["topCompleted"]), 3)

    def test_date_filtering(self):
        yesterday = self.today - timedelta(days=1)

        # should be excluded
        self.bulk_enroll(self.course1, 10, 10, yesterday)

        # should be included
        self.bulk_enroll(self.course2, 0, 10, self.today)

        response = self.client.get(
            self.url,
            {
                "start_date": self.today,
                "end_date": self.today
            },
            **self.auth_headers()
        )

        names = [c["name"] for c in response.data["topCompleted"]]

        self.assertIn("Course 2", names)
        self.assertNotIn("Course 1", names)

    def test_company_scoping(self):
        other_company = Company.objects.create(name="OtherCo")

        other_user = EndUser.objects.create(
            company=other_company,
            email="other@test.com",
            first_name="Other",
            last_name="User"
        )

        self.bulk_enroll(self.course1, 10, 10, user=self.user)

        for _ in range(10):
            self.enroll(self.course1, "In Progress", user=other_user)

        response = self.client.get(self.url, **self.auth_headers())

        course = response.data["topCompleted"][0]
        self.assertEqual(course["completionRate"], 100.0)

    def test_no_data_returns_empty_lists(self):
        response = self.client.get(self.url, **self.auth_headers())

        self.assertEqual(response.data["topCompleted"], [])
        self.assertEqual(response.data["leastCompleted"], [])