"""
analytics/views/__init__.py

Public surface of the views package — re-exports every class that
urls.py (and any other consumer) imports from `analytics.views`.

Splitting views.py into sub-modules is a pure internal refactor:
nothing outside this package needs to change its import paths.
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
    SentimentDistributionView,
    PhysicalDistributionView,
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

__all__ = [
    # Auth
    "LoginView",
    # Aggregate KPI cards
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
    "SentimentDistributionView",
    "PhysicalDistributionView",
    # AI
    "AIInsightsView",
    # Model ViewSets (registered with DRF router)
    "EmotionViewSet",
    "CompanyViewSet",
    "BaselineCheckInViewSet",
    "UserProfileViewSet",
    "DailyAggregateViewSet",
    "BurnoutRiskLevelViewSet",
    "BurnoutAssessmentViewSet",
]
