"""
analytics/views/__init__.py

Refactor of the old views.py, this should import everything from the seperate files.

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
    "SentimentDistributionView",
    "PhysicalDistributionView",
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
