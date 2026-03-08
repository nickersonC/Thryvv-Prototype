from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token
from django.db.models import Avg, Count
from datetime import date, datetime, timedelta
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from django.core import signing

from .models import (
    CommunityPost,
    AIChatSession,
    Appointment,
    UserCourseEnrollment,
    DailyWellnessMetric,
    PhysicalActivityMetric,
    Company,
    EndUser,
    Emotion,
    BaselineCheckIn,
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
    authentication_classes = []
    permission_classes = [AllowAny]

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

        # Backward compatibility for old authenticated flow.
        if hasattr(request.user, 'company'):
            return request.user.company

        return None

    def _metric_average(self, company, start: date, end: date, metric: str):
        filters = {
            'date__gte': start,
            'date__lte': end,
        }
        if company:
            filters['company'] = company

        result = DailyWellnessMetric.objects.filter(**filters).aggregate(avg=Avg(metric))
        return result['avg']

    def _steps_average(self, company, start: date, end: date):
        filters = {
            'recorded_at__date__gte': start,
            'recorded_at__date__lte': end,
        }
        if company:
            filters['user__company'] = company

        result = PhysicalActivityMetric.objects.filter(**filters).aggregate(
            avg=Avg('steps_count')
        )
        return result['avg']

    def _course_completion_rate(self, company, start: date, end: date):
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

    def _get_metric_value(self, company, start: date, end: date, metric: str):
        if metric in ('engagement_score', 'sentiment_score', 'response_count'):
            return self._metric_average(company, start, end, metric)
        if metric == 'steps_count':
            return self._steps_average(company, start, end)
        if metric == 'course_completion':
            return self._course_completion_rate(company, start, end)
        return None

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
        elif granularity == 'day':
            prev_start = start - timedelta(days=1)
            prev_end = end - timedelta(days=1)
        else:
            prev_start = start - timedelta(days=1)
            prev_end = end - timedelta(days=1)
        return prev_start, prev_end

    def get(self, request):
        timeframe = request.query_params.get('timeframe', '').strip().lower()
        granularity = request.query_params.get('granularity', '').strip().lower()
        metric_type = request.query_params.get('metric', 'engagement_score').strip()

        if metric_type not in [
            'engagement_score',
            'sentiment_score',
            'response_count',
            'steps_count',
            'course_completion',
        ]:
            return Response(
                {
                    'error': (
                        'Invalid metric. Use: engagement_score, sentiment_score, '
                        'response_count, steps_count, course_completion'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_start = request.query_params.get('start_date')
        raw_end = request.query_params.get('end_date')

        # Supports both styles:
        # 1) start_date/end_date/granularity (new interval API)
        # 2) timeframe=day|week|month|year (legacy card API)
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

            if granularity not in ('week', 'month', 'year', 'day'):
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
            else:  # year
                current_start = current_end.replace(month=1, day=1)

            granularity = timeframe

        company = self._resolve_company(request)
        previous_start, previous_end = self._comparison_period(
            current_start,
            current_end,
            granularity,
        )

        current_value = self._get_metric_value(
            company,
            current_start,
            current_end,
            metric_type,
        )
        previous_value = self._get_metric_value(
            company,
            previous_start,
            previous_end,
            metric_type,
        )

        base = {
            'granularity': granularity,
            'timeframe': granularity,
            'metric': metric_type,
            'current_period': {'start': current_start, 'end': current_end},
            'previous_period': {'start': previous_start, 'end': previous_end},
        }

        if current_value is None:
            return Response({
                **base,
                'value': None,
                'change': None,
                'message': 'No data available for current period',
            })

        if previous_value is None or previous_value == 0:
            change_percentage = None
        else:
            change_percentage = ((current_value - previous_value) / previous_value) * 100

        return Response({
            **base,
            'value': round(current_value, 2),
            'change': round(change_percentage, 2) if change_percentage is not None else None,
        })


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

        chart_data = [
            {"name": key, "value": value}
            for key, value in data.items()
        ]

        return Response(chart_data)


# ==========================================
# ViewSets for REST API (No Authentication for Dev)
# ==========================================

class EmotionViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only ViewSet for emotions"""
    queryset = Emotion.objects.all()
    serializer_class = EmotionSerializer


class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only companies plus generated company token endpoint."""

    queryset = Company.objects.all().order_by('name')
    serializer_class = CompanySerializer

    @action(detail=True, methods=['post'])
    def generate_token(self, request, pk=None):
        company = self.get_object()
        payload = {
            'company_id': company.id,
            'company_name': company.name,
        }
        token = signing.dumps(payload, salt='thryvv-company-auth')
        return Response({
            'token': token,
            'company_id': company.id,
            'company_name': company.name,
        })


class BaselineCheckInViewSet(viewsets.ModelViewSet):
    """ViewSet for baseline check-ins - development mode without auth"""
    serializer_class = BaselineCheckInSerializer
    
    def get_queryset(self):
        return BaselineCheckIn.objects.all().order_by('-checkin_timestamp')
    
    def create(self, request, *args, **kwargs):
        # In dev mode, assign to first user if not specified
        if 'user' not in request.data:
            first_user = EndUser.objects.first()
            if first_user:
                request.data['user'] = first_user.id
        return super().create(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary statistics for all check-ins"""
        checkins = BaselineCheckIn.objects.all()
        from django.db.models import Avg
        stats = checkins.aggregate(
            avg_energy=Avg('energy_level'),
            avg_stress=Avg('stress_level'),
            avg_wellness=Avg('wellness_score')
        )
        return Response(stats)
    
    @action(detail=False, methods=['get'])
    def trends(self, request):
        """Get trend data for all check-ins"""
        checkins = BaselineCheckIn.objects.all().order_by('checkin_timestamp')
        serializer = self.get_serializer(checkins, many=True)
        return Response(serializer.data)


class UserProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for user profiles - development mode without auth"""
    serializer_class = UserSerializer
    
    def get_queryset(self):
        return EndUser.objects.all()
    
    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        """Get or update first user profile (demo mode)"""
        user = EndUser.objects.first()
        if request.method == 'GET':
            serializer = self.get_serializer(user)
            return Response(serializer.data)
        elif request.method == 'PATCH':
            serializer = self.get_serializer(user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
    
    @action(detail=True, methods=['patch'])
    def update_demographics(self, request, pk=None):
        """Update user demographics"""
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class DailyAggregateViewSet(viewsets.ViewSet):
    """ViewSet for company daily aggregates - development mode without auth"""
    
    @action(detail=False, methods=['get'])
    def today(self, request):
        """Get today's aggregate for first company"""
        company = Company.objects.first()
        if not company:
            return Response({'error': 'No company found'}, status=404)
        
        today = datetime.now().date()
        aggregate = company.get_daily_aggregate(today)
        
        return Response({
            'date': today,
            'company': company.name,
            **aggregate
        })
    
    @action(detail=False, methods=['get'])
    def date(self, request):
        """Get aggregate for specific date"""
        company = Company.objects.first()
        if not company:
            return Response({'error': 'No company found'}, status=404)
        
        date_str = request.query_params.get('date')
        if not date_str:
            return Response({'error': 'Date parameter required'}, status=400)
        
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
        
        aggregate = company.get_daily_aggregate(date)
        
        return Response({
            'date': date,
            'company': company.name,
            **aggregate
        })
    
    @action(detail=False, methods=['get'])
    def date_range(self, request):
        """Get aggregates for date range"""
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
            aggregate = company.get_daily_aggregate(current_date)
            results.append({
                'date': current_date,
                **aggregate
            })
            current_date += timedelta(days=1)
        
        return Response({
            'company': company.name,
            'start_date': start_date,
            'end_date': end_date,
            'data': results
        })


class BurnoutRiskLevelViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only ViewSet for burnout risk levels"""
    queryset = BurnoutRiskLevel.objects.all()
    serializer_class = BurnoutRiskLevelSerializer


class BurnoutAssessmentViewSet(viewsets.ModelViewSet):
    """ViewSet for burnout assessments - development mode without auth"""
    serializer_class = BurnoutAssessmentSerializer
    
    def get_queryset(self):
        return BurnoutAssessment.objects.all().order_by('-assessment_timestamp')
    
    def create(self, request, *args, **kwargs):
        # In dev mode, assign to first user if not specified
        if 'user' not in request.data:
            first_user = EndUser.objects.first()
            if first_user:
                request.data['user'] = first_user.id
        return super().create(request, *args, **kwargs)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent assessments"""
        assessments = BurnoutAssessment.objects.all().order_by('-assessment_timestamp')[:10]
        serializer = self.get_serializer(assessments, many=True)
        return Response(serializer.data)
