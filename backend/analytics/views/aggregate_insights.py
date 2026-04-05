"""
Aggregate insight views — per-metric distribution histograms and trend charts.

These power the drill-down panel when a user clicks into a specific KPI card.

Views
-----
_AggregateInsightBase            Shared validation, company resolution, per-user
                                 value extraction, and adaptive bin building.
AggregateInsightDistributionView GET /api/aggregate-insights/distribution/
AggregateInsightTrendView        GET /api/aggregate-insights/trend/
"""

import math
from datetime import timedelta
from statistics import median

from dateutil.relativedelta import relativedelta
from django.db.models import Avg, Case, Count, Sum, When
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from analytics.models import (
    BaselineCheckIn,
    CommunityPost,
    DailyWellnessMetric,
    PhysicalActivityMetric,
    PostInteraction,
    UserCourseEnrollment,
)
from .aggregate_stats import AggregateStatsView
from .mixins import CompanyResolveMixin, ParseDateMixin


class _AggregateInsightBase(CompanyResolveMixin, ParseDateMixin, APIView):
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

    # Reuse the same set of supported metrics as AggregateStatsView so the two
    # endpoints stay in sync without duplicating the definition.
    SUPPORTED_METRICS = AggregateStatsView.SUPPORTED_METRICS

    METRIC_CONFIG = {
        "engagement_score":           {"unit": "%",    "label": "Engagement",          "color": "#79E0C8", "goal": 70},
        "overall_mood":               {"unit": "/10",  "label": "Mood",                "color": "#8A86E1", "goal": 7},
        "active_users":               {"unit": "",     "label": "Check-ins per User",  "color": "#6DCDB3", "goal": None},
        "course_completion":          {"unit": "%",    "label": "Completion Rate",     "color": "#6DCDB3", "goal": 75},
        "avg_steps":                  {"unit": "",     "label": "Steps",               "color": "#79E0C8", "goal": 8000},
        "total_steps":                {"unit": "",     "label": "Steps",               "color": "#79E0C8", "goal": None},
        "steps_count":                {"unit": "",     "label": "Steps",               "color": "#6DCDB3", "goal": 8000},
        "steps_log_rate":             {"unit": "",     "label": "Logs per User",       "color": "#79E0C8", "goal": None},
        "avg_calories":               {"unit": "kCal", "label": "Calories",            "color": "#E65889", "goal": 400},
        "tracker_log_rate":           {"unit": "",     "label": "Check-ins per User",  "color": "#79E0C8", "goal": None},
        "avg_wellness":               {"unit": "/100", "label": "Wellness",            "color": "#E65889", "goal": 65},
        "avg_energy":                 {"unit": "/10",  "label": "Energy",              "color": "#79E0C8", "goal": 6},
        "avg_sleep":                  {"unit": "hrs",  "label": "Sleep",               "color": "#8A86E1", "goal": 7},
        "community_visitors":         {"unit": "%",    "label": "Visitors",            "color": "#79E0C8", "goal": 50},
        "community_engagement":       {"unit": "%",    "label": "Engagement",          "color": "#8A86E1", "goal": 40},
        "community_posters":          {"unit": "%",    "label": "Posters",             "color": "#E65889", "goal": 30},
        "community_total_posts":      {"unit": "",     "label": "Posts",               "color": "#E65889", "goal": None},
        "course_enrollment_rate":     {"unit": "",     "label": "Enrollments per User", "color": "#79E0C8", "goal": None},
        "avg_course_progress":        {"unit": "%",    "label": "Progress",            "color": "#8A86E1", "goal": 60},
        "avg_course_completion_days": {"unit": "days", "label": "Completion Time",     "color": "#E65889", "goal": None},
    }

    def _anonymity_threshold_for_metric(self, metric):
        return self.METRIC_ANONYMITY_THRESHOLDS.get(metric, self.ANONYMITY_THRESHOLD)

    def _validate_params(self, request):
        raw_start = request.query_params.get("start_date")
        raw_end = request.query_params.get("end_date")
        granularity = (request.query_params.get(
            "granularity") or "week").strip().lower()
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

    # -----------------------------------------------------------------------
    # Per-user value extractors
    # Each returns a list of floats (one per user) for the given window.
    # -----------------------------------------------------------------------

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
            qs = UserCourseEnrollment.objects.filter(
                enrolled_at__date__gte=start, enrolled_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("active_users",):
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("tracker_log_rate",):
            qs = BaselineCheckIn.objects.filter(
                checkin_timestamp__date__gte=start, checkin_timestamp__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("steps_log_rate",):
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("total_steps",):
            qs = PhysicalActivityMetric.objects.filter(
                recorded_at__date__gte=start, recorded_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Sum("steps_count"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("community_visitors", "community_engagement"):
            qs = PostInteraction.objects.filter(
                created_at__date__gte=start, created_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("community_posters",):
            qs = CommunityPost.objects.filter(
                created_at__date__gte=start, created_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        if metric in ("community_total_posts",):
            qs = CommunityPost.objects.filter(
                created_at__date__gte=start, created_at__date__lte=end,
                **co_filter,
            ).values("user_id").annotate(val=Count("id"))
            return [r["val"] for r in qs if r["val"] is not None]

        return []

    # -----------------------------------------------------------------------
    # Adaptive histogram bin builder
    # -----------------------------------------------------------------------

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
            return Response({"error": err}, status=400)

        metric = params["metric"]
        values = self._per_user_values(
            metric, params["company"], params["start"], params["end"])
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
            return Response({"error": err}, status=400)

        metric = params["metric"]
        start, end = params["start"], params["end"]
        granularity = params["granularity"]
        company = params["company"]

        # Build period buckets
        if granularity == "week":
            periods = []
            cursor = start
            while cursor <= end:
                periods.append(cursor)
                cursor += timedelta(days=1)
            fmt = "%a"
        elif granularity == "month":
            periods = []
            cursor = start
            while cursor <= end:
                periods.append(cursor)
                cursor += timedelta(days=7)
            fmt = "%d %b"
        else:  # year
            periods = []
            cursor = start.replace(day=1)
            while cursor <= end:
                periods.append(cursor)
                cursor += relativedelta(months=1)
            fmt = "%b"

        # Compute metric value for each period bucket using AggregateStatsView's dispatch
        dispatch = AggregateStatsView.METRIC_DISPATCH
        agg_view = AggregateStatsView()

        chart_data = []
        raw_values = []
        for period_start in periods:
            if granularity == "week":
                period_end = period_start
            elif granularity == "month":
                period_end = min(period_start + timedelta(days=6), end)
            else:
                next_month = period_start + \
                    relativedelta(months=1) - timedelta(days=1)
                period_end = min(next_month, end)

            val = dispatch[metric](
                agg_view, company, period_start, period_end) if metric in dispatch else None

            label = period_start.strftime(fmt)
            if val is not None:
                val = round(val, 2)
                raw_values.append(val)
            chart_data.append({"label": label, "value": val})

        # Strip trailing null points (incomplete future periods)
        while chart_data and chart_data[-1]["value"] is None:
            chart_data.pop()

        cfg = self.METRIC_CONFIG.get(metric, {})
        latest = raw_values[-1] if raw_values else None
        previous = raw_values[-2] if len(raw_values) >= 2 else None

        if latest is not None and previous is not None:
            delta = round(latest - previous, 1)
            dir_val = "up" if delta > 0 else ("down" if delta < 0 else "flat")
            change_str = f"{'+' if delta > 0 else ''}{delta} {cfg.get('unit', '')}".strip(
            )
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
