from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.models import Token
from django.db.models import Avg
from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Count

from .models import (
     CommunityPost,
     AIChatSession,
     Appointment,
     UserCourseEnrollment,
     DailyWellnessMetric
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
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        timeframe = request.query_params.get('timeframe', 'day')
        metric_type = request.query_params.get('metric', 'engagement_score')

        # Get user's company (assumes user.company exists and is logged in)
        if not hasattr(request.user, 'company'):
            return Response(
                {'error': 'User not associated with a company'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        company = request.user.company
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
