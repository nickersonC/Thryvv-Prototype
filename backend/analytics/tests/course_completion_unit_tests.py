"""
Unit tests for CourseCompletionProportionsView and related backend components
"""
from tracemalloc import start
from unittest.mock import patch
from analytics.views import CourseCompletionProportionsView
from datetime import datetime, timedelta, date
from django.test import TestCase, RequestFactory
from django.utils import timezone
from django.core import signing
from analytics.views import CourseCompletionProportionsView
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