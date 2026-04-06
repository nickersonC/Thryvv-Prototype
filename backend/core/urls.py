"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from analytics.views import (
    LoginView,
    AggregateStatsView,
    TopicInterestView,
    BurnoutRiskSummaryView,
    ParticipationTrendsView,
    SentimentTrendsView,
    CommunityTrendsView,
    CommunityPostTrendsView,
    EmotionViewSet,
    CompanyViewSet,
    BaselineCheckInViewSet,
    UserProfileViewSet,
    DailyAggregateViewSet,
    BurnoutRiskLevelViewSet,
    BurnoutAssessmentViewSet,
    MoodProportionsView,
    CourseCompletionProportionsView,
    SentimentDistributionView,
    PhysicalDistributionView,
    CourseCompletionCardView,
    AggregateInsightDistributionView,
    AggregateInsightTrendView,
    AIInsightsView,
     health_check,
)

router = DefaultRouter()
router.register(r'emotions', EmotionViewSet, basename='emotion')
router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'baseline-checkins', BaselineCheckInViewSet,
                basename='baseline-checkin')
router.register(r'users', UserProfileViewSet, basename='user-profile')
router.register(r'daily-aggregate', DailyAggregateViewSet,
                basename='daily-aggregate')
router.register(r'burnout-risk-levels', BurnoutRiskLevelViewSet,
                basename='burnout-risk-level')
router.register(r'burnout-assessments', BurnoutAssessmentViewSet,
                basename='burnout-assessment')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/login/', LoginView.as_view(), name='login'),
    path('api/aggregate-stats/', AggregateStatsView.as_view(),
         name='aggregate-stats'),
    path('api/burnout-risk-summary/', BurnoutRiskSummaryView.as_view(),
         name='burnout-risk-summary'),
    path('api/participation-trends/', ParticipationTrendsView.as_view(),
         name='participation-trends'),
    path('api/sentiment-trends/', SentimentTrendsView.as_view(),
         name='sentiment-trends'),
    path('api/community-trends/', CommunityTrendsView.as_view(),
         name='community-trends'),
    path('api/community-post-trends/', CommunityPostTrendsView.as_view(),
         name='community-post-trends'),
    path('api/sentiment-distribution/',
         SentimentDistributionView.as_view(), name='sentiment-distribution'),
    path('api/physical-distribution/', PhysicalDistributionView.as_view(),
         name='physical-distribution'),
    path('api/aggregate-insights/distribution/',
         AggregateInsightDistributionView.as_view(), name='aggregate-insight-distribution'),
    path('api/aggregate-insights/trend/',
         AggregateInsightTrendView.as_view(), name='aggregate-insight-trend'),
    path('api/', include(router.urls)),
    path('api/topics', TopicInterestView.as_view(), name='topics-data'),
    path('api/mood-proportion-data/', MoodProportionsView.as_view(),
         name='mood-proportion-data'),
    path('api/course-completion-proportion-data/',
         CourseCompletionProportionsView.as_view(), name='course-completion-proportion-data'),
    path('api/course-completion-percentage-data/',
         CourseCompletionCardView.as_view(), name='course-completion-percentage-data'),
    path('api/ai-insights/', AIInsightsView.as_view(), name='ai-insights'),
     path('api/health/', health_check, name='health-check'),

]
