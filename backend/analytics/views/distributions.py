"""
Distribution and proportion views — stacked-bar and histogram charts.

Views
-----
MoodProportionsView              GET /api/mood-proportion-data/
CourseCompletionProportionsView  GET /api/course-completion-proportion-data/
CourseCompletionCardView         GET /api/course-completion-card/
SentimentDistributionView        GET /api/sentiment-distribution/
PhysicalDistributionView         GET /api/physical-distribution/
"""

from datetime import timedelta
from statistics import median

from dateutil.relativedelta import relativedelta
from django.db.models import Avg, Case, Count, F, FloatField, Q, Sum, When
from django.db.models.functions import TruncDay, TruncMonth, Cast
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from analytics.models import (
    BaselineCheckIn,
    BaselineCheckInEmotion,
    CommunityPost,
    Course,
    PhysicalActivityMetric,
    PostInteraction,
    SentimentLog,
    UserCourseEnrollment,
    WaterIntakeLog,
)
from .mixins import CompanyResolveMixin, ParseDateMixin


class MoodProportionsView(CompanyResolveMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    ANONYMITY_THRESHOLD = 20

    # MoodProportionsView uses a simpler single-arg _parse_date (no name param),
    # so we keep it local rather than using ParseDateMixin.
    def _parse_date(self, value):
        from datetime import datetime
        return datetime.strptime(value, "%Y-%m-%d").date()

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").lower()

        if not raw_start or not raw_end:
            return Response({"error": "start_date and end_date are required"}, status=400)

        start_date = self._parse_date(raw_start)
        end_date = self._parse_date(raw_end)

        company = self._resolve_company(request)

        qs = BaselineCheckInEmotion.objects.filter(
            checkin__checkin_timestamp__date__gte=start_date,
            checkin__checkin_timestamp__date__lte=end_date,
        )

        if company:
            qs = qs.filter(checkin__user__company=company)

        period_field = TruncMonth if granularity == "year" else TruncDay

        rows = (
            qs.annotate(
                period=period_field("checkin__checkin_timestamp"),
                category=F("emotion__category"),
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

        buckets = {p: {"low": 0, "moderate": 0, "high": 0} for p in periods}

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
                    "sort_key": p,
                })
            else:
                chart_data.append({
                    "month": p.strftime("%b %Y" if granularity == "year" else "%d %b"),
                    "low": round(values["low"] / total_entries * 100),
                    "moderate": round(values["moderate"] / total_entries * 100),
                    "high": round(values["high"] / total_entries * 100),
                    "sort_key": p,
                })

        chart_data.sort(key=lambda x: x["sort_key"])

        for item in chart_data:
            item.pop("sort_key")

        alert_text = (
            f"{hidden_periods} period(s) hidden - fewer than 20 entries"
            if hidden_periods > 0
            else None
        )

        return Response({
            "chart_data": chart_data,
            "segments": [
                {"key": "low", "label": "Positive", "value": 0},
                {"key": "moderate", "label": "Neutral", "value": 0},
                {"key": "high", "label": "Negative", "value": 0},
            ],
            "alert_text": alert_text,
        })


class CourseCompletionProportionsView(CompanyResolveMixin, ParseDateMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    ANONYMITY_THRESHOLD = 20

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").lower()

        if not raw_start or not raw_end:
            return Response({"error": "start_date and end_date are required"}, status=400)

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
        from django.db.models import CharField, Value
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
            "alert_text": alert_text,
        })


class CourseCompletionCardView(CompanyResolveMixin, ParseDateMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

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
                filters &= Q(
                    usercourseenrollment__enrolled_at__date__gte=start_date)

            if end_date:
                end_date = self._parse_date(end_date, "end_date")
                filters &= Q(
                    usercourseenrollment__enrolled_at__date__lte=end_date)

            courses = Course.objects.filter(filters).annotate(
                total_enrollments=Count("usercourseenrollment", distinct=True),
                completed_enrollments=Count(
                    "usercourseenrollment",
                    filter=Q(usercourseenrollment__status="Completed"),
                    distinct=True,
                ),
            ).annotate(
                completion_rate=Cast(
                    (F("completed_enrollments") * 100.0) /
                    (F("total_enrollments") + 1e-9),
                    FloatField(),
                )
            )

            top_courses = courses.order_by("-completion_rate")[:3]
            least_courses = courses.filter(
                total_enrollments__gt=0).order_by("completion_rate")[:3]

            def format_courses(queryset):
                return [
                    {
                        "rank": idx + 1,
                        "name": course.title,
                        "completionRate": round(course.completion_rate or 0, 1),
                    }
                    for idx, course in enumerate(queryset)
                ]

            return Response({
                "topCompleted": format_courses(top_courses),
                "leastCompleted": format_courses(least_courses),
            })

        except ValueError as e:
            return Response({"error": str(e)}, status=400)

        except Exception:
            return Response({"error": "Internal server error"}, status=500)


class SentimentDistributionView(CompanyResolveMixin, ParseDateMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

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
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")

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
                    "sleepQuality", "Sleep Quality", "%", "#8A86E1",
                    sleep_values, percentage_edges, percentage_labels, 75, "meet sleep quality target",
                ),
                self._build_metric(
                    "mood", "Mood", "%", "#E65889",
                    mood_values, percentage_edges, percentage_labels, 60, "meet mood baseline",
                ),
                self._build_metric(
                    "energy", "Energy", "%", "#79E0C8",
                    energy_values, percentage_edges, percentage_labels, 70, "meet energy baseline",
                ),
            ]
        )


class PhysicalDistributionView(CompanyResolveMixin, ParseDateMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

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
            labels = ["0-100", "100-200", "200-300", "300-400",
                      "400-500", "500-600", "600-700", "700+"]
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
    def _build_metric(key, label, unit, color, values, edges, labels, goal_threshold=None, goal_label=None, alert_text=None):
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
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")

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
        calorie_edges, calorie_labels = self._build_dynamic_calorie_bins(
            calories_values)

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
        water_values = [int(row["daily_ml"])
                        for row in water_daily_totals if row["daily_ml"]]

        return Response(
            [
                self._build_metric(
                    "steps", "Steps", "steps", "#478776",
                    steps_values,
                    [0, 2000, 4000, 6000, 8000, 10000, 12000, 14000],
                    ["0-2k", "2k-4k", "4k-6k", "6k-8k",
                        "8k-10k", "10k-12k", "12k-14k"],
                    8000, "meet 8k goal",
                ),
                self._build_metric(
                    "bpm", "Resting BPM", "bpm", "#a53e62",
                    bpm_values,
                    [40, 50, 60, 70, 80, 90, 100],
                    ["40-50", "50-60", "60-70", "70-80", "80-90", "90-100"],
                    60, "in healthy range (<=60)",
                ),
                self._build_metric(
                    "water", "Water Intake", "ml", "#625fa0",
                    water_values,
                    [0, 500, 750, 1000, 1250, 1500, 1750, 2000, 2250, 2500, 3000],
                    ["0-500", "500-750", "750-1k", "1k-1.25k", "1.25-1.5k",
                        "1.5-1.75k", "1.75-2k", "2k-2.25k", "2.25-2.5k", "2.5k+"],
                    2000, "meet 2L goal",
                ),
                self._build_metric(
                    "calories", "Calories Burned", "kcal", "#ae7244",
                    calories_values, calorie_edges, calorie_labels, 500, "meet 500 kcal goal",
                ),
            ]
        )
