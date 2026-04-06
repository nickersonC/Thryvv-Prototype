"""
analytics/views/__init__.py

Refactor views.py which this serves as the old file and imports all needed views.
"""

from .auth import LoginView
from .aggregate_stats import AggregateStatsView
from .trends import (
    BurnoutRiskSummaryView,
    ParticipationTrendsView,
    SentimentTrendsView,
    CommunityTrendsView,
    CommunityPostTrendsView,
    TopicInterestView,
)
from .distributions import (
    MoodProportionsView,
    CourseCompletionProportionsView,
    CourseCompletionCardView,
    SentimentDistributionView,
    PhysicalDistributionView,
)
from .aggregate_insights import (
    AggregateInsightDistributionView,
    AggregateInsightTrendView,
)
from .ai_insights import AIInsightsView
from .viewsets import (
    EmotionViewSet,
    CompanyViewSet,
    BaselineCheckInViewSet,
    UserProfileViewSet,
    DailyAggregateViewSet,
    BurnoutRiskLevelViewSet,
    BurnoutAssessmentViewSet,
)
from django.http import JsonResponse


__all__ = [
    # Auth
    "LoginView",
    # Aggregate cards
    "AggregateStatsView",
    # Time-series charts
    "BurnoutRiskSummaryView",
    "ParticipationTrendsView",
    "SentimentTrendsView",
    "CommunityTrendsView",
    "CommunityPostTrendsView",
    "TopicInterestView",
    # Distribution / proportion charts
    "MoodProportionsView",
    "CourseCompletionProportionsView",
    "CourseCompletionCardView",
    "SentimentDistributionView",
    "PhysicalDistributionView",
    # Aggregate insight
    "AggregateInsightDistributionView",
    "AggregateInsightTrendView",
    # AI
    "AIInsightsView",
    # Model ViewSets
    "EmotionViewSet",
    "CompanyViewSet",
    "BaselineCheckInViewSet",
    "UserProfileViewSet",
    "DailyAggregateViewSet",
    "BurnoutRiskLevelViewSet",
    "BurnoutAssessmentViewSet",
]


def health_check(request):
    return JsonResponse({"status": "ok"}, status=200)