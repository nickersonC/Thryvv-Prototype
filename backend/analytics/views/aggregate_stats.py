"""
Aggregate stats view — serves the single-metric KPI cards on every dashboard tab.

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
engagement_score         -> Avg(DailyWellnessMetric.engagement_score)
active_users             -> active EndUsers / total EndUsers (%)
course_completion        -> % of UserCourseEnrollments with status='Completed'
steps_count              -> Avg(PhysicalActivityMetric.steps_count)
tracker_log_rate         -> % of active users with ≥1 BaselineCheckIn in window
avg_wellness             -> (energy * 3.5) + ((10 - stress) * 3.5) + 30
avg_energy               -> Avg(BaselineCheckIn.energy_level)
avg_sleep                -> Avg(PhysicalActivityMetric.sleep_minutes) → hours
"""

from datetime import date, datetime, timedelta

from dateutil.relativedelta import relativedelta
from django.db.models import Avg, Count, Sum
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from analytics.models import (
    BaselineCheckIn,
    CommunityPost,
    DailyWellnessMetric,
    EndUser,
    PhysicalActivityMetric,
    PostInteraction,
    UserCourseEnrollment,
    WaterIntakeLog,
)
from .mixins import CompanyResolveMixin, ParseDateMixin


class AggregateStatsView(CompanyResolveMixin, ParseDateMixin, APIView):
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
    # Metric queries
    # -----------------------------------------------------------------------

    def _engagement_score(self, company, start: date, end: date):
        """Average engagement score from DailyWellnessMetric (0-100)."""
        filters = {"date__gte": start, "date__lte": end}
        if company:
            filters["company"] = company
        result = DailyWellnessMetric.objects.filter(**filters).aggregate(
            avg=Avg("engagement_score")
        )
        return result["avg"]

    def _active_users(self, company, start: date, end: date):
        """% of users who are marked as active in the EndUser model vs total users."""
        if company:
            total_users = EndUser.objects.filter(company=company).count()
            active_users = EndUser.objects.filter(
                company=company, is_active=True).count()
        else:
            total_users = EndUser.objects.count()
            active_users = EndUser.objects.filter(is_active=True).count()

        if total_users == 0:
            return None
        return (active_users / total_users) * 100

    # -----------------------------------------------------------------------
    # Sentiment / wellness
    # -----------------------------------------------------------------------

    def _tracker_log_rate(self, company, start: date, end: date):
        """
        % of active users who submitted at least one BaselineCheckIn in the window.
        Returns 0-100 float, or None when there are no active users.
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
        Average overall wellness score computed per check-in using:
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
        """Average energy_level (1-10) from BaselineCheckIn."""
        filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
            "energy_level__isnull": False,
        }
        if company:
            filters["user__company"] = company

        result = BaselineCheckIn.objects.filter(
            **filters).aggregate(avg=Avg("energy_level"))
        return result["avg"]

    def _avg_sleep(self, company, start, end):
        """Average sleep in hours, converted from PhysicalActivityMetric.sleep_minutes."""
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
        """% of active users who posted or interacted (liked/commented) in the window."""
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        post_filters = {"created_at__date__gte": start,
                        "created_at__date__lte": end}
        interaction_filters = {
            "created_at__date__gte": start, "created_at__date__lte": end}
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
        """% of active users who liked or commented on a post in the window."""
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        interaction_filters = {
            "created_at__date__gte": start, "created_at__date__lte": end}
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
        """% of active users who created at least one post in the window."""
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
        """Raw count of community posts created in the window."""
        post_filters = {"created_at__date__gte": start,
                        "created_at__date__lte": end}
        if company:
            post_filters["user__company"] = company
        return CommunityPost.objects.filter(**post_filters).count()

    # -----------------------------------------------------------------------
    # Physical / tracker
    # -----------------------------------------------------------------------

    def _avg_steps(self, company, start: date, end: date):
        """Average daily step count from PhysicalActivityMetric."""
        filters = {"recorded_at__date__gte": start,
                   "recorded_at__date__lte": end}
        if company:
            filters["user__company"] = company
        result = PhysicalActivityMetric.objects.filter(
            **filters).aggregate(avg=Avg("steps_count"))
        return result["avg"]

    def _steps_count(self, company, start: date, end: date):
        """Alias for average steps count. Maps steps_count metric to _avg_steps."""
        return self._avg_steps(company, start, end)

    def _overall_mood(self, company, start: date, end: date):
        """
        Average mood score from BaselineCheckIn (stress level inverted as a mood proxy:
        10 - stress_level). Returns 0-10 scale.
        """
        filters = {
            "checkin_timestamp__date__gte": start,
            "checkin_timestamp__date__lte": end,
            "stress_level__isnull": False,
        }
        if company:
            filters["user__company"] = company

        result = BaselineCheckIn.objects.filter(
            **filters).aggregate(avg_stress=Avg("stress_level"))
        avg_stress = result["avg_stress"]
        if avg_stress is None:
            return None
        return round(10 - avg_stress, 2)

    def _steps_log_rate(self, company, start: date, end: date):
        """% of active users who logged at least one PhysicalActivityMetric in the window."""
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        filters = {"recorded_at__date__gte": start,
                   "recorded_at__date__lte": end}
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
        """Sum of all steps logged across all users in the window."""
        filters = {"recorded_at__date__gte": start,
                   "recorded_at__date__lte": end}
        if company:
            filters["user__company"] = company
        result = PhysicalActivityMetric.objects.filter(
            **filters).aggregate(total=Sum("steps_count"))
        return result["total"]

    def _avg_calories(self, company, start: date, end: date):
        """Average daily calories burned from PhysicalActivityMetric."""
        filters = {
            "recorded_at__date__gte": start,
            "recorded_at__date__lte": end,
            "calories_burned__isnull": False,
        }
        if company:
            filters["user__company"] = company
        result = PhysicalActivityMetric.objects.filter(
            **filters).aggregate(avg=Avg("calories_burned"))
        return result["avg"]

    def _avg_water_intake(self, company, start: date, end: date):
        """Average daily water intake in millilitres from WaterIntakeLog."""
        filters = {"recorded_at__date__gte": start,
                   "recorded_at__date__lte": end}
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
    # Course management
    # -----------------------------------------------------------------------

    def _course_completion(self, company, start: date, end: date):
        """Percentage of enrollments (enrolled within the window) with status='Completed'."""
        filters = {"enrolled_at__date__gte": start,
                   "enrolled_at__date__lte": end}
        if company:
            filters["user__company"] = company
        enrollments = UserCourseEnrollment.objects.filter(**filters)
        total = enrollments.count()
        if total == 0:
            return None
        completed = enrollments.filter(status="Completed").count()
        return (completed / total) * 100

    def _course_enrollment_rate(self, company, start: date, end: date):
        """% of users who enrolled in at least one course in the window."""
        user_filters = {"is_active": True}
        if company:
            user_filters["company"] = company
        total_active = EndUser.objects.filter(**user_filters).count()
        if total_active == 0:
            return None

        filters = {"enrolled_at__date__gte": start,
                   "enrolled_at__date__lte": end}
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
        """Average days from enrolled_at to completed_at for courses completed within the window."""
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
        """Average progress_percent across all enrollments active in the window."""
        filters = {"enrolled_at__date__gte": start,
                   "enrolled_at__date__lte": end}
        if company:
            filters["user__company"] = company

        result = UserCourseEnrollment.objects.filter(
            **filters).aggregate(avg=Avg("progress_percent"))
        return result["avg"]

    # Maps metric key strings to the method that computes them.
    # Defined after all methods so Python can resolve the names.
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
        else:  # day / fallback
            prev_end = start - timedelta(days=1)
            prev_start = prev_end - timedelta(days=6)
        return prev_start, prev_end

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = request.query_params.get(
            "granularity", "").strip().lower()
        metric = request.query_params.get("metric", "engagement_score").strip()
        timeframe = request.query_params.get("timeframe", "").strip().lower()

        if metric not in self.SUPPORTED_METRICS:
            from rest_framework import status
            return Response(
                {"error": f"metric must be one of: {', '.join(sorted(self.SUPPORTED_METRICS))}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from rest_framework import status as drf_status

        if raw_start and raw_end:
            try:
                current_start = self._parse_date(raw_start, "start_date")
            except ValueError as exc:
                return Response({"start_date": str(exc)}, status=drf_status.HTTP_400_BAD_REQUEST)

            try:
                current_end = self._parse_date(raw_end, "end_date")
            except ValueError as exc:
                return Response({"end_date": str(exc)}, status=drf_status.HTTP_400_BAD_REQUEST)

            if current_start > current_end:
                return Response(
                    {"error": "start_date must be on or before end_date"},
                    status=drf_status.HTTP_400_BAD_REQUEST,
                )

            if granularity not in ("day", "week", "month", "year"):
                return Response(
                    {"error": "granularity must be one of: day, week, month, year"},
                    status=drf_status.HTTP_400_BAD_REQUEST,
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
            current_start, current_end, granularity)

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

        return Response({**base, "value": round(current_value, 2), "change": change_pct})
