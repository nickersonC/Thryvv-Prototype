from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.db.models import Avg, Count
from datetime import date, datetime, timedelta
from django.utils import timezone
from dateutil.relativedelta import relativedelta

from .models import (
    CommunityPost,
    AIChatSession,
    Appointment,
    UserCourseEnrollment,
    DailyWellnessMetric,
    DailyWellnessLog,
    PhysicalActivity,
)


class LoginView(APIView):
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({'token': token.key, 'user_id': user.pk})
        return Response({'error': 'Invalid Credentials'}, status=401)


class AggregateStatsView(APIView):
    """
    GET /api/aggregate-stats/

    Query parameters
    ----------------
    start_date  : YYYY-MM-DD  (required)
    end_date    : YYYY-MM-DD  (required, inclusive)
    granularity : week | month | year  (required)
    metric      : engagement_score | active_users | overall_mood | course_completion
                  (default: engagement_score)

    Response
    --------
    {
        "value": <float|null>,
        "change": <float|null>,
        "granularity": "month",
        "metric": "engagement_score",
        "current_period":  {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"},
        "previous_period": {"start": "YYYY-MM-DD", "end": "YYYY-MM-DD"}
    }
    """

    # Metric queries

    def _engagement_score(self, start: date, end: date):
        """Average engagement score across all companies in the window (0-100)."""
        result = DailyWellnessMetric.objects.filter(
            date__gte=start,
            date__lte=end,
        ).aggregate(avg=Avg('engagement_score'))
        return result['avg']

    def _active_users(self, start: date, end: date):
        """
        Count of distinct users who logged at least one DailyWellnessLog
        or PhysicalActivity entry in the window.
        """
        wellness_ids = set(
            DailyWellnessLog.objects.filter(date__gte=start, date__lte=end)
            .values_list('user_id', flat=True).distinct()
        )
        activity_ids = set(
            PhysicalActivity.objects.filter(date__gte=start, date__lte=end)
            .values_list('user_id', flat=True).distinct()
        )
        combined = wellness_ids | activity_ids
        return float(len(combined)) if combined else None

    def _overall_mood(self, start: date, end: date):
        """Average mood_score across all DailyWellnessLog rows in the window (1-10)."""
        result = DailyWellnessLog.objects.filter(
            date__gte=start,
            date__lte=end,
            mood_score__isnull=False,
        ).aggregate(avg=Avg('mood_score'))
        return result['avg']

    def _course_completion(self, start: date, end: date):
        """
        Percentage of enrollments (enrolled within the window) with status='Completed'.
        Returns 0-100 float, or None if there are no enrollments in the window.
        """
        enrollments = UserCourseEnrollment.objects.filter(
            enrolled_at__date__gte=start,
            enrolled_at__date__lte=end,
        )
        total = enrollments.count()
        if total == 0:
            return None
        completed = enrollments.filter(status='Completed').count()
        return (completed / total) * 100

    METRICS = {
        'engagement_score':  _engagement_score,
        'active_users':      _active_users,
        'overall_mood':      _overall_mood,
        'course_completion': _course_completion,
    }

    # Helpers

    @staticmethod
    def _parse_date(value: str, param_name: str) -> date:
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(
                f"'{param_name}' must be a date in YYYY-MM-DD format, got: {value!r}"
            )

    @staticmethod
    def _comparison_period(start: date, end: date, granularity: str) -> tuple[date, date]:
        """Return (prev_start, prev_end) shifted back by one granularity unit."""
        if granularity == 'week':
            prev_end = start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=6)
        elif granularity == 'month':
            prev_start = start - relativedelta(months=1)
            prev_end = end - relativedelta(months=1)
        elif granularity == 'year':
            prev_start = start - relativedelta(years=1)
            prev_end = end - relativedelta(years=1)
        return prev_start, prev_end

    # Request handler

    def get(self, request):
        raw_start = request.query_params.get('start_date')
        raw_end = request.query_params.get('end_date')
        granularity = request.query_params.get(
            'granularity', '').strip().lower()
        metric = request.query_params.get('metric', 'engagement_score').strip()

        # Validate required params
        errors = {}
        if not raw_start:
            errors['start_date'] = 'Required.'
        if not raw_end:
            errors['end_date'] = 'Required.'
        if errors:
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            start_date = self._parse_date(raw_start, 'start_date')
        except ValueError as exc:
            return Response({'start_date': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        try:
            end_date = self._parse_date(raw_end, 'end_date')
        except ValueError as exc:
            return Response({'end_date': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {'error': 'start_date must be on or before end_date'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granularity not in ('week', 'month', 'year'):
            return Response(
                {'error': 'granularity must be one of: week, month, year'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if metric not in self.METRICS:
            return Response(
                {'error': f"metric must be one of: {', '.join(sorted(self.METRICS))}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Compute periods and run the metric query
        prev_start, prev_end = self._comparison_period(
            start_date, end_date, granularity)
        query = self.METRICS[metric]
        current_value = query(self, start_date, end_date)
        previous_value = query(self, prev_start, prev_end)

        # Build response
        base = {
            'granularity':      granularity,
            'metric':           metric,
            'current_period':   {'start': start_date, 'end': end_date},
            'previous_period':  {'start': prev_start, 'end': prev_end},
        }

        if current_value is None:
            return Response({**base, 'value': None, 'change': None,
                             'message': 'No data available for the selected period'})

        if previous_value is None or previous_value == 0:
            change_pct = None
        else:
            change_pct = round(
                ((current_value - previous_value) / previous_value) * 100, 2)

        return Response({**base, 'value': round(current_value, 2), 'change': change_pct})


class TopicInterestView(APIView):
    def get(self, request):

        start_iso = request.GET.get("start")
        end_iso = request.GET.get("end")

        if not start_iso or not end_iso:
            return Response({"error": "start or end of timeframe required"}, status=400)
        
        start_iso = start_iso.split("Z")[0]
        end_iso = end_iso.split("Z")[0]

        start_date = datetime.fromisoformat(start_iso)
        end_date = datetime.fromisoformat(end_iso)

        data = {}

        posts = CommunityPost.objects.filter(
            created_at__date__gte = start_date,
            created_at__date__lt = end_date,
        ).values("topic__name").annotate(count=Count("id"))
        for item in posts:
            topic = item["topic__name"]
            data[topic] = data.get(topic, 0) + item["count"]

        appointments = Appointment.objects.filter(
            scheduled_for__date__gte = start_date,
            scheduled_for__date__lt = end_date,
        ).values("appointment_type").annotate(count=Count("id"))
        for item in appointments:
            topic = item["appointment_type"]
            data[topic] = data.get(topic, 0) + item["count"]

        courses = UserCourseEnrollment.objects.filter(
            enrolled_at__date__gte = start_date,
            enrolled_at__date__lt = end_date,
        ).values("course__category").annotate(count=Count("id"))
        for item in courses:
            topic = item["course__category"]
            data[topic] = data.get(topic, 0) + item["count"]

        chats = AIChatSession.objects.filter(
            start_time__date__gte = start_date,
            start_time__date__lt = end_date,
        ).values("detected_topic").annotate(count=Count("id"))
        for item in chats:
            topic = item["detected_topic"]
            data[topic] = data.get(topic, 0) + item["count"]

        return Response([{"name": k, "value": v} for k, v in data.items()])
