"""
Model-level ViewSets — thin CRUD wrappers around core models.

These are registered with the DRF DefaultRouter in urls.py and provide
the standard REST endpoints (list, detail, create, update, destroy).
"""

from datetime import datetime, timedelta

from django.core import signing
from django.db.models import Avg
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from analytics.models import (
    BaselineCheckIn,
    BurnoutAssessment,
    BurnoutRiskLevel,
    Company,
    Emotion,
    EndUser,
)
from analytics.serializers import (
    BaselineCheckInSerializer,
    BurnoutAssessmentSerializer,
    BurnoutRiskLevelSerializer,
    CompanySerializer,
    EmotionSerializer,
    UserSerializer,
)


class EmotionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Emotion.objects.all()
    serializer_class = EmotionSerializer


class CompanyViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Company.objects.all().order_by("name")
    serializer_class = CompanySerializer

    @action(detail=True, methods=["post"])
    def generate_token(self, request, pk=None):
        company = self.get_object()
        payload = {"company_id": company.id, "company_name": company.name}
        token = signing.dumps(payload, salt="thryvv-company-auth")
        return Response(
            {"token": token, "company_id": company.id, "company_name": company.name}
        )


class BaselineCheckInViewSet(viewsets.ModelViewSet):
    serializer_class = BaselineCheckInSerializer

    def get_queryset(self):
        return BaselineCheckIn.objects.all().order_by("-checkin_timestamp")

    def create(self, request, *args, **kwargs):
        if "user" not in request.data:
            first_user = EndUser.objects.first()
            if first_user:
                request.data["user"] = first_user.id
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        checkins = BaselineCheckIn.objects.all()
        stats = checkins.aggregate(
            avg_energy=Avg("energy_level"),
            avg_stress=Avg("stress_level"),
        )
        return Response(stats)

    @action(detail=False, methods=["get"])
    def trends(self, request):
        checkins = BaselineCheckIn.objects.all().order_by("checkin_timestamp")
        serializer = self.get_serializer(checkins, many=True)
        return Response(serializer.data)


class UserProfileViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer

    def get_queryset(self):
        return EndUser.objects.all()

    @action(detail=False, methods=["get", "patch"])
    def me(self, request):
        user = EndUser.objects.first()
        if request.method == "GET":
            serializer = self.get_serializer(user)
            return Response(serializer.data)
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(detail=True, methods=["patch"])
    def update_demographics(self, request, pk=None):
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class DailyAggregateViewSet(viewsets.ViewSet):
    @action(detail=False, methods=["get"])
    def today(self, request):
        company = Company.objects.first()
        if not company:
            return Response({"error": "No company found"}, status=404)
        today = datetime.now().date()
        return Response(
            {
                "date": today,
                "company": company.name,
                **company.get_daily_aggregate(today),
            }
        )

    @action(detail=False, methods=["get"])
    def date(self, request):
        company = Company.objects.first()
        if not company:
            return Response({"error": "No company found"}, status=404)
        date_str = request.query_params.get("date")
        if not date_str:
            return Response({"error": "Date parameter required"}, status=400)
        try:
            selected_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD"}, status=400
            )
        return Response(
            {
                "date": selected_date,
                "company": company.name,
                **company.get_daily_aggregate(selected_date),
            }
        )

    @action(detail=False, methods=["get"])
    def date_range(self, request):
        company = Company.objects.first()
        if not company:
            return Response({"error": "No company found"}, status=404)
        start_str = request.query_params.get("start")
        end_str = request.query_params.get("end")
        if not start_str or not end_str:
            return Response(
                {"error": "Start and end date parameters required"}, status=400
            )
        try:
            start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD"}, status=400
            )
        results = []
        current_date = start_date
        while current_date <= end_date:
            results.append(
                {"date": current_date, **
                    company.get_daily_aggregate(current_date)}
            )
            current_date += timedelta(days=1)
        return Response(
            {
                "company": company.name,
                "start_date": start_date,
                "end_date": end_date,
                "data": results,
            }
        )


class BurnoutRiskLevelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = BurnoutRiskLevel.objects.all()
    serializer_class = BurnoutRiskLevelSerializer


class BurnoutAssessmentViewSet(viewsets.ModelViewSet):
    serializer_class = BurnoutAssessmentSerializer

    def get_queryset(self):
        return BurnoutAssessment.objects.all().order_by("-assessment_timestamp")

    def create(self, request, *args, **kwargs):
        if "user" not in request.data:
            first_user = EndUser.objects.first()
            if first_user:
                request.data["user"] = first_user.id
        return super().create(request, *args, **kwargs)

    @action(detail=False, methods=["get"])
    def recent(self, request):
        assessments = BurnoutAssessment.objects.all().order_by(
            "-assessment_timestamp")[:10]
        serializer = self.get_serializer(assessments, many=True)
        return Response(serializer.data)
