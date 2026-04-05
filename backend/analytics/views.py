from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import AllowAny
from rest_framework.authtoken.models import Token
from django.db.models import Avg, Count, F, Q, Case, When, Value, CharField, Sum, FloatField
from django.db.models.functions import TruncDay, TruncMonth, Cast
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta
from django.core import signing
from statistics import median
import math

from .models import (
    CommunityPost,
    PostInteraction,
    AIChatSession,
    Appointment,
    UserCourseEnrollment,
    DailyWellnessMetric,
    PhysicalActivityMetric,
    BaselineCheckIn,
    BaselineCheckInEmotion,
    SentimentLog,
    Company,
    EndUser,
    Emotion,
    BurnoutRiskLevel,
    BurnoutAssessment,
    PostInteraction,
    Course,
    WaterIntakeLog,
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
        username = request.data.get("username")
        password = request.data.get("password")
        user = authenticate(username=username, password=password)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({"token": token.key, "user_id": user.pk})
        return Response({"error": "Invalid Credentials"}, status=401)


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
    active_users      -> count of distinct active EndUsers / total EndUsers
    course_completion -> % of UserCourseEnrollments with status='Completed'
    steps_count       -> Avg(PhysicalActivityMetric.steps_count)
    tracker_log_rate   -> % of active users with at least one BaselineCheckIn in the window
    avg_wellness       -> Avg computed per check-in: (energy_level * 3.5) + ((10 - stress_level) * 3.5) + 30
    avg_energy         -> Avg(BaselineCheckIn.energy_level)
    avg_sleep          -> Avg(PhysicalActivityMetric.sleep_minutes) converted to hours
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    SUPPORTED_METRICS = {
        "engagement_score",
        "overall_mood",
        "active_users",
        "tracker_log_rate",
        "avg_wellness",
        "avg_energy",
        "avg_sleep",
        "community_visitors",
        "community_engagement",
        "community_posters",
        "community_total_posts",
        "steps_count",
        "steps_log_rate",
        "total_steps",
        "avg_steps",
        "avg_calories",
        "avg_water_intake",
        "course_completion",
        "course_enrollment_rate",
        "avg_course_completion_days",
        "avg_course_progress",
    }

    # -----------------------------------------------------------------------
    # Company resolution
    # -----------------------------------------------------------------------

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass

        if hasattr(request.user, "company"):
            return request.user.company

        return None

    # -----------------------------------------------------------------------
    # Metric queries
    # -----------------------------------------------------------------------

    def _engagement_score(self, company, start: date, end: date):
        """
        Average engagement score from DailyWellnessMetric (0-100).
        """
        filters = {"date__gte": start, "date__lte": end}
        if company:
            filters["company"] = company
        result = DailyWellnessMetric.objects.filter(**filters).aggregate(
            avg=Avg("engagement_score")
        )
        return result["avg"]

    def _active_users(self, company, start: date, end: date):
        """
        % of users who are marked as active in the EndUser model vs total users
        """
        filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
        }
        if company:
            filters["user__company"] = company
            total_users = EndUser.objects.filter(company=company).count()
            active_users = EndUser.objects.filter(
                company=company, is_active=True
            ).count()
        else:
            total_users = EndUser.objects.filter().count()
            active_users = EndUser.objects.filter(is_active=True).count()

        if total_users == 0:
            return None

        return (active_users / total_users) * 100

    # -----------------------------------------------------------------------
    # Sentiment
    # -----------------------------------------------------------------------

    def _tracker_log_rate(self, company, start: date, end: date):
        """
        % of active users who submitted at least one BaselineCheckIn in the
        window.  Returns 0-100 float, or None when there are no active users.
        """
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company

        total_users = EndUser.objects.filter(**user_filters).count()
        if total_users == 0:
            return None

        checkin_filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
        }
        if company:
            checkin_filters["user__company"] = company

        logged_count = (
            BaselineCheckIn.objects.filter(**checkin_filters)
            .values("user_id")
            .distinct()
            .count()
        )
        return (logged_count / total_users) * 100

    def _avg_wellness(self, company, start, end):
        """
        Average overall wellness score computed per check-in using the
        formula already defined on BaselineCheckIn.wellness_score:
            (energy_level * 3.5) + ((10 - stress_level) * 3.5) + 30

        Expressed as a 0-100 float.
        """
        filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
            "energy_level__isnull": False,
            "stress_level__isnull": False,
        }
        if company:
            filters["user__company"] = company

        result = BaselineCheckIn.objects.filter(**filters).aggregate(
            avg_energy=Avg("energy_level"),
            avg_stress=Avg("stress_level"),
        )

        avg_e = result["avg_energy"]
        avg_s = result["avg_stress"]
        if avg_e is None or avg_s is None:
            return None

        return round((avg_e * 3.5) + ((10 - avg_s) * 3.5) + 30, 2)

    def _avg_energy(self, company, start, end):
        """
        Average energy_level (1-10) from BaselineCheckIn.
        """
        filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
            "energy_level__isnull": False,
        }
        if company:
            filters["user__company"] = company

        result = BaselineCheckIn.objects.filter(**filters).aggregate(
            avg=Avg("energy_level")
        )
        return result["avg"]

    def _avg_sleep(self, company, start, end):
        """
        Average sleep in hours, converted from PhysicalActivityMetric.sleep_minutes.
        """
        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
            "sleep_minutes__isnull": False,
        }
        if company:
            filters["user__company"] = company

        result = PhysicalActivityMetric.objects.filter(**filters).aggregate(
            avg_sleep_min=Avg("sleep_minutes")
        )
        avg_min = result["avg_sleep_min"]
        if avg_min is None:
            return None
        return round(avg_min / 60, 2)

    # -----------------------------------------------------------------------
    # Community
    # -----------------------------------------------------------------------

    def _community_visitors(self, company, start: date, end: date):
        """
        % of active users who posted or interacted (liked/commented) in the window.
        """
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        post_filters = {"created_at__date__gte": start,
                        "created_at__date__lte": end}
        interaction_filters = {
            "created_at__date__gte": start,
            "created_at__date__lte": end,
        }
        if company:
            post_filters["user__company"] = company
            interaction_filters["user__company"] = company

        poster_ids = set(
            CommunityPost.objects.filter(**post_filters)
            .values_list("user_id", flat=True)
            .distinct()
        )
        engager_ids = set(
            PostInteraction.objects.filter(**interaction_filters)
            .values_list("user_id", flat=True)
            .distinct()
        )
        visitor_count = len(poster_ids | engager_ids)

        return round((visitor_count / total_active) * 100, 2)

    def _community_engagement(self, company, start: date, end: date):
        """
        % of active users who liked or commented on a post in the window.
        """
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        interaction_filters = {
            "created_at__date__gte": start,
            "created_at__date__lte": end,
        }
        if company:
            interaction_filters["user__company"] = company

        engager_count = (
            PostInteraction.objects.filter(**interaction_filters)
            .values("user_id")
            .distinct()
            .count()
        )
        return round((engager_count / total_active) * 100, 2)

    def _community_posters(self, company, start: date, end: date):
        """
        % of active users who created at least one post in the window.
        """
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        post_filters = {"created_at__date__gte": start,
                        "created_at__date__lte": end}
        if company:
            post_filters["user__company"] = company

        poster_count = (
            CommunityPost.objects.filter(**post_filters)
            .values("user_id")
            .distinct()
            .count()
        )
        return round((poster_count / total_active) * 100, 2)

    def _community_total_posts(self, company, start: date, end: date):
        """
        Raw count of community posts created in the window.
        """
        post_filters = {"created_at__date__gte": start,
                        "created_at__date__lte": end}
        if company:
            post_filters["user__company"] = company
        return CommunityPost.objects.filter(**post_filters).count()

    # -----------------------------------------------------------------------
    # Physcial/Tracker
    # -----------------------------------------------------------------------

    def _avg_steps(self, company, start: date, end: date):
        """
        Average daily step count from PhysicalActivityMetric.
        """
        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company
        result = PhysicalActivityMetric.objects.filter(**filters).aggregate(
            avg=Avg("steps_count")
        )
        return result["avg"]

    def _steps_count(self, company, start: date, end: date):
        """
        Alias for average steps count. Maps steps_count metric to _avg_steps.
        """
        return self._avg_steps(company, start, end)

    def _overall_mood(self, company, start: date, end: date):
        """
        Average mood score from BaselineCheckIn (stress level inverted as a mood proxy: 10 - stress_level).
        Returns 0-10 scale.
        """
        filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
            "stress_level__isnull": False,
        }
        if company:
            filters["user__company"] = company

        result = BaselineCheckIn.objects.filter(**filters).aggregate(
            avg_stress=Avg("stress_level")
        )
        avg_stress = result["avg_stress"]
        if avg_stress is None:
            return None
        # Invert stress to mood: higher stress = lower mood; scale to 0-10
        return round(10 - avg_stress, 2)

    def _steps_log_rate(self, company, start: date, end: date):
        """
        % of active users who logged at least one PhysicalActivityMetric in the window.
        """
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company

        logged_count = (
            PhysicalActivityMetric.objects.filter(**filters)
            .values("user_id")
            .distinct()
            .count()
        )
        return round((logged_count / total_active) * 100, 2)

    def _total_steps(self, company, start: date, end: date):
        """
        Sum of all steps logged across all users in the window.
        """
        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company
        result = PhysicalActivityMetric.objects.filter(**filters).aggregate(
            total=Sum("steps_count")
        )
        return result["total"]

    def _avg_calories(self, company, start: date, end: date):
        """
        Average daily calories burned from PhysicalActivityMetric.
        """
        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
            "calories_burned__isnull": False,
        }
        if company:
            filters["user__company"] = company
        result = PhysicalActivityMetric.objects.filter(**filters).aggregate(
            avg=Avg("calories_burned")
        )
        return result["avg"]
    
    def _avg_water_intake(self, company, start: date, end: date):
        """
        Average daily water intake in millilitres from WaterIntakeLog.
        """
        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company
        
        daily_totals = (
            WaterIntakeLog.objects.filter(**filters)
            .values("user_id", "recorded_at__date")
            .annotate(daily_ml=Sum("amount_ml"))
        )

        values = [row["daily_ml"] for row in daily_totals if row["daily_ml"]]
        if not values:
            return None
        return round(sum(values) / len(values))

    # -----------------------------------------------------------------------
    # Course Management
    # -----------------------------------------------------------------------

    def _course_completion(self, company, start: date, end: date):
        """
        Percentage of enrollments (enrolled within the window) with status='Completed'.
        """
        filters = {
            "enrolled_at__date__gte": start,
            "enrolled_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company
        enrollments = UserCourseEnrollment.objects.filter(**filters)
        total = enrollments.count()
        if total == 0:
            return None
        completed = enrollments.filter(status="Completed").count()
        return (completed / total) * 100

    def _course_enrollment_rate(self, company, start: date, end: date):
        """
        % of users who enrolled in at least one course in the window.
        """
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        filters = {
            "enrolled_at__date__gte": start,
            "enrolled_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company

        enrolled_users = (
            UserCourseEnrollment.objects.filter(**filters)
            .values("user_id")
            .distinct()
            .count()
        )
        return round((enrolled_users / total_active) * 100, 2)

    def _course_avg_completion_days(self, company, start: date, end: date):
        """
        Average days from enrolled_at to completed_at for courses completed within the window.
        """
        filters = {
            "completed_at__date__gte": start,
            "completed_at__date__lte": end,
            "status": "Completed",
            "completed_at__isnull": False,
        }
        if company:
            filters["user__company"] = company

        enrollments = UserCourseEnrollment.objects.filter(**filters)
        if not enrollments.exists():
            return None

        total_days = sum(
            (e.completed_at.date() - e.enrolled_at.date()).days for e in enrollments
        )
        return round(total_days / enrollments.count(), 2)

    def _course_avg_progress(self, company, start: date, end: date):
        """
        Average progress_percent across all enrollments active in the window
        """
        filters = {
            "enrolled_at__date__gte": start,
            "enrolled_at__date__lte": end,
        }
        if company:
            filters["user__company"] = company

        result = UserCourseEnrollment.objects.filter(**filters).aggregate(
            avg=Avg("progress_percent")
        )
        return result["avg"]

    METRIC_DISPATCH = {
        "engagement_score": _engagement_score,
        "overall_mood": _overall_mood,
        "active_users": _active_users,
        "tracker_log_rate": _tracker_log_rate,
        "avg_wellness": _avg_wellness,
        "avg_energy": _avg_energy,
        "avg_sleep": _avg_sleep,
        "community_visitors": _community_visitors,
        "community_engagement": _community_engagement,
        "community_posters": _community_posters,
        "community_total_posts": _community_total_posts,
        "steps_count": _steps_count,
        "steps_log_rate": _steps_log_rate,
        "total_steps": _total_steps,
        "avg_steps": _avg_steps,
        "avg_calories": _avg_calories,
        "avg_water_intake": _avg_water_intake,
        "course_completion": _course_completion,
        "course_enrollment_rate": _course_enrollment_rate,
        "avg_course_completion_days": _course_avg_completion_days,
        "avg_course_progress": _course_avg_progress,
    }

    @staticmethod
    def _parse_date(value: str, param_name: str) -> date:
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(
                f"'{param_name}' must be a date in YYYY-MM-DD format, got: {value!r}"
            )

    @staticmethod
    def _comparison_period(start: date, end: date, granularity: str):
        if granularity == "week":
            prev_end = start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=6)
        elif granularity == "month":
            prev_start = start - relativedelta(months=1)
            prev_end = start - timedelta(days=1)
        elif granularity == "year":
            prev_start = start - relativedelta(years=1)
            prev_end = end - relativedelta(years=1)
        else:  # week when fallback
            prev_end = start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=6)
        return prev_start, prev_end

    def get(self, request):
        raw_start = request.query_params.get("start_date")
        raw_end = request.query_params.get("end_date")
        granularity = request.query_params.get(
            "granularity", "").strip().lower()
        metric = request.query_params.get("metric", "engagement_score").strip()

        timeframe = request.query_params.get("timeframe", "").strip().lower()

        if metric not in self.SUPPORTED_METRICS:
            return Response(
                {
                    "error": f"metric must be one of: {', '.join(sorted(self.SUPPORTED_METRICS))}"
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_start = request.query_params.get("start_date") or request.query_params.get(
            "start"
        )
        raw_end = request.query_params.get("end_date") or request.query_params.get(
            "end"
        )

        if raw_start and raw_end:
            try:
                current_start = self._parse_date(raw_start, "start_date")
            except ValueError as exc:
                return Response(
                    {"start_date": str(exc)}, status=status.HTTP_400_BAD_REQUEST
                )

            try:
                current_end = self._parse_date(raw_end, "end_date")
            except ValueError as exc:
                return Response(
                    {"end_date": str(exc)}, status=status.HTTP_400_BAD_REQUEST
                )

            if current_start > current_end:
                return Response(
                    {"error": "start_date must be on or before end_date"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if granularity not in ("day", "week", "month", "year"):
                return Response(
                    {"error": "granularity must be one of: day, week, month, year"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        else:
            if timeframe not in ("day", "week", "month", "year"):
                timeframe = "day"
            current_end = datetime.now().date()
            if timeframe == "day":
                current_start = current_end
            elif timeframe == "week":
                current_start = current_end - timedelta(days=6)
            elif timeframe == "month":
                current_start = current_end.replace(day=1)
            else:
                current_start = current_end.replace(month=1, day=1)
            granularity = timeframe

        company = self._resolve_company(request)
        prev_start, prev_end = self._comparison_period(
            current_start, current_end, granularity
        )

        query = self.METRIC_DISPATCH[metric]
        current_value = query(self, company, current_start, current_end)
        previous_value = query(self, company, prev_start, prev_end)

        base = {
            "granularity": granularity,
            "metric": metric,
            "current_period": {"start": current_start, "end": current_end},
            "previous_period": {"start": prev_start, "end": prev_end},
        }

        if current_value is None:
            return Response(
                {
                    **base,
                    "value": None,
                    "change": None,
                    "message": "No data available for the selected period",
                }
            )

        if previous_value is None or previous_value == 0:
            change_pct = None
        else:
            change_pct = round(
                ((current_value - previous_value) / previous_value) * 100, 2
            )

        return Response(
            {
                **base,
                "value": round(current_value, 2),
                "change": change_pct,
            }
        )


class BurnoutRiskSummaryView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass

        if hasattr(request, "user") and hasattr(request.user, "company"):
            return request.user.company

        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        raw_start = request.query_params.get("start_date") or request.query_params.get(
            "start"
        )
        raw_end = request.query_params.get("end_date") or request.query_params.get(
            "end"
        )
        granularity = (
            (request.query_params.get("granularity") or "month").strip().lower()
        )

        if not raw_start or not raw_end:
            return Response(
                {"error": "start_date and end_date are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granularity not in ("week", "month", "year"):
            return Response(
                {"error": "granularity must be one of: week, month, year"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, "start_date")
            end_date = self._parse_date(raw_end, "end_date")
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {"error": "start_date must be on or before end_date"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        filters = {
            "assessed_at__date__gte": start_date,
            "assessed_at__date__lte": end_date,
        }
        if company:
            filters["user__company"] = company

        period_field = TruncMonth if granularity == "year" else TruncDay

        rows = (
            BurnoutAssessment.objects.filter(**filters)
            .annotate(period=period_field("assessed_at"))
            .values("period", "risk_level__name")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        def normalize_period(value):
            if hasattr(value, "date"):
                return value.date()
            return value

        def label_for_period(period_date):
            if granularity == "year":
                return period_date.strftime("%b")
            if granularity == "week":
                return period_date.strftime("%a")
            return period_date.strftime("%d %b")

        def build_periods():
            periods = []
            if granularity == "year":
                cursor = start_date.replace(day=1)
                stop = end_date.replace(day=1)
                while cursor <= stop:
                    periods.append(cursor)
                    cursor = (cursor + relativedelta(months=1)).replace(day=1)
                return periods

            cursor = start_date
            while cursor <= end_date:
                periods.append(cursor)
                cursor = cursor + timedelta(days=1)
            return periods

        periods = build_periods()
        period_buckets = {
            period: {"low": 0, "moderate": 0, "high": 0} for period in periods
        }

        for row in rows:
            period_key = normalize_period(row["period"])
            if period_key not in period_buckets:
                continue

            risk_name = (row["risk_level__name"] or "").lower()
            if risk_name == "medium":
                risk_name = "moderate"
            if risk_name not in ("low", "moderate", "high"):
                risk_name = "moderate"

            period_buckets[period_key][risk_name] += row["total"]

        chart_data = []
        for period in periods:
            values = period_buckets[period]
            total = values["low"] + values["moderate"] + values["high"]
            denominator = total if total > 0 else 1
            chart_data.append(
                {
                    "month": label_for_period(period),
                    "low": round((values["low"] / denominator) * 100),
                    "moderate": round((values["moderate"] / denominator) * 100),
                    "high": round((values["high"] / denominator) * 100),
                }
            )

        def compute_segment(key, label):
            latest = chart_data[-1][key] if chart_data else 0
            previous = chart_data[-2][key] if len(chart_data) > 1 else latest
            delta = latest - previous
            return {
                "key": key,
                "label": label,
                "value": latest,
                "dir": "up" if delta > 0 else ("down" if delta < 0 else "flat"),
                "change": f"{'+' if delta >= 0 else '-'}{abs(delta)}%",
            }

        segments = [
            compute_segment("low", "Low"),
            compute_segment("moderate", "Moderate"),
            compute_segment("high", "High"),
        ]

        peak_high = max((item["high"] for item in chart_data), default=0)
        alert_text = "High-risk segment spiked above 40%" if peak_high > 40 else None

        return Response(
            {
                "chart_data": chart_data,
                "segments": segments,
                "alert_text": alert_text,
            }
        )


class ParticipationTrendsView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass

        if hasattr(request, "user") and hasattr(request.user, "company"):
            return request.user.company

        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        raw_start = request.query_params.get("start_date") or request.query_params.get(
            "start"
        )
        raw_end = request.query_params.get("end_date") or request.query_params.get(
            "end"
        )
        granularity = (
            (request.query_params.get("granularity") or "month").strip().lower()
        )

        if not raw_start or not raw_end:
            return Response(
                {"error": "start_date and end_date are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granularity not in ("week", "month", "year"):
            return Response(
                {"error": "granularity must be one of: week, month, year"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, "start_date")
            end_date = self._parse_date(raw_end, "end_date")
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {"error": "start_date must be on or before end_date"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        checkin_filters = {
            "checkin_timestamp__date__gte": start_date,
            "checkin_timestamp__date__lte": end_date,
        }
        post_filters = {
            "created_at__date__gte": start_date,
            "created_at__date__lte": end_date,
        }
        mood_filters = {
            "logged_at__date__gte": start_date,
            "logged_at__date__lte": end_date,
        }
        if company:
            checkin_filters["user__company"] = company
            post_filters["user__company"] = company
            mood_filters["user__company"] = company

        period_field = TruncMonth if granularity == "year" else TruncDay

        checkins = (
            BaselineCheckIn.objects.filter(**checkin_filters)
            .annotate(period=period_field("checkin_timestamp"))
            .values("period")
            .annotate(total=Count("id"))
            .order_by("period")
        )
        posts = (
            CommunityPost.objects.filter(**post_filters)
            .annotate(period=period_field("created_at"))
            .values("period")
            .annotate(total=Count("id"))
            .order_by("period")
        )
        moods = (
            SentimentLog.objects.filter(**mood_filters)
            .annotate(period=period_field("logged_at"))
            .values("period")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        def normalize_period(value):
            if hasattr(value, "date"):
                return value.date()
            return value

        def label_for_period(period_date):
            if granularity == "year":
                return period_date.strftime("%b")
            if granularity == "week":
                return period_date.strftime("%a")
            return period_date.strftime("%d %b")

        def build_periods():
            periods = []
            if granularity == "year":
                cursor = start_date.replace(day=1)
                stop = end_date.replace(day=1)
                while cursor <= stop:
                    periods.append(cursor)
                    cursor = (cursor + relativedelta(months=1)).replace(day=1)
                return periods

            cursor = start_date
            while cursor <= end_date:
                periods.append(cursor)
                cursor = cursor + timedelta(days=1)
            return periods

        periods = build_periods()
        buckets = {
            period: {
                "habitCheckins": 0,
                "communityPosts": 0,
                "moodCheckins": 0,
            }
            for period in periods
        }

        for row in checkins:
            period = normalize_period(row["period"])
            if period in buckets:
                buckets[period]["habitCheckins"] = row["total"]

        for row in posts:
            period = normalize_period(row["period"])
            if period in buckets:
                buckets[period]["communityPosts"] = row["total"]

        for row in moods:
            period = normalize_period(row["period"])
            if period in buckets:
                buckets[period]["moodCheckins"] = row["total"]

        raw_chart = []
        for period in periods:
            values = buckets[period]
            raw_chart.append(
                {
                    "month": label_for_period(period),
                    **values,
                }
            )

        max_habit = max((item["habitCheckins"]
                        for item in raw_chart), default=0)
        max_posts = max((item["communityPosts"]
                        for item in raw_chart), default=0)
        max_mood = max((item["moodCheckins"] for item in raw_chart), default=0)

        def to_percent(value, max_value):
            if max_value <= 0:
                return 0
            return round((value / max_value) * 100)

        chart_data = [
            {
                "month": item["month"],
                "habitCheckins": to_percent(item["habitCheckins"], max_habit),
                "communityPosts": to_percent(item["communityPosts"], max_posts),
                "moodCheckins": to_percent(item["moodCheckins"], max_mood),
            }
            for item in raw_chart
        ]

        def compute_segment(key, label):
            latest = chart_data[-1][key] if chart_data else 0
            previous = chart_data[-2][key] if len(chart_data) > 1 else latest
            delta = latest - previous
            base = previous if previous != 0 else 1
            pct = round(abs((delta / base) * 100))
            return {
                "key": key,
                "label": label,
                "value": latest,
                "dir": "up" if delta > 0 else ("down" if delta < 0 else "flat"),
                "change": f"{'+' if delta >= 0 else '-'}{pct}%",
            }

        segments = [
            compute_segment("habitCheckins", "Habit Check-ins"),
            compute_segment("communityPosts", "Community Posts"),
            compute_segment("moodCheckins", "Mood Check-ins"),
        ]

        lowest = min(
            (
                (
                    row["month"],
                    row["habitCheckins"] +
                    row["communityPosts"] + row["moodCheckins"],
                )
                for row in chart_data
            ),
            default=None,
            key=lambda x: x[1],
        )
        alert_text = f"Engagement dipped in {lowest[0]}" if lowest else None

        return Response(
            {
                "chart_data": chart_data,
                "segments": segments,
                "alert_text": alert_text,
            }
        )


class TopicInterestView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    def get(self, request):
        start_date = request.GET.get("start")
        end_date = request.GET.get("end")

        if not start_date or not end_date:
            return Response({"error": "start or end of timeframe required"}, status=400)

        company = self._resolve_company(request)

        data = {}

        posts = (
            CommunityPost.objects.filter(
                created_at__date__gte=start_date,
                created_at__date__lt=end_date,
                user__company=company,
            )
            .values("topic__name")
            .annotate(count=Count("id"))
        )
        for item in posts:
            topic = item["topic__name"]
            data[topic] = data.get(topic, 0) + item["count"]

        appointments = (
            Appointment.objects.filter(
                scheduled_for__date__gte=start_date,
                scheduled_for__date__lt=end_date,
                user__company=company,
            )
            .values("appointment_type")
            .annotate(count=Count("id"))
        )
        for item in appointments:
            topic = item["appointment_type"]
            data[topic] = data.get(topic, 0) + item["count"]

        courses = (
            UserCourseEnrollment.objects.filter(
                enrolled_at__date__gte=start_date,
                enrolled_at__date__lt=end_date,
                user__company=company,
            )
            .values("course__category")
            .annotate(count=Count("id"))
        )
        for item in courses:
            topic = item["course__category"]
            data[topic] = data.get(topic, 0) + item["count"]

        chats = (
            AIChatSession.objects.filter(
                start_time__date__gte=start_date,
                start_time__date__lt=end_date,
                user__company=company,
            )
            .values("detected_topic")
            .annotate(count=Count("id"))
        )
        for item in chats:
            topic = item["detected_topic"]
            data[topic] = data.get(topic, 0) + item["count"]

        return Response([{"name": k, "value": v} for k, v in data.items()])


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
        assessments = BurnoutAssessment.objects.all().order_by("-assessment_timestamp")[
            :10
        ]
        serializer = self.get_serializer(assessments, many=True)
        return Response(serializer.data)


class SentimentTrendsView(APIView):
    """
    GET /api/sentiment-trends/

    Returns time-series averages for energy, sleep quality, and wellness
    scores across the platform, grouped by the selected granularity.

    Anonymity threshold: periods with fewer than 20 entries are suppressed
    (values returned as null) to prevent personal identification.

    Query parameters
    ----------------
    start_date  : YYYY-MM-DD  (required)
    end_date    : YYYY-MM-DD  (required)
    granularity : week | month | year  (required)
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    ANONYMITY_THRESHOLD = 20

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        raw_start = request.query_params.get(
            'start_date') or request.query_params.get('start')
        raw_end = request.query_params.get(
            'end_date') or request.query_params.get('end')
        granularity = (request.query_params.get(
            'granularity') or 'month').strip().lower()

        if not raw_start or not raw_end:
            return Response(
                {'error': 'start_date and end_date are required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granularity not in ('week', 'month', 'year'):
            return Response(
                {'error': 'granularity must be one of: week, month, year'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, 'start_date')
            end_date = self._parse_date(raw_end, 'end_date')
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {'error': 'start_date must be on or before end_date'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        # --- Build period buckets (same pattern as BurnoutRiskSummaryView) ---
        period_field = TruncMonth if granularity == 'year' else TruncDay

        def label_for_period(period_date):
            if granularity == 'year':
                return period_date.strftime('%b')
            if granularity == 'week':
                return period_date.strftime('%a')
            return period_date.strftime('%d %b')

        def build_periods():
            periods = []
            if granularity == 'year':
                cursor = start_date.replace(day=1)
                stop = end_date.replace(day=1)
                while cursor <= stop:
                    periods.append(cursor)
                    cursor = (cursor + relativedelta(months=1)).replace(day=1)
                return periods
            cursor = start_date
            while cursor <= end_date:
                periods.append(cursor)
                cursor = cursor + timedelta(days=1)
            return periods

        periods = build_periods()

        # --- Query: energy & wellness from BaselineCheckIn ---
        checkin_filters = {
            'checkin_timestamp__date__gte': start_date,
            'checkin_timestamp__date__lte': end_date,
        }
        if company:
            checkin_filters['user__company'] = company

        checkin_rows = (
            BaselineCheckIn.objects.filter(**checkin_filters)
            .annotate(period=period_field('checkin_timestamp'))
            .values('period')
            .annotate(
                avg_energy=Avg('energy_level'),
                avg_stress=Avg('stress_level'),
                entry_count=Count('id'),
            )
            .order_by('period')
        )

        # --- Query: sleep from PhysicalActivityMetric ---
        sleep_filters = {
            'recorded_at__date__gte': start_date,
            'recorded_at__date__lte': end_date,
            'sleep_minutes__isnull': False,
        }
        if company:
            sleep_filters['user__company'] = company

        sleep_rows = (
            PhysicalActivityMetric.objects.filter(**sleep_filters)
            .annotate(period=period_field('recorded_at'))
            .values('period')
            .annotate(
                avg_sleep=Avg('sleep_minutes'),
                entry_count=Count('id'),
            )
            .order_by('period')
        )

        def normalize_period(value):
            if hasattr(value, 'date'):
                return value.date()
            return value

        # Index query results by period
        checkin_by_period = {}
        for row in checkin_rows:
            checkin_by_period[normalize_period(row['period'])] = row

        sleep_by_period = {}
        for row in sleep_rows:
            sleep_by_period[normalize_period(row['period'])] = row

        # --- Build chart data with anonymity threshold ---
        chart_data = []
        for period in periods:
            ci = checkin_by_period.get(period)
            sl = sleep_by_period.get(period)

            # Energy: 1-10 → normalised to 0-100
            energy = None
            if ci and ci['entry_count'] >= self.ANONYMITY_THRESHOLD and ci['avg_energy'] is not None:
                energy = round((ci['avg_energy'] / 10) * 100, 1)

            # Wellness: formula yields 30-100 → pass as-is (already 0-100 scale)
            wellness = None
            if ci and ci['entry_count'] >= self.ANONYMITY_THRESHOLD and ci['avg_energy'] is not None and ci['avg_stress'] is not None:
                raw_wellness = (ci['avg_energy'] * 3.5) + \
                    ((10 - ci['avg_stress']) * 3.5) + 30
                wellness = round(raw_wellness, 1)

            # Sleep: minutes → percentage of 8-hour target, capped at 100
            sleep = None
            if sl and sl['entry_count'] >= self.ANONYMITY_THRESHOLD and sl['avg_sleep'] is not None:
                sleep = round(min((sl['avg_sleep'] / 480) * 100, 100), 1)

            chart_data.append({
                'label': label_for_period(period),
                'energy': energy,
                'sleepQuality': sleep,
                'wellness': wellness,
            })

        # --- Compute legend segments ---
        def compute_segment(key, display_label):
            values = [pt[key] for pt in chart_data if pt[key] is not None]
            latest = values[-1] if values else 0
            previous = values[-2] if len(values) > 1 else latest
            delta = round(latest - previous, 1) if latest and previous else 0
            return {
                'key': key,
                'label': display_label,
                'value': latest,
                'dir': 'up' if delta > 0 else ('down' if delta < 0 else 'flat'),
                'change': f"{'+' if delta >= 0 else ''}{delta}%",
            }

        segments = [
            compute_segment('energy', 'Energy Level'),
            compute_segment('sleepQuality', 'Sleep Quality'),
            compute_segment('wellness', 'Wellness Score'),
        ]

        # Anonymity notice when data is suppressed
        suppressed = sum(
            1 for pt in chart_data
            if pt['energy'] is None and pt['sleepQuality'] is None and pt['wellness'] is None
        )
        alert_text = None
        if suppressed > 0:
            alert_text = f'{suppressed} period(s) hidden — fewer than {self.ANONYMITY_THRESHOLD} entries'

        return Response({
            'chart_data': chart_data,
            'segments': segments,
            'alert_text': alert_text,
        })


class MoodProportionsView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    ANONYMITY_THRESHOLD = 20

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    def _parse_date(self, value):
        return datetime.strptime(value, "%Y-%m-%d").date()

    def get(self, request):
        raw_start = request.query_params.get("start_date") or request.query_params.get(
            "start"
        )
        raw_end = request.query_params.get("end_date") or request.query_params.get(
            "end"
        )
        granularity = (request.query_params.get(
            "granularity") or "month").lower()

        if not raw_start or not raw_end:
            return Response({"error": "start_date and end_date are required"}, status=400)

        start_date = self._parse_date(raw_start)
        end_date = self._parse_date(raw_end)

        company = self._resolve_company(request)

        qs = BaselineCheckInEmotion.objects.filter(
            checkin__checkin_timestamp__date__gte=start_date,
            checkin__checkin_timestamp__date__lte=end_date
        )

        if company:
            qs = qs.filter(checkin__user__company=company)

        period_field = TruncMonth if granularity == 'year' else TruncDay

        rows = (
            qs.annotate(
                period=period_field("checkin__checkin_timestamp"),
                category=F("emotion__category")
            )
            .values("period", "category")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        def normalize(p):
            return p.date() if hasattr(p, "date") else p

        periods = []
        cursor = start_date

        if granularity == "year":
            cursor = start_date.replace(day=1)
            end_cursor = end_date.replace(day=1)

            while cursor <= end_cursor:
                periods.append(cursor)
                cursor = (cursor + timedelta(days=32)).replace(day=1)
        else:
            while cursor <= end_date:
                periods.append(cursor)
                cursor += timedelta(days=1)

        buckets = {
            p: {"low": 0, "moderate": 0, "high": 0}
            for p in periods
        }

        CATEGORY_MAP = {
            "positive": "low",
            "neutral": "moderate",
            "negative": "high",
        }

        for r in rows:
            period = normalize(r["period"])
            category = r["category"]

            if period not in buckets:
                continue
        
            segment = CATEGORY_MAP.get(category)
            if not segment:
                continue
            
            buckets[period][segment] += r["total"]

        chart_data = []
        hidden_periods = 0

        for p in periods:
            values = buckets[p]
            total_entries = sum(values.values())

            if total_entries < self.ANONYMITY_THRESHOLD:
                hidden_periods += 1
                chart_data.append({
                    "month": p.strftime("%b %Y" if granularity == "year" else "%d %b"),
                    "low": 0,
                    "moderate": 0,
                    "high": 0,
                    "sort_key": p
                })
            else:
                chart_data.append({
                    "month": p.strftime("%b %Y" if granularity == "year" else "%d %b"),
                    "low": round(values["low"] / total_entries * 100),
                    "moderate": round(values["moderate"] / total_entries * 100),
                    "high": round(values["high"] / total_entries * 100),
                    "sort_key": p
                })

        chart_data.sort(key=lambda x: x["sort_key"])

        for item in chart_data:
            item.pop("sort_key")

        alert_text = f'{hidden_periods} period(s) hidden - fewer than 20 entries' if hidden_periods > 0 else None

        return Response({
            "chart_data": chart_data,
            "segments": [
                {"key": "low", "label": "Positive", "value": 0},
                {"key": "moderate", "label": "Neutral", "value": 0},
                {"key": "high", "label": "Negative", "value": 0},
            ],
            "alert_text": alert_text
        })

class CommunityTrendsView(APIView):
    """
    GET /api/community-trends/

    Returns time-series counts for views, comments/likes, and posts
    across the platform community, grouped by the selected granularity.

    Anonymity threshold: periods with fewer than 20 total interactions
    are suppressed (values returned as null).

    Query parameters
    ----------------
    start_date  : YYYY-MM-DD  (required)
    end_date    : YYYY-MM-DD  (required)
    granularity : week | month | year  (required)
    """

    authentication_classes = []
    permission_classes = [AllowAny]

    ANONYMITY_THRESHOLD = 20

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
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        raw_start = request.query_params.get('start_date') or request.query_params.get('start')
        raw_end = request.query_params.get('end_date') or request.query_params.get('end')
        granularity = (request.query_params.get('granularity') or 'month').strip().lower()

        if not raw_start or not raw_end:
            return Response(
                {'error': 'start_date and end_date are required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granularity not in ('week', 'month', 'year'):
            return Response(
                {'error': 'granularity must be one of: week, month, year'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, 'start_date')
            end_date = self._parse_date(raw_end, 'end_date')
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {'error': 'start_date must be on or before end_date'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        # --- Build period buckets ---
        period_field = TruncMonth if granularity == 'year' else TruncDay

        def label_for_period(period_date):
            if granularity == 'year':
                return period_date.strftime('%b')
            if granularity == 'week':
                return period_date.strftime('%a')
            return period_date.strftime('%d %b')

        def build_periods():
            periods = []
            if granularity == 'year':
                cursor = start_date.replace(day=1)
                stop = end_date.replace(day=1)
                while cursor <= stop:
                    periods.append(cursor)
                    cursor = (cursor + relativedelta(months=1)).replace(day=1)
                return periods
            cursor = start_date
            while cursor <= end_date:
                periods.append(cursor)
                cursor = cursor + timedelta(days=1)
            return periods

        periods = build_periods()

        # --- Query: posts ---
        post_filters = {
            'created_at__date__gte': start_date,
            'created_at__date__lte': end_date,
        }
        if company:
            post_filters['user__company'] = company

        post_rows = (
            CommunityPost.objects.filter(**post_filters)
            .annotate(period=period_field('created_at'))
            .values('period')
            .annotate(total=Count('id'))
            .order_by('period')
        )

        # --- Query: interactions (views vs comments/likes) ---
        interaction_filters = {
            'created_at__date__gte': start_date,
            'created_at__date__lte': end_date,
        }
        if company:
            interaction_filters['user__company'] = company

        interaction_rows = (
            PostInteraction.objects.filter(**interaction_filters)
            .annotate(period=period_field('created_at'))
            .values('period', 'interaction_type')
            .annotate(total=Count('id'))
            .order_by('period')
        )

        def normalize_period(value):
            if hasattr(value, 'date'):
                return value.date()
            return value

        # Index results by period
        posts_by_period = {}
        for row in post_rows:
            posts_by_period[normalize_period(row['period'])] = row['total']

        views_by_period = {}
        engagements_by_period = {}
        for row in interaction_rows:
            p = normalize_period(row['period'])
            itype = (row['interaction_type'] or '').lower()
            if itype == 'view':
                views_by_period[p] = views_by_period.get(p, 0) + row['total']
            else:
                engagements_by_period[p] = engagements_by_period.get(p, 0) + row['total']

        # --- Build raw counts and find max for normalisation ---
        raw_data = []
        for period in periods:
            posts_count = posts_by_period.get(period, 0)
            views_count = views_by_period.get(period, 0)
            engagements_count = engagements_by_period.get(period, 0)
            total_entries = posts_count + views_count + engagements_count

            raw_data.append({
                'label': label_for_period(period),
                'posts': posts_count,
                'views': views_count,
                'commentsLikes': engagements_count,
                'totalEntries': total_entries,
            })

        max_views = max((d['views'] for d in raw_data), default=0)
        max_engagements = max((d['commentsLikes'] for d in raw_data), default=0)
        max_posts = max((d['posts'] for d in raw_data), default=0)

        def to_percent(value, max_value):
            if max_value <= 0:
                return 0
            return round((value / max_value) * 100)

        # --- Normalise to percentages with anonymity threshold ---
        chart_data = []
        for d in raw_data:
            if d['totalEntries'] < self.ANONYMITY_THRESHOLD:
                chart_data.append({
                    'label': d['label'],
                    'views': None,
                    'commentsLikes': None,
                    'posts': None,
                })
            else:
                chart_data.append({
                    'label': d['label'],
                    'views': to_percent(d['views'], max_views),
                    'commentsLikes': to_percent(d['commentsLikes'], max_engagements),
                    'posts': to_percent(d['posts'], max_posts),
                })

        def compute_segment(key, display_label):
            values = [pt[key] for pt in chart_data if pt[key] is not None]
            latest = values[-1] if values else 0
            previous = values[-2] if len(values) > 1 else latest
            delta = latest - previous
            return {
                'key': key,
                'label': display_label,
                'value': latest,
                'dir': 'up' if delta > 0 else ('down' if delta < 0 else 'flat'),
                'change': f"{'+' if delta >= 0 else ''}{delta}%",
            }

        segments = [
            compute_segment('views', 'Views'),
            compute_segment('commentsLikes', 'Comments / Likes'),
            compute_segment('posts', 'Posts'),
        ]

        suppressed = sum(
            1 for pt in chart_data
            if pt['views'] is None and pt['commentsLikes'] is None and pt['posts'] is None
        )
        alert_text = None
        if suppressed > 0:
            alert_text = f'{suppressed} period(s) hidden — fewer than {self.ANONYMITY_THRESHOLD} entries'

        return Response({
            'chart_data': chart_data,
            'segments': segments,
            'alert_text': alert_text,
        })


class CommunityPostTrendsView(APIView):
    """
    GET /api/community-post-trends/

    Returns time-series raw post counts (not normalized) for the community,
    grouped by the selected granularity. Perfect for a focused "Total Posts"
    chart with dynamic y-axis scaling.

    Query parameters
    ----------------
    start_date  : YYYY-MM-DD  (required)
    end_date    : YYYY-MM-DD  (required)
    granularity : week | month | year  (required)
    """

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
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        raw_start = request.query_params.get('start_date') or request.query_params.get('start')
        raw_end = request.query_params.get('end_date') or request.query_params.get('end')
        granularity = (request.query_params.get('granularity') or 'month').strip().lower()

        if not raw_start or not raw_end:
            return Response(
                {'error': 'start_date and end_date are required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if granularity not in ('week', 'month', 'year'):
            return Response(
                {'error': 'granularity must be one of: week, month, year'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, 'start_date')
            end_date = self._parse_date(raw_end, 'end_date')
        except ValueError as exc:
            return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {'error': 'start_date must be on or before end_date'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        # --- Build period buckets ---
        period_field = TruncMonth if granularity == 'year' else TruncDay

        def label_for_period(period_date):
            if granularity == 'year':
                return period_date.strftime('%b')
            if granularity == 'week':
                return period_date.strftime('%a')
            return period_date.strftime('%d %b')

        def build_periods():
            periods = []
            if granularity == 'year':
                cursor = start_date.replace(day=1)
                stop = end_date.replace(day=1)
                while cursor <= stop:
                    periods.append(cursor)
                    cursor = (cursor + relativedelta(months=1)).replace(day=1)
                return periods
            cursor = start_date
            while cursor <= end_date:
                periods.append(cursor)
                cursor = cursor + timedelta(days=1)
            return periods

        periods = build_periods()

        # --- Query: posts (raw counts, no normalization) ---
        post_filters = {
            'created_at__date__gte': start_date,
            'created_at__date__lte': end_date,
        }
        if company:
            post_filters['user__company'] = company

        post_rows = (
            CommunityPost.objects.filter(**post_filters)
            .annotate(period=period_field('created_at'))
            .values('period')
            .annotate(total=Count('id'))
            .order_by('period')
        )

        def normalize_period(value):
            if hasattr(value, 'date'):
                return value.date()
            return value

        # Index results by period
        posts_by_period = {}
        for row in post_rows:
            posts_by_period[normalize_period(row['period'])] = row['total']

        # --- Build chart data with raw post counts ---
        chart_data = []
        for period in periods:
            posts_count = posts_by_period.get(period, 0)
            chart_data.append({
                'label': label_for_period(period),
                'posts': posts_count,
            })

        # --- Compute segment for latest trend ---
        values = [pt['posts'] for pt in chart_data if pt['posts'] is not None]
        latest = values[-1] if values else 0
        previous = values[-2] if len(values) > 1 else latest
        delta = latest - previous

        segments = [
            {
                'key': 'posts',
                'label': 'Total Posts',
                'value': latest,
                'dir': 'up' if delta > 0 else ('down' if delta < 0 else 'flat'),
                'change': f"{'+' if delta >= 0 else ''}{delta}",
            }
        ]

        return Response({
            'chart_data': chart_data,
            'segments': segments,
            'alert_text': None,
        })


class SentimentDistributionView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    @staticmethod
    def _build_bins(values, edges, labels):
        counts = [0 for _ in labels]
        for value in values:
            for i in range(len(edges) - 1):
                lo = edges[i]
                hi = edges[i + 1]
                is_last = i == len(edges) - 2
                if (value >= lo and value < hi) or (is_last and value == hi):
                    counts[i] += 1
                    break
        return [
            {
                "bin": labels[i],
                "count": counts[i],
                "rangeStart": edges[i],
            }
            for i in range(len(labels))
        ]

    @staticmethod
    def _build_metric(key, label, unit, color, values, edges, labels, goal_threshold=None, goal_label=None):
        safe_values = sorted(values)
        return {
            "key": key,
            "label": label,
            "unit": unit,
            "color": color,
            "mean": round(sum(safe_values) / len(safe_values), 1) if safe_values else 0,
            "median": round(float(median(safe_values)), 1) if safe_values else 0,
            "goalThreshold": goal_threshold,
            "goalLabel": goal_label,
            "alertText": None,
            "data": SentimentDistributionView._build_bins(safe_values, edges, labels),
        }

    def get(self, request):
        raw_start = request.query_params.get("start_date") or request.query_params.get("start")
        raw_end = request.query_params.get("end_date") or request.query_params.get("end")

        if not raw_start or not raw_end:
            return Response(
                {"error": "start_date and end_date are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, "start_date")
            end_date = self._parse_date(raw_end, "end_date")
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {"error": "start_date must be on or before end_date"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        checkin_filters = {
            "checkin_timestamp__date__gte": start_date,
            "checkin_timestamp__date__lte": end_date,
        }
        if company:
            checkin_filters["user__company"] = company

        physical_filters = {
            "recorded_at__date__gte": start_date,
            "recorded_at__date__lte": end_date,
        }
        if company:
            physical_filters["user__company"] = company

        sentiment_filters = {
            "logged_at__date__gte": start_date,
            "logged_at__date__lte": end_date,
            "sentiment_score__isnull": False,
        }
        if company:
            sentiment_filters["user__company"] = company

        energy_values = [
            round((v / 10) * 100, 1)
            for v in BaselineCheckIn.objects.filter(**checkin_filters)
            .exclude(energy_level__isnull=True)
            .values_list("energy_level", flat=True)
        ]

        sleep_values = [
            round(min((v / 480) * 100, 100), 1)
            for v in PhysicalActivityMetric.objects.filter(**physical_filters)
            .exclude(sleep_minutes__isnull=True)
            .values_list("sleep_minutes", flat=True)
        ]

        mood_values = [
            round((float(v) + 1) * 50, 1)
            for v in SentimentLog.objects.filter(**sentiment_filters).values_list(
                "sentiment_score", flat=True
            )
        ]

        percentage_edges = [0, 20, 40, 60, 80, 100]
        percentage_labels = ["0-20", "20-40", "40-60", "60-80", "80-100"]

        return Response(
            [
                self._build_metric(
                    "sleepQuality",
                    "Sleep Quality",
                    "%",
                    "#8A86E1",
                    sleep_values,
                    percentage_edges,
                    percentage_labels,
                    75,
                    "meet sleep quality target",
                ),
                self._build_metric(
                    "mood",
                    "Mood",
                    "%",
                    "#E65889",
                    mood_values,
                    percentage_edges,
                    percentage_labels,
                    60,
                    "meet mood baseline",
                ),
                self._build_metric(
                    "energy",
                    "Energy",
                    "%",
                    "#79E0C8",
                    energy_values,
                    percentage_edges,
                    percentage_labels,
                    70,
                    "meet energy baseline",
                ),
            ]
        )


class PhysicalDistributionView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    @staticmethod
    def _build_bins(values, edges, labels):
        counts = [0 for _ in labels]
        for value in values:
            for i in range(len(edges) - 1):
                lo = edges[i]
                hi = edges[i + 1]
                is_last = i == len(edges) - 2
                if (value >= lo and value < hi) or (is_last and value == hi):
                    counts[i] += 1
                    break
        return [
            {
                "bin": labels[i],
                "count": counts[i],
                "rangeStart": edges[i],
            }
            for i in range(len(labels))
        ]

    @staticmethod
    def _build_dynamic_calorie_bins(values):
        """Build dataset-aware calorie bins so high-value datasets stay readable."""
        bucket_count = 8
        if not values:
            edges = [0, 100, 200, 300, 400, 500, 600, 700, 800]
            labels = [
                "0-100",
                "100-200",
                "200-300",
                "300-400",
                "400-500",
                "500-600",
                "600-700",
                "700+",
            ]
            return edges, labels

        max_value = max(values)
        upper_bound = max(max_value, 700)

        # Round bucket step to the nearest 50 for cleaner axis labels.
        step = max(50, (upper_bound + bucket_count - 1) // bucket_count)
        step = ((step + 49) // 50) * 50

        edges = [i * step for i in range(bucket_count + 1)]
        labels = []
        for i in range(bucket_count):
            if i == bucket_count - 1:
                labels.append(f"{edges[i]}+")
            else:
                labels.append(f"{edges[i]}-{edges[i + 1]}")

        return edges, labels

    @staticmethod
    def _build_metric(
        key,
        label,
        unit,
        color,
        values,
        edges,
        labels,
        goal_threshold=None,
        goal_label=None,
        alert_text=None,
    ):
        safe_values = sorted(values)
        return {
            "key": key,
            "label": label,
            "unit": unit,
            "color": color,
            "mean": round(sum(safe_values) / len(safe_values), 1) if safe_values else 0,
            "median": round(float(median(safe_values)), 1) if safe_values else 0,
            "goalThreshold": goal_threshold,
            "goalLabel": goal_label,
            "alertText": alert_text,
            "data": PhysicalDistributionView._build_bins(safe_values, edges, labels),
        }

    def get(self, request):
        raw_start = request.query_params.get("start_date") or request.query_params.get("start")
        raw_end = request.query_params.get("end_date") or request.query_params.get("end")

        if not raw_start or not raw_end:
            return Response(
                {"error": "start_date and end_date are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = self._parse_date(raw_start, "start_date")
            end_date = self._parse_date(raw_end, "end_date")
        except ValueError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if start_date > end_date:
            return Response(
                {"error": "start_date must be on or before end_date"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        company = self._resolve_company(request)

        physical_filters = {
            "recorded_at__date__gte": start_date,
            "recorded_at__date__lte": end_date,
        }
        if company:
            physical_filters["user__company"] = company

        qs = PhysicalActivityMetric.objects.filter(**physical_filters)

        steps_values = [
            int(v) for v in qs.exclude(steps_count__isnull=True).values_list("steps_count", flat=True)
        ]
        bpm_values = [
            int(v)
            for v in qs.exclude(heart_rate_bpm__isnull=True).values_list("heart_rate_bpm", flat=True)
        ]
        calories_values = [
            int(v)
            for v in qs.exclude(calories_burned__isnull=True).values_list("calories_burned", flat=True)
        ]
        calorie_edges, calorie_labels = self._build_dynamic_calorie_bins(calories_values)

        # Water intake: aggregate multiple daily entries into per-user-day totals.
        water_filters = {
            "recorded_at__date__gte": start_date,
            "recorded_at__date__lte": end_date,
        }
        if company:
            water_filters["user__company"] = company

        water_daily_totals = (
            WaterIntakeLog.objects.filter(**water_filters)
            .values("user_id", "recorded_at__date")
            .annotate(daily_ml=Sum("amount_ml"))
        )
        water_values = [int(row["daily_ml"]) for row in water_daily_totals if row["daily_ml"]]

        return Response(
            [
                self._build_metric(
                    "steps",
                    "Steps",
                    "steps",
                    "#478776",
                    steps_values,
                    [0, 2000, 4000, 6000, 8000, 10000, 12000, 14000],
                    [
                        "0-2k",
                        "2k-4k",
                        "4k-6k",
                        "6k-8k",
                        "8k-10k",
                        "10k-12k",
                        "12k-14k",
                    ],
                    8000,
                    "meet 8k goal",
                ),
                self._build_metric(
                    "bpm",
                    "Resting BPM",
                    "bpm",
                    "#a53e62",
                    bpm_values,
                    [40, 50, 60, 70, 80, 90, 100],
                    ["40-50", "50-60", "60-70", "70-80", "80-90", "90-100"],
                    60,
                    "in healthy range (<=60)",
                ),
                self._build_metric(
                    "water",
                    "Water Intake",
                    "ml",
                    "#625fa0",
                    water_values,
                    [0, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 3000],
                    [
                        "0-500",
                        "500-750",
                        "750-1k",
                        "1k-1.25k",
                        "1.25-1.5k",
                        "1.5-1.75k",
                        "1.75-2k",
                        "2k-2.25k",
                        "2.25-2.5k",
                        "2.5k+",
                    ],
                    2000,
                    "meet 2L goal",
                ),
                self._build_metric(
                    "calories",
                    "Calories Burned",
                    "kcal",
                    "#ae7244",
                    calories_values,
                    calorie_edges,
                    calorie_labels,
                    500,
                    "meet 500 kcal goal",
                ),
            ]
        )


class CourseCompletionProportionsView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        raw_start = request.query_params.get("start_date") or request.query_params.get(
            "start"
        )
        raw_end = request.query_params.get("end_date") or request.query_params.get(
            "end"
        )
        granularity = (request.query_params.get(
            "granularity") or "month").lower()

        if not raw_start or not raw_end:
            return Response(
                {"error": "start_date and end_date are required"}, status=400
            )

        try:
            start_date = self._parse_date(raw_start, "start_date")
            end_date = self._parse_date(raw_end, "end_date")
        except ValueError as exc:
            return Response({"error": str(exc)}, status=400)

        company = self._resolve_company(request)

        qs = UserCourseEnrollment.objects.filter(
            enrolled_at__date__gte=start_date, enrolled_at__date__lte=end_date
        )

        if company:
            qs = qs.filter(user__company=company)

        # Aggregate at weekly level for week/month views to avoid sparse daily data.
        # Course enrollments are infrequent so daily bucketing produces mostly empty rows.
        if granularity == "year":
            period_field = TruncMonth
        else:
            period_field = TruncDay

        rows = (
            qs.annotate(
                period=period_field("enrolled_at"),
                segment=Case(
                    When(progress_percent__lte=33, then=Value("high")),
                    When(progress_percent__lte=66, then=Value("moderate")),
                    default=Value("low"),
                    output_field=CharField(),
                ),
            )
            .values("period", "segment")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        def normalize(p):
            return p.date() if hasattr(p, "date") else p

        # Build weekly period buckets for week/month granularity
        periods = []
        cursor = start_date
        if granularity == "year":
            cursor = start_date.replace(day=1)
            end_cursor = end_date.replace(day=1)
            while cursor <= end_cursor:
                periods.append(cursor)
                cursor = (cursor + timedelta(days=32)).replace(day=1)
            fmt = "%b %Y"
        elif granularity == "month":
            while cursor <= end_date:
                periods.append(cursor)
                cursor += timedelta(days=7)
            fmt = "%d %b"
        else:  # week
            while cursor <= end_date:
                periods.append(cursor)
                cursor += timedelta(days=1)
            fmt = "%a"

        # Map raw daily/monthly rows into (possibly weekly) buckets
        buckets = {p: {"low": 0, "moderate": 0, "high": 0} for p in periods}

        for r in rows:
            raw_period = normalize(r["period"])
            segment = r["segment"]
            # Find the bucket this raw period falls into
            target = periods[0]
            for p in periods:
                if p <= raw_period:
                    target = p
                else:
                    break
            if target in buckets:
                buckets[target][segment] += r["total"]

        chart_data = []
        for p in periods:
            values = buckets[p]
            total = sum(values.values()) or 1
            chart_data.append(
                {
                    "month": p.strftime(fmt),
                    "low": round(values["low"] / total * 100),
                    "moderate": round(values["moderate"] / total * 100),
                    "high": round(values["high"] / total * 100),
                    "sort_key": p,
                }
            )

        chart_data.sort(key=lambda x: x["sort_key"])
        for item in chart_data:
            item.pop("sort_key")

        peak_high = max((item["high"] for item in chart_data), default=0)
        alert_text = (
            "Low completion segment peaked above 50%" if peak_high > 50 else None
        )

        return Response({
            "chart_data": chart_data,
            "segments": [
                {"key": "low", "label": "67-100%", "value": 0},
                {"key": "moderate", "label": "34-66%", "value": 0},
                {"key": "high", "label": "0-33%", "value": 0},
            ],
            "alert_text": alert_text
        })

class CourseCompletionCardView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        try:
            company = self._resolve_company(request)
            if not company:
                return Response({"error": "Unauthorized"}, status=401)

            start_date = request.GET.get("start_date")
            end_date = request.GET.get("end_date")

            filters = Q(usercourseenrollment__user__company=company)

            if start_date:
                start_date = self._parse_date(start_date, "start_date")
                filters &= Q(usercourseenrollment__enrolled_at__date__gte=start_date)

            if end_date:
                end_date = self._parse_date(end_date, "end_date")
                filters &= Q(usercourseenrollment__enrolled_at__date__lte=end_date)

            courses = Course.objects.filter(filters).annotate(
                total_enrollments=Count('usercourseenrollment', distinct=True),
                completed_enrollments=Count(
                    'usercourseenrollment',
                    filter=Q(usercourseenrollment__status='Completed'),
                    distinct=True
                )
            ).annotate(
                completion_rate=Cast(
                    (F('completed_enrollments') * 100.0) /
                    (F('total_enrollments') + 1e-9),
                    FloatField()
                )
            )

            top_courses = courses.order_by('-completion_rate')[:3]

            least_courses = courses.filter(
                total_enrollments__gt=0
            ).order_by('completion_rate')[:3]

            def format_courses(queryset):
                return [
                    {
                        "rank": idx + 1,
                        "name": course.title,
                        "completionRate": round(course.completion_rate or 0, 1)
                    }
                    for idx, course in enumerate(queryset)
                ]

            return Response({
                "topCompleted": format_courses(top_courses),
                "leastCompleted": format_courses(least_courses),
            })

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception as e:
            return Response({"error": "Internal server error"}, status=500)

# =====================================================================
# Aggregate Insight Views  (distribution + trend per metric)
# =====================================================================

class _AggregateInsightBase(APIView):
    """Shared helpers for distribution and trend insight endpoints."""

    authentication_classes = []
    permission_classes = [AllowAny]

    ANONYMITY_THRESHOLD = 20

    # Course metrics can have much smaller per-window samples than wellness logs.
    # Use a lower threshold so insights remain visible while preserving basic anonymity.
    METRIC_ANONYMITY_THRESHOLDS = {
        "course_completion": 1,
        "course_enrollment_rate": 1,
        "avg_course_progress": 1,
        "avg_course_completion_days": 1,
    }

    def _anonymity_threshold_for_metric(self, metric):
        return self.METRIC_ANONYMITY_THRESHOLDS.get(metric, self.ANONYMITY_THRESHOLD)

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        return None

    @staticmethod
    def _parse_date(value: str, name: str):
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def get(self, request):
        try:
            company = self._resolve_company(request)
            if not company:
                return Response({"error": "Unauthorized"}, status=401)

            start_date = request.GET.get("start_date")
            end_date = request.GET.get("end_date")

            filters = Q(usercourseenrollment__user__company=company)

            if start_date:
                start_date = self._parse_date(start_date, "start_date")
                filters &= Q(usercourseenrollment__enrolled_at__date__gte=start_date)

            if end_date:
                end_date = self._parse_date(end_date, "end_date")
                filters &= Q(usercourseenrollment__enrolled_at__date__lte=end_date)

            courses = Course.objects.filter(filters).annotate(
                total_enrollments=Count('usercourseenrollment', distinct=True),
                completed_enrollments=Count(
                    'usercourseenrollment',
                    filter=Q(usercourseenrollment__status='Completed'),
                    distinct=True
                )
            ).annotate(
                completion_rate=Cast(
                    (F('completed_enrollments') * 100.0) /
                    (F('total_enrollments') + 1e-9),
                    FloatField()
                )
            )

            top_courses = courses.order_by('-completion_rate')[:3]

            least_courses = courses.filter(
                total_enrollments__gt=0
            ).order_by('completion_rate')[:3]

            def format_courses(queryset):
                return [
                    {
                        "rank": idx + 1,
                        "name": course.title,
                        "completionRate": round(course.completion_rate or 0, 1)
                    }
                    for idx, course in enumerate(queryset)
                ]

            return Response({
                "topCompleted": format_courses(top_courses),
                "leastCompleted": format_courses(least_courses),
            })

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception as e:
            return Response({"error": "Internal server error"}, status=500)

        if hasattr(request, "user") and hasattr(request.user, "company"):
            return request.user.company

        return None

    @staticmethod
    def _parse_date(value, name):
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            raise ValueError(f"{name} must be YYYY-MM-DD")

    def _validate_params(self, request):
        raw_start = request.query_params.get("start_date")
        raw_end = request.query_params.get("end_date")
        granularity = (request.query_params.get("granularity") or "week").strip().lower()
        metric = (request.query_params.get("metric") or "").strip()

        if not raw_start or not raw_end:
            return None, "start_date and end_date are required"
        if granularity not in ("week", "month", "year"):
            return None, "granularity must be one of: week, month, year"
        if metric not in self.SUPPORTED_METRICS:
            return None, f"metric must be one of: {', '.join(sorted(self.SUPPORTED_METRICS))}"

        try:
            start = self._parse_date(raw_start, "start_date")
            end = self._parse_date(raw_end, "end_date")
        except ValueError as exc:
            return None, str(exc)

        if start > end:
            return None, "start_date must be on or before end_date"

        company = self._resolve_company(request)
        return {"start": start, "end": end, "granularity": granularity,
                "metric": metric, "company": company}, None

    # -- Per-user value extractors ----------------------------------------
    # Each returns a list of floats (one per user) for the given window.

    SUPPORTED_METRICS = AggregateStatsView.SUPPORTED_METRICS

    METRIC_CONFIG = {
        "engagement_score":  {"unit": "%",     "label": "Engagement",       "color": "#79E0C8", "goal": 70},
        "overall_mood":      {"unit": "/10",   "label": "Mood",             "color": "#8A86E1", "goal": 7},
        "active_users":      {"unit": "",      "label": "Check-ins per User","color": "#6DCDB3", "goal": None},
        "course_completion": {"unit": "%",     "label": "Completion Rate",  "color": "#6DCDB3", "goal": 75},
        "avg_steps":         {"unit": "",      "label": "Steps",             "color": "#79E0C8", "goal": 8000},
        "total_steps":       {"unit": "",      "label": "Steps",             "color": "#79E0C8", "goal": None},
        "steps_count":       {"unit": "",      "label": "Steps",             "color": "#6DCDB3", "goal": 8000},
        "steps_log_rate":    {"unit": "",      "label": "Logs per User",    "color": "#79E0C8", "goal": None},
        "avg_calories":      {"unit": "kCal",  "label": "Calories",         "color": "#E65889", "goal": 400},
        "tracker_log_rate":  {"unit": "",      "label": "Check-ins per User","color": "#79E0C8", "goal": None},
        "avg_wellness":      {"unit": "/100",  "label": "Wellness",         "color": "#E65889", "goal": 65},
        "avg_energy":        {"unit": "/10",   "label": "Energy",           "color": "#79E0C8", "goal": 6},
        "avg_sleep":         {"unit": "hrs",   "label": "Sleep",             "color": "#8A86E1", "goal": 7},
        "community_visitors":    {"unit": "%", "label": "Visitors",         "color": "#79E0C8", "goal": 50},
        "community_engagement":  {"unit": "%", "label": "Engagement",       "color": "#8A86E1", "goal": 40},
        "community_posters":     {"unit": "%", "label": "Posters",          "color": "#E65889", "goal": 30},
        "community_total_posts": {"unit": "",  "label": "Posts",             "color": "#E65889", "goal": None},
        "course_enrollment_rate":    {"unit": "",     "label": "Enrollments per User", "color": "#79E0C8", "goal": None},
        "avg_course_progress":       {"unit": "%",    "label": "Progress",        "color": "#8A86E1", "goal": 60},
        "avg_course_completion_days": {"unit": "days", "label": "Completion Time", "color": "#E65889", "goal": None},
    }

    def _per_user_values(self, metric, company, start, end):
        """Return a list of per-user aggregate values for the window."""
        co_filter = {"user__company": company} if company else {}

        if metric in ("engagement_score",):
            qs = DailyWellnessMetric.objects.filter(
                date__gte=start, date__lte=end,
                **({"company": company} if company else {}),
            ).values("date").annotate(val=Avg("engagement_score"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("overall_mood",):
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                stress_level__isnull=False, **co_filter,
            ).values("user_id").annotate(val=Avg("stress_level"))
            return [round(10 - r["val"], 2) for r in qs if r["val"] is not None]

        if metric in ("avg_wellness",):
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                energy_level__isnull=False, stress_level__isnull=False, **co_filter,
            ).values("user_id").annotate(
                avg_e=Avg("energy_level"), avg_s=Avg("stress_level"),
            )
            return [round((r["avg_e"] * 3.5) + ((10 - r["avg_s"]) * 3.5) + 30, 2)
                    for r in qs if r["avg_e"] is not None]

        if metric in ("avg_energy",):
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                energy_level__isnull=False, **co_filter,
            ).values("user_id").annotate(val=Avg("energy_level"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("avg_sleep",):
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                sleep_minutes__isnull=False, **co_filter,
            ).values("user_id").annotate(val=Avg("sleep_minutes"))
            return [round(r["val"] / 60, 1) for r in qs if r["val"] is not None]

        if metric in ("avg_steps", "steps_count"):
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Avg("steps_count"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("avg_calories",):
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                calories_burned__isnull=False, **co_filter,
            ).values("user_id").annotate(val=Avg("calories_burned"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("avg_course_progress",):
            qs = UserCourseEnrollment.objects.filter(
                enrolled_at__date__gte=start, enrolled_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Avg("progress_percent"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("avg_course_completion_days",):
            enrollments = UserCourseEnrollment.objects.filter(
                enrolled_at__date__gte=start, enrolled_at__date__lte=end,
                status="Completed", completed_at__isnull=False, **co_filter,
            )
            return [
                (e.completed_at.date() - e.enrolled_at.date()).days
                for e in enrollments
            ]

        if metric in ("course_completion",):
            # Per-user completion percentage (courses completed / courses enrolled)
            qs = UserCourseEnrollment.objects.filter(
                enrolled_at__date__gte=start, enrolled_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(
                total=Count("id"),
                completed=Count(Case(When(status="Completed", then=1))),
            )
            return [round(r["completed"] / r["total"] * 100, 1)
                    for r in qs if r["total"] > 0]

        if metric in ("course_enrollment_rate",):
            # Per-user enrollment count
            qs = UserCourseEnrollment.objects.filter(
                enrolled_at__date__gte=start, enrolled_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("active_users",):
            # Per-user checkin count (activity level)
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("tracker_log_rate",):
            # Per-user checkin count
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("steps_log_rate",):
            # Per-user physical log count
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("total_steps",):
            # Per-user total steps
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Sum("steps_count"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("community_visitors", "community_engagement"):
            # Per-user interaction count
            qs = PostInteraction.objects.filter(
                created_at__date__gte=start, created_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("community_posters",):
            # Per-user post count
            qs = CommunityPost.objects.filter(
                created_at__date__gte=start, created_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("community_total_posts",):
            # Per-user post count (same underlying data)
            qs = CommunityPost.objects.filter(
                created_at__date__gte=start, created_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        return []

    @staticmethod
    def _nice_step(raw_step, min_step=1.0):
        """Round a raw step to human-friendly powers (1/2/5 * 10^n)."""
        raw_step = max(float(raw_step), float(min_step))
        power = math.floor(math.log10(raw_step))
        base = 10 ** power
        scaled = raw_step / base
        if scaled <= 1:
            nice = 1
        elif scaled <= 2:
            nice = 2
        elif scaled <= 5:
            nice = 5
        else:
            nice = 10
        return max(nice * base, float(min_step))

    @staticmethod
    def _fmt_bin_number(value, step):
        """Format bin labels with precision that matches the step size."""
        if step >= 10:
            return str(int(round(value)))
        if step >= 1:
            return f"{value:.0f}"
        if step >= 0.1:
            return f"{value:.1f}".rstrip("0").rstrip(".")
        return f"{value:.2f}".rstrip("0").rstrip(".")

    def _build_bins(self, values, metric):
        """Produce adaptive histogram bins based on the current dataset."""
        if not values:
            return [], 0, 0

        cleaned = [float(v) for v in values if v is not None]
        if not cleaned:
            return [], 0, 0

        cfg = self.METRIC_CONFIG.get(metric, {})
        unit = cfg.get("unit", "")
        min_v, max_v = min(cleaned), max(cleaned)
        bucket_count = 5

        # Keep known bounded scales bounded while still adapting to observed range.
        bounded_ranges = {
            "/10": (0.0, 10.0),
            "/100": (0.0, 100.0),
            "%": (0.0, 100.0),
            "hrs": (0.0, 24.0),
        }

        if unit in ("kCal",):
            min_step = 50.0
        elif metric in ("avg_steps", "steps_count", "total_steps"):
            min_step = 100.0
        elif unit in ("days",):
            min_step = 1.0
        elif unit in ("/10",):
            min_step = 0.5
        elif unit in ("/100", "%"):
            min_step = 5.0
        elif unit in ("hrs",):
            min_step = 0.5
        else:
            min_step = 1.0

        span = max(max_v - min_v, min_step)
        pad = max(span * 0.08, min_step)

        if unit in bounded_ranges:
            natural_min, natural_max = bounded_ranges[unit]
            low = max(natural_min, min_v - pad)
            high = min(natural_max, max_v + pad)
            if high <= low:
                high = min(natural_max, low + min_step)
        else:
            low = min_v - pad
            high = max_v + pad
            if min_v >= 0:
                low = max(0.0, low)

        step = self._nice_step((high - low) / bucket_count, min_step=min_step)
        low = math.floor(low / step) * step
        high = math.ceil(high / step) * step

        edges = [low + i * step for i in range(bucket_count + 1)]
        if max_v > edges[-1]:
            edges[-1] = math.ceil(max_v / step) * step

        bins = []
        for i in range(len(edges) - 1):
            lo = edges[i]
            hi = edges[i + 1]
            is_last = i == len(edges) - 2
            if is_last:
                count = sum(1 for v in cleaned if lo <= v <= hi)
            else:
                count = sum(1 for v in cleaned if lo <= v < hi)

            lo_label = self._fmt_bin_number(lo, step)
            hi_label = self._fmt_bin_number(hi, step)
            bins.append({
                "bin": f"{lo_label}-{hi_label}",
                "count": count,
                "rangeStart": round(lo, 2),
            })

        mean_v = round(sum(cleaned) / len(cleaned), 1)
        median_v = round(float(median(sorted(cleaned))), 1)
        return bins, mean_v, median_v


class AggregateInsightDistributionView(_AggregateInsightBase):
    """
    GET /api/aggregate-insights/distribution/?metric=...&start_date=...&end_date=...&granularity=...

    Returns a histogram distribution of per-user values for the metric.
    Shape: [ { key, label, unit, color, mean, median, goalThreshold, goalLabel, data: [{bin, count, rangeStart}] } ]
    """

    def get(self, request):
        params, err = self._validate_params(request)
        if err:
            return Response({"error": err}, status=status.HTTP_400_BAD_REQUEST)

        metric = params["metric"]
        values = self._per_user_values(metric, params["company"], params["start"], params["end"])
        threshold = self._anonymity_threshold_for_metric(metric)

        if len(values) < threshold:
            cfg = self.METRIC_CONFIG.get(metric, {})
            return Response([{
                "key": metric,
                "label": cfg.get("label", metric),
                "unit": cfg.get("unit", ""),
                "color": cfg.get("color", "#79E0C8"),
                "mean": 0,
                "median": 0,
                "goalThreshold": cfg.get("goal"),
                "goalLabel": "at target",
                "alertText": f"Fewer than {threshold} data points — hidden for anonymity",
                "data": [],
            }])

        bins, mean_v, median_v = self._build_bins(values, metric)
        cfg = self.METRIC_CONFIG.get(metric, {})

        return Response([{
            "key": metric,
            "label": cfg.get("label", metric),
            "unit": cfg.get("unit", ""),
            "color": cfg.get("color", "#79E0C8"),
            "mean": mean_v,
            "median": median_v,
            "goalThreshold": cfg.get("goal"),
            "goalLabel": "at target",
            "data": bins,
        }])


class AggregateInsightTrendView(_AggregateInsightBase):
    """
    GET /api/aggregate-insights/trend/?metric=...&start_date=...&end_date=...&granularity=...

    Returns a time-series of the metric's aggregate value over the period.
    Shape: { chartData: [{label, value}], series: [{key, label, color}],
             segments: [{key, label, value, dir, change}], alertText }
    """

    def get(self, request):
        params, err = self._validate_params(request)
        if err:
            return Response({"error": err}, status=status.HTTP_400_BAD_REQUEST)

        metric = params["metric"]
        start, end = params["start"], params["end"]
        granularity = params["granularity"]
        company = params["company"]

        # Build period buckets
        if granularity == "week":
            # Daily buckets within the week
            periods = []
            cursor = start
            while cursor <= end:
                periods.append(cursor)
                cursor += timedelta(days=1)
            fmt = "%a"  # Mon, Tue, ...
        elif granularity == "month":
            # Weekly buckets within the month
            periods = []
            cursor = start
            while cursor <= end:
                periods.append(cursor)
                cursor += timedelta(days=7)
            fmt = "%d %b"
        else:  # year
            # Monthly buckets
            periods = []
            cursor = start.replace(day=1)
            while cursor <= end:
                periods.append(cursor)
                cursor += relativedelta(months=1)
            fmt = "%b"

        # Compute metric value for each period bucket
        dispatch = AggregateStatsView.METRIC_DISPATCH
        agg_view = AggregateStatsView()

        chart_data = []
        raw_values = []
        for i, period_start in enumerate(periods):
            if granularity == "week":
                period_end = period_start
            elif granularity == "month":
                period_end = min(period_start + timedelta(days=6), end)
            else:
                next_month = period_start + relativedelta(months=1) - timedelta(days=1)
                period_end = min(next_month, end)

            val = dispatch[metric](agg_view, company, period_start, period_end) if metric in dispatch else None

            label = period_start.strftime(fmt)
            if val is not None:
                val = round(val, 2)
                raw_values.append(val)
            chart_data.append({"label": label, "value": val})

        # Strip trailing null points (incomplete future periods)
        while chart_data and chart_data[-1]["value"] is None:
            chart_data.pop()

        # Build segment (latest vs previous comparison)
        cfg = self.METRIC_CONFIG.get(metric, {})
        latest = raw_values[-1] if raw_values else None
        previous = raw_values[-2] if len(raw_values) >= 2 else None

        if latest is not None and previous is not None:
            delta = round(latest - previous, 1)
            dir_val = "up" if delta > 0 else ("down" if delta < 0 else "flat")
            change_str = f"{'+' if delta > 0 else ''}{delta} {cfg.get('unit', '')}".strip()
        else:
            dir_val = "flat"
            change_str = "N/A"
            latest = latest or 0

        alert_text = None
        if raw_values:
            min_val = min(raw_values)
            min_idx = raw_values.index(min_val)
            if min_idx < len(chart_data):
                low_label = chart_data[min_idx]["label"]
                alert_text = f"Lowest reading at {low_label}"

        return Response({
            "chartData": chart_data,
            "series": [{
                "key": "value",
                "label": cfg.get("label", metric),
                "color": cfg.get("color", "#79E0C8"),
            }],
            "segments": [{
                "key": "value",
                "label": "Latest vs previous",
                "value": latest,
                "dir": dir_val,
                "change": change_str,
            }],
            "alertText": alert_text,
        })


class AIInsightsView(APIView):
    """
    POST /api/ai-insights/
    Generate AI-powered wellness insights for the authenticated company.

    All data sent to the LLM is anonymised and aggregate-only.
    Every metric independently enforces the >=20 entry threshold.
    """
    authentication_classes = []
    permission_classes = [AllowAny]

    def _resolve_company(self, request):
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Token "):
            raw_token = auth_header.split(" ", 1)[1].strip()
            try:
                payload = signing.loads(raw_token, salt="thryvv-company-auth")
                company_id = payload.get("company_id")
                return Company.objects.filter(id=company_id).first()
            except Exception:
                pass
        
        if hasattr(request, "user") and hasattr(request.user, "company"):
            return request.user.company
            
        return None

    def post(self, request):
        from analytics.services.ai_insights import generate_insights

        company = self._resolve_company(request)
        if not company:
            return Response(
                {"error": "Company context required."},
                status=status.HTTP_403_FORBIDDEN,
            )

        start_date = request.data.get("start_date")
        end_date = request.data.get("end_date")
        prompt_type = request.data.get("prompt_type", "overview")
        user_message = request.data.get("user_message")

        try:
            start = date.fromisoformat(start_date) if start_date else None
            end = date.fromisoformat(end_date) if end_date else None
        except (ValueError, TypeError):
            return Response(
                {"error": "Invalid date format. Use YYYY-MM-DD."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            result = generate_insights(
                company, start, end,
                prompt_type=prompt_type,
                user_message=user_message,
            )
        except Exception as e:
            return Response(
                {"error": f"Insight generation failed: {str(e)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        return Response(result)
