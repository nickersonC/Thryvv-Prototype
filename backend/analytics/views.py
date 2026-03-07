from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.db.models import Avg
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Count
from django.core import signing

from .models import (
     CommunityPost,
     AIChatSession,
     Appointment,
     UserCourseEnrollment,
     DailyWellnessMetric,
     Company,
     EndUser,
     Emotion,
     BaselineCheckIn,
     BurnoutRiskLevel,
     BurnoutAssessment
)

from rest_framework import viewsets
from rest_framework.decorators import action
from .serializers import (
    EmotionSerializer,
    CompanySerializer,
    BaselineCheckInSerializer,
    UserSerializer,
    BurnoutRiskLevelSerializer,
    BurnoutAssessmentSerializer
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
    
    def get(self, request):
        timeframe = request.query_params.get('timeframe', 'day')
        metric_type = request.query_params.get('metric', 'engagement_score')

        company = self._resolve_company(request)
        if not company:
            return Response(
                {'error': 'Unable to resolve company from token'}, 
                status=status.HTTP_400_BAD_REQUEST
            )

        today = datetime.now().date()
        
        if timeframe == 'day':
            current_start = today
            current_end = today
            # Previous day
            previous_start = today - timedelta(days=1)
            previous_end = today - timedelta(days=1)
        elif timeframe == 'month':
            current_start = today.replace(day=1)
            current_end = today
            # Previous month
            previous_end = current_start - timedelta(days=1)
            previous_start = previous_end.replace(day=1)
        elif timeframe == 'year':
            current_start = today.replace(month=1, day=1)
            current_end = today
            # Previous year
            previous_end = current_start - timedelta(days=1)
            previous_start = previous_end.replace(month=1, day=1)
        else:
            return Response(
                {'error': 'Invalid timeframe. Use: day, month, or year'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if metric_type not in ['engagement_score']: # You can add more metrics here, however you need a query for it
            return Response(
                {'error': 'Invalid metric. Use: engagement_score'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        current_metrics = DailyWellnessMetric.objects.filter(
            company=company,
            date__gte=current_start,
            date__lte=current_end
        ).aggregate(avg_value=Avg(metric_type))
        
        previous_metrics = DailyWellnessMetric.objects.filter(
            company=company,
            date__gte=previous_start,
            date__lte=previous_end
        ).aggregate(avg_value=Avg(metric_type))
        
        current_value = current_metrics['avg_value']
        previous_value = previous_metrics['avg_value']
        
        # Cant find data
        if current_value is None:
            return Response({
                'value': None,
                'change': None,
                'message': 'No data available for current period'
            })
        
        if previous_value is None or previous_value == 0:
            change_percentage = None
        else:
            change_percentage = ((current_value - previous_value) / previous_value) * 100
        
        return Response({
            'value': round(current_value, 2),
            'change': round(change_percentage, 2) if change_percentage is not None else None,
            'timeframe': timeframe,
            'metric': metric_type,
            'current_period': {
                'start': current_start,
                'end': current_end
            },
            'previous_period': {
                'start': previous_start,
                'end': previous_end
            }
        })

class TopicInterestView(APIView):
    def get(self, request, timeframe):
        # TODO: Implement filtering via user company
        today = timezone.now().date()

        # We may need to change this depending on if we are using rolling months/years or calender months/years
        if timeframe == "day":
            start_date = today    
        elif timeframe == "week":
            start_date = today - timedelta(days=7)
        elif timeframe == "month":
            start_date = today - timedelta(days=30)
        elif timeframe == "quarter":
            start_date = today - timedelta(days=91)
        elif timeframe == "year":
            start_date = today - timedelta(days=365)
        else:
            return Response({'error': 'Invalid Timeframe'}, status=400)
        
        data = {}

        posts = CommunityPost.objects.filter(
            created_at__date__gte = start_date,
        ).values("topic__name").annotate(count=Count("id"))
        for item in posts:
            topic = item["topic__name"]
            data[topic] = data.get(topic, 0) + item["count"]

        appointments = Appointment.objects.filter(
            scheduled_for__date__gte = start_date,
        ).values("appointment_type").annotate(count=Count("id"))
        for item in appointments:
            topic = item["appointment_type"]
            data[topic] = data.get(topic, 0) + item["count"]

        courses = UserCourseEnrollment.objects.filter(
            enrolled_at__date__gte = start_date,
        ).values("course__category").annotate(count=Count("id"))
        for item in courses:
            topic = item["course__category"]
            data[topic] = data.get(topic, 0) + item["count"]

        chats = AIChatSession.objects.filter(
            start_time__date__gte = start_date,
        ).values("detected_topic").annotate(count=Count("id"))
        for item in chats:
            topic = item["detected_topic"]
            data[topic] = data.get(topic, 0) + item["count"]

        chartData = [
            {"name": key, "value": value}
            for key, value in data.items()
        ]

        return Response(chartData)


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
