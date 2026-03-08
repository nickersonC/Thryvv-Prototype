from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token
from django.db.models import Avg, Count
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
from django.core import signing

from .models import (
    CommunityPost,
    AIChatSession,
    Appointment,
    UserCourseEnrollment,
    DailyWellnessMetric,
    PhysicalActivityMetric,
    BaselineCheckIn,
    Company,
    EndUser,
    Emotion,
    BurnoutRiskLevel,
    BurnoutAssessment,
)

from rest_framework import viewsets
from rest_framework.decorators import action
from .serializers import (
    EmotionSerializer,
    CompanySerializer,
    BaselineCheckInSerializer,
    UserSerializer,
    BurnoutRiskLevelSerializer,
    BurnoutAssessmentSerializer,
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
    granularity : day | week | month | year  (required)
    metric      : engagement_score | overall_mood | active_users |
                  course_completion | steps_count  (default: engagement_score)

    Metric sources
    --------------
    engagement_score  -> Avg(DailyWellnessMetric.engagement_score), filtered by company
    overall_mood      -> Avg(BaselineCheckIn.energy_level) 1-10 raw score
    active_users      -> count of distinct users with any BaselineCheckIn in the window
    course_completion -> % of UserCourseEnrollments with status='Completed'
    steps_count       -> Avg(PhysicalActivityMetric.steps_count)
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    SUPPORTED_METRICS = {
        'engagement_score',
        'overall_mood',
        'active_users',
        'course_completion',
        'steps_count',
    }

    # -----------------------------------------------------------------------
    # Company resolution
    # -----------------------------------------------------------------------

    def _resolve_company(self, request):
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Token '):
            raw_token = auth_header.split(' ', 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt='thryvv-company-auth')
                company_id = payload.get('company_id')
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass

        if hasattr(request.user, 'company'):
            return request.user.company

        return None

    # -----------------------------------------------------------------------
    # Metric queries
    # -----------------------------------------------------------------------

    def _engagement_score(self, company, start: date, end: date):
        """Average engagement score from DailyWellnessMetric (0-100)."""
        filters = {'date__gte': start, 'date__lte': end}
        if company:
            filters['company'] = company
        result = DailyWellnessMetric.objects.filter(
            **filters).aggregate(avg=Avg('engagement_score'))
        return result['avg']

    def _overall_mood(self, company, start: date, end: date):
        """
        Average energy_level from BaselineCheckIn (1-10 raw score).
        Energy level is the closest proxy for mood.
        """
        filters = {
            'checkin_timestamp__date__gte': start,
            'checkin_timestamp__date__lte': end,
            'energy_level__isnull': False,
        }
        if company:
            filters['user__company'] = company
        result = BaselineCheckIn.objects.filter(
            **filters).aggregate(avg=Avg('energy_level'))
        return result['avg']

    def _active_users(self, company, start: date, end: date):
        """
        Participation rate: (distinct users with a BaselineCheckIn in the window)
        divided by (total active employees in the company) * 100.
        e.g. 28 out of 28 active employees checked in → 100.0
        Returns 0-100 float, or None if there are no employees to compare against.
        """
        filters = {
            'checkin_timestamp__date__gte': start,
            'checkin_timestamp__date__lte': end,
        }
        if company:
            filters['user__company'] = company
            total_users = EndUser.objects.filter(
                company=company, is_active=True).count()
        else:
            total_users = EndUser.objects.filter(is_active=True).count()

        if total_users == 0:
            return None

        active_count = (
            BaselineCheckIn.objects
            .filter(**filters)
            .values('user_id')
            .distinct()
            .count()
        )
        return (active_count / total_users) * 100

    def _course_completion(self, company, start: date, end: date):
        """
        Percentage of enrollments (enrolled within the window) with status='Completed'.
        Returns 0-100 float, or None if there are no enrollments in the window.
        """
        filters = {
            'enrolled_at__date__gte': start,
            'enrolled_at__date__lte': end,
        }
        if company:
            filters['user__company'] = company
        enrollments = UserCourseEnrollment.objects.filter(**filters)
        total = enrollments.count()
        if total == 0:
            return None
        completed = enrollments.filter(status='Completed').count()
        return (completed / total) * 100

    def _steps_count(self, company, start: date, end: date):
        """Average daily step count from PhysicalActivityMetric."""
        filters = {
            'recorded_at__date__gte': start,
            'recorded_at__date__lte': end,
        }
        if company:
            filters['user__company'] = company
        result = PhysicalActivityMetric.objects.filter(
            **filters).aggregate(avg=Avg('steps_count'))
        return result['avg']

    METRIC_DISPATCH = {
        'engagement_score': _engagement_score,
        'overall_mood':     _overall_mood,
        'active_users':     _active_users,
        'course_completion': _course_completion,
        'steps_count':      _steps_count,
    }

    # -----------------------------------------------------------------------
    # Helpers
    # -----------------------------------------------------------------------

    @staticmethod
    def _parse_date(value: str, param_name: str) -> date:
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(
                f"'{param_name}' must be a date in YYYY-MM-DD format, got: {value!r}"
            )

    @staticmethod
    def _comparison_period(start: date, end: date, granularity: str):
        if granularity == 'week':
            prev_end = start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=6)
        elif granularity == 'month':
            prev_start = start - relativedelta(months=1)
            prev_end = end - relativedelta(months=1)
        elif granularity == 'year':
            prev_start = start - relativedelta(years=1)
            prev_end = end - relativedelta(years=1)
        else:  # day or fallback
            prev_start = start - timedelta(days=1)
            prev_end = end - timedelta(days=1)
        return prev_start, prev_end

    # -----------------------------------------------------------------------
    # Request handler
    # -----------------------------------------------------------------------

    def get(self, request):
        raw_start = request.query_params.get('start_date')
        raw_end = request.query_params.get('end_date')
        granularity = request.query_params.get(
            'granularity', '').strip().lower()
        metric = request.query_params.get('metric', 'engagement_score').strip()

        timeframe = request.query_params.get('timeframe', '').strip().lower()

        if metric not in self.SUPPORTED_METRICS:
            return Response(
                {'error': f"metric must be one of: {', '.join(sorted(self.SUPPORTED_METRICS))}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if raw_start and raw_end:
            try:
                current_start = self._parse_date(raw_start, 'start_date')
            except ValueError as exc:
                return Response({'start_date': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

            try:
                current_end = self._parse_date(raw_end, 'end_date')
            except ValueError as exc:
                return Response({'end_date': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

            if current_start > current_end:
                return Response(
                    {'error': 'start_date must be on or before end_date'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if granularity not in ('day', 'week', 'month', 'year'):
                return Response(
                    {'error': 'granularity must be one of: day, week, month, year'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            if timeframe not in ('day', 'week', 'month', 'year'):
                timeframe = 'day'
            current_end = datetime.now().date()
            if timeframe == 'day':
                current_start = current_end
            elif timeframe == 'week':
                current_start = current_end - timedelta(days=6)
            elif timeframe == 'month':
                current_start = current_end.replace(day=1)
            else:
                current_start = current_end.replace(month=1, day=1)
            granularity = timeframe

        company = self._resolve_company(request)
        prev_start, prev_end = self._comparison_period(
            current_start, current_end, granularity)

        query = self.METRIC_DISPATCH[metric]
        current_value = query(self, company, current_start, current_end)
        previous_value = query(self, company, prev_start, prev_end)

        base = {
            'granularity':      granularity,
            'metric':           metric,
            'current_period':   {'start': current_start, 'end': current_end},
            'previous_period':  {'start': prev_start,    'end': prev_end},
        }

        if current_value is None:
            return Response({
                **base,
                'value': None,
                'change': None,
                'message': 'No data available for the selected period',
            })

        if previous_value is None or previous_value == 0:
            change_pct = None
        else:
            change_pct = round(
                ((current_value - previous_value) / previous_value) * 100, 2)

        return Response({
            **base,
            'value': round(current_value, 2),
            'change': change_pct,
        })


class TopicInterestView(APIView):
    def get(self, request):
        start_iso = request.GET.get('start')
        end_iso = request.GET.get('end')

        if not start_iso or not end_iso:
            return Response({'error': 'start or end of timeframe required'}, status=400)

        start_iso = start_iso.split('Z')[0]
        end_iso = end_iso.split('Z')[0]

        start_date = datetime.fromisoformat(start_iso)
        end_date = datetime.fromisoformat(end_iso)

        data = {}

        posts = CommunityPost.objects.filter(
            created_at__date__gte=start_date,
            created_at__date__lt=end_date,
        ).values('topic__name').annotate(count=Count('id'))
        for item in posts:
            topic = item['topic__name']
            data[topic] = data.get(topic, 0) + item['count']

        appointments = Appointment.objects.filter(
            scheduled_for__date__gte=start_date,
            scheduled_for__date__lt=end_date,
        ).values('appointment_type').annotate(count=Count('id'))
        for item in appointments:
            topic = item['appointment_type']
            data[topic] = data.get(topic, 0) + item['count']

        courses = UserCourseEnrollment.objects.filter(
            enrolled_at__date__gte=start_date,
            enrolled_at__date__lt=end_date,
        ).values('course__category').annotate(count=Count('id'))
        for item in courses:
            topic = item['course__category']
            data[topic] = data.get(topic, 0) + item['count']

        chats = AIChatSession.objects.filter(
            start_time__date__gte=start_date,
            start_time__date__lt=end_date,
        ).values('detected_topic').annotate(count=Count('id'))
        for item in chats:
            topic = item['detected_topic']
            data[topic] = data.get(topic, 0) + item['count']

        return Response([{'name': k, 'value': v} for k, v in data.items()])


class EmotionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Emotion.objects.all()
    serializer_class = EmotionSerializer


class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Company.objects.all().order_by('name')
    serializer_class = CompanySerializer

    @action(detail=True, methods=['post'])
    def generate_token(self, request, pk=None):
        company = self.get_object()
        payload = {'company_id': company.id, 'company_name': company.name}
        token = signing.dumps(payload, salt='thryvv-company-auth')
        return Response({'token': token, 'company_id': company.id, 'company_name': company.name})


class BaselineCheckInViewSet(viewsets.ModelViewSet):
    serializer_class = BaselineCheckInSerializer

    def get_queryset(self):
        return BaselineCheckIn.objects.all().order_by('-checkin_timestamp')

    def create(self, request, *args, **kwargs):
        if 'user' not in request.data:
            first_user = EndUser.objects.first()
            if first_user:
                request.data['user'] = first_user.id
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        checkins = BaselineCheckIn.objects.all()
        stats = checkins.aggregate(
            avg_energy=Avg('energy_level'),
            avg_stress=Avg('stress_level'),
        )
        return Response(stats)

    @action(detail=False, methods=['get'])
    def trends(self, request):
        checkins = BaselineCheckIn.objects.all().order_by('checkin_timestamp')
        serializer = self.get_serializer(checkins, many=True)
        return Response(serializer.data)


class UserProfileViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer

    def get_queryset(self):
        return EndUser.objects.all()

    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        user = EndUser.objects.first()
        if request.method == 'GET':
            serializer = self.get_serializer(user)
            return Response(serializer.data)
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=True, methods=['patch'])
    def update_demographics(self, request, pk=None):
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class DailyAggregateViewSet(viewsets.ViewSet):
    @action(detail=False, methods=['get'])
    def today(self, request):
        company = Company.objects.first()
        if not company:
            return Response({'error': 'No company found'}, status=404)
        today = datetime.now().date()
        return Response({'date': today, 'company': company.name, **company.get_daily_aggregate(today)})

    @action(detail=False, methods=['get'])
    def date(self, request):
        company = Company.objects.first()
        if not company:
            return Response({'error': 'No company found'}, status=404)
        date_str = request.query_params.get('date')
        if not date_str:
            return Response({'error': 'Date parameter required'}, status=400)
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
        return Response({'date': selected_date, 'company': company.name, **company.get_daily_aggregate(selected_date)})

    @action(detail=False, methods=['get'])
    def date_range(self, request):
        company = Company.objects.first()
        if not company:
            return Response({'error': 'No company found'}, status=404)
        start_str = request.query_params.get('start')
        end_str = request.query_params.get('end')
        if not start_str or not end_str:
            return Response({'error': 'Start and end date parameters required'}, status=400)
        try:
            start_date = datetime.strptime(start_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_str, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
        results = []
        current_date = start_date
        while current_date <= end_date:
            results.append(
                {'date': current_date, **company.get_daily_aggregate(current_date)})
            current_date += timedelta(days=1)
        return Response({'company': company.name, 'start_date': start_date, 'end_date': end_date, 'data': results})


class BurnoutRiskLevelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BurnoutRiskLevel.objects.all()
    serializer_class = BurnoutRiskLevelSerializer


class BurnoutAssessmentViewSet(viewsets.ModelViewSet):
    serializer_class = BurnoutAssessmentSerializer

    def get_queryset(self):
        return BurnoutAssessment.objects.all().order_by('-assessment_timestamp')

    def create(self, request, *args, **kwargs):
        if 'user' not in request.data:
            first_user = EndUser.objects.first()
            if first_user:
                request.data['user'] = first_user.id
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        assessments = BurnoutAssessment.objects.all().order_by(
            '-assessment_timestamp')[:10]
        serializer = self.get_serializer(assessments, many=True)
        return Response(serializer.data)
