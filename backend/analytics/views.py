from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta

from .models import (
     CommunityPost,
     AIChatSession,
     Appointment,
     UserCourseEnrollment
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