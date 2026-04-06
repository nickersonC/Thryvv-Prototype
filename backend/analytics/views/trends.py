"""
Time-series chart and trend views.

Each view returns chart_data + segments + alert_text shaped for the
frontend chart components.

Views
-----
BurnoutRiskSummaryView    GET /api/burnout-risk-summary/
ParticipationTrendsView   GET /api/participation-trends/
SentimentTrendsView       GET /api/sentiment-trends/
CommunityTrendsView       GET /api/community-trends/
CommunityPostTrendsView   GET /api/community-post-trends/
TopicInterestView         GET /api/topics
"""

from datetime import timedelta

from dateutil.relativedelta import relativedelta
from django.db.models import Avg, Count, F
from django.db.models.functions import TruncDay, TruncMonth
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from analytics.models import (
    AIChatSession,
    Appointment,
    BaselineCheckIn,
    BurnoutAssessment,
    CommunityPost,
    PhysicalActivityMetric,
    PostInteraction,
    SentimentLog,
    UserCourseEnrollment,
)
from .mixins import CompanyResolveMixin, ParseDateMixin


class BurnoutRiskSummaryView(CompanyResolveMixin, ParseDateMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").strip().lower()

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


class ParticipationTrendsView(CompanyResolveMixin, ParseDateMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").strip().lower()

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
            raw_chart.append({"month": label_for_period(period), **values})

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


class SentimentTrendsView(CompanyResolveMixin, ParseDateMixin, APIView):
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

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").strip().lower()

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

        period_field = TruncMonth if granularity == "year" else TruncDay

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

        checkin_filters = {
            "checkin_timestamp__date__gte": start_date,
            "checkin_timestamp__date__lte": end_date,
        }
        if company:
            checkin_filters["user__company"] = company

        checkin_rows = (
            BaselineCheckIn.objects.filter(**checkin_filters)
            .annotate(period=period_field("checkin_timestamp"))
            .values("period")
            .annotate(
                avg_energy=Avg("energy_level"),
                avg_stress=Avg("stress_level"),
                entry_count=Count("id"),
            )
            .order_by("period")
        )

        sleep_filters = {
            "recorded_at__date__gte": start_date,
            "recorded_at__date__lte": end_date,
            "sleep_minutes__isnull": False,
        }
        if company:
            sleep_filters["user__company"] = company

        sleep_rows = (
            PhysicalActivityMetric.objects.filter(**sleep_filters)
            .annotate(period=period_field("recorded_at"))
            .values("period")
            .annotate(
                avg_sleep=Avg("sleep_minutes"),
                entry_count=Count("id"),
            )
            .order_by("period")
        )

        def normalize_period(value):
            if hasattr(value, "date"):
                return value.date()
            return value

        checkin_by_period = {}
        for row in checkin_rows:
            checkin_by_period[normalize_period(row["period"])] = row

        sleep_by_period = {}
        for row in sleep_rows:
            sleep_by_period[normalize_period(row["period"])] = row

        chart_data = []
        for period in periods:
            ci = checkin_by_period.get(period)
            sl = sleep_by_period.get(period)

            energy = None
            if ci and ci["entry_count"] >= self.ANONYMITY_THRESHOLD and ci["avg_energy"] is not None:
                energy = round((ci["avg_energy"] / 10) * 100, 1)

            wellness = None
            if ci and ci["entry_count"] >= self.ANONYMITY_THRESHOLD and ci["avg_energy"] is not None and ci["avg_stress"] is not None:
                raw_wellness = (ci["avg_energy"] * 3.5) + \
                    ((10 - ci["avg_stress"]) * 3.5) + 30
                wellness = round(raw_wellness, 1)

            sleep = None
            if sl and sl["entry_count"] >= self.ANONYMITY_THRESHOLD and sl["avg_sleep"] is not None:
                sleep = round(min((sl["avg_sleep"] / 480) * 100, 100), 1)

            chart_data.append({
                "label": label_for_period(period),
                "energy": energy,
                "sleepQuality": sleep,
                "wellness": wellness,
            })

        def compute_segment(key, display_label):
            values = [pt[key] for pt in chart_data if pt[key] is not None]
            latest = values[-1] if values else 0
            previous = values[-2] if len(values) > 1 else latest
            delta = round(latest - previous, 1) if latest and previous else 0
            return {
                "key": key,
                "label": display_label,
                "value": latest,
                "dir": "up" if delta > 0 else ("down" if delta < 0 else "flat"),
                "change": f"{'+' if delta >= 0 else ''}{delta}%",
            }

        segments = [
            compute_segment("energy", "Energy Level"),
            compute_segment("sleepQuality", "Sleep Quality"),
            compute_segment("wellness", "Wellness Score"),
        ]

        suppressed = sum(
            1 for pt in chart_data
            if pt["energy"] is None and pt["sleepQuality"] is None and pt["wellness"] is None
        )
        alert_text = None
        if suppressed > 0:
            alert_text = f"{suppressed} period(s) hidden — fewer than {self.ANONYMITY_THRESHOLD} entries"

        return Response({
            "chart_data": chart_data,
            "segments": segments,
            "alert_text": alert_text,
        })


class CommunityTrendsView(CompanyResolveMixin, ParseDateMixin, APIView):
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

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").strip().lower()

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

        period_field = TruncMonth if granularity == "year" else TruncDay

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

        post_filters = {"created_at__date__gte": start_date,
                        "created_at__date__lte": end_date}
        if company:
            post_filters["user__company"] = company

        post_rows = (
            CommunityPost.objects.filter(**post_filters)
            .annotate(period=period_field("created_at"))
            .values("period")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        interaction_filters = {
            "created_at__date__gte": start_date, "created_at__date__lte": end_date}
        if company:
            interaction_filters["user__company"] = company

        interaction_rows = (
            PostInteraction.objects.filter(**interaction_filters)
            .annotate(period=period_field("created_at"))
            .values("period", "interaction_type")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        def normalize_period(value):
            if hasattr(value, "date"):
                return value.date()
            return value

        posts_by_period = {}
        for row in post_rows:
            posts_by_period[normalize_period(row["period"])] = row["total"]

        views_by_period = {}
        engagements_by_period = {}
        for row in interaction_rows:
            p = normalize_period(row["period"])
            itype = (row["interaction_type"] or "").lower()
            if itype == "view":
                views_by_period[p] = views_by_period.get(p, 0) + row["total"]
            else:
                engagements_by_period[p] = engagements_by_period.get(
                    p, 0) + row["total"]

        raw_data = []
        for period in periods:
            posts_count = posts_by_period.get(period, 0)
            views_count = views_by_period.get(period, 0)
            engagements_count = engagements_by_period.get(period, 0)
            total_entries = posts_count + views_count + engagements_count

            raw_data.append({
                "label": label_for_period(period),
                "posts": posts_count,
                "views": views_count,
                "commentsLikes": engagements_count,
                "totalEntries": total_entries,
            })

        max_views = max((d["views"] for d in raw_data), default=0)
        max_engagements = max((d["commentsLikes"]
                              for d in raw_data), default=0)
        max_posts = max((d["posts"] for d in raw_data), default=0)

        def to_percent(value, max_value):
            if max_value <= 0:
                return 0
            return round((value / max_value) * 100)

        chart_data = []
        for d in raw_data:
            if d["totalEntries"] < self.ANONYMITY_THRESHOLD:
                chart_data.append({
                    "label": d["label"],
                    "views": None,
                    "commentsLikes": None,
                    "posts": None,
                })
            else:
                chart_data.append({
                    "label": d["label"],
                    "views": to_percent(d["views"], max_views),
                    "commentsLikes": to_percent(d["commentsLikes"], max_engagements),
                    "posts": to_percent(d["posts"], max_posts),
                })

        def compute_segment(key, display_label):
            values = [pt[key] for pt in chart_data if pt[key] is not None]
            latest = values[-1] if values else 0
            previous = values[-2] if len(values) > 1 else latest
            delta = latest - previous
            return {
                "key": key,
                "label": display_label,
                "value": latest,
                "dir": "up" if delta > 0 else ("down" if delta < 0 else "flat"),
                "change": f"{'+' if delta >= 0 else ''}{delta}%",
            }

        segments = [
            compute_segment("views", "Views"),
            compute_segment("commentsLikes", "Comments / Likes"),
            compute_segment("posts", "Posts"),
        ]

        suppressed = sum(
            1 for pt in chart_data
            if pt["views"] is None and pt["commentsLikes"] is None and pt["posts"] is None
        )
        alert_text = None
        if suppressed > 0:
            alert_text = f"{suppressed} period(s) hidden — fewer than {self.ANONYMITY_THRESHOLD} entries"

        return Response({
            "chart_data": chart_data,
            "segments": segments,
            "alert_text": alert_text,
        })


class CommunityPostTrendsView(CompanyResolveMixin, ParseDateMixin, APIView):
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

    def get(self, request):
        raw_start = request.query_params.get(
            "start_date") or request.query_params.get("start")
        raw_end = request.query_params.get(
            "end_date") or request.query_params.get("end")
        granularity = (request.query_params.get(
            "granularity") or "month").strip().lower()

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

        period_field = TruncMonth if granularity == "year" else TruncDay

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

        post_filters = {"created_at__date__gte": start_date,
                        "created_at__date__lte": end_date}
        if company:
            post_filters["user__company"] = company

        post_rows = (
            CommunityPost.objects.filter(**post_filters)
            .annotate(period=period_field("created_at"))
            .values("period")
            .annotate(total=Count("id"))
            .order_by("period")
        )

        def normalize_period(value):
            if hasattr(value, "date"):
                return value.date()
            return value

        posts_by_period = {}
        for row in post_rows:
            posts_by_period[normalize_period(row["period"])] = row["total"]

        chart_data = []
        for period in periods:
            posts_count = posts_by_period.get(period, 0)
            chart_data.append({
                "label": label_for_period(period),
                "posts": posts_count,
            })

        values = [pt["posts"] for pt in chart_data if pt["posts"] is not None]
        latest = values[-1] if values else 0
        previous = values[-2] if len(values) > 1 else latest
        delta = latest - previous

        segments = [
            {
                "key": "posts",
                "label": "Total Posts",
                "value": latest,
                "dir": "up" if delta > 0 else ("down" if delta < 0 else "flat"),
                "change": f"{'+' if delta >= 0 else ''}{delta}",
            }
        ]

        return Response({
            "chart_data": chart_data,
            "segments": segments,
            "alert_text": None,
        })


class TopicInterestView(CompanyResolveMixin, APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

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
