"""
Service layer for AI-powered wellness insights.

Gathers anonymised aggregate data for a single company,
enforces the >=20 entry anonymity threshold on every metric,
then sends the data snapshot to OpenAI for analysis.

No individual user data ever leaves this module — only counts,
averages, and proportions are forwarded to the LLM.
"""

import json
import logging
import os
from datetime import date, timedelta

from django.db.models import Avg, Count
from django.db.models.functions import TruncMonth
from google import genai

from analytics.models import (
    BaselineCheckIn,
    BaselineCheckInEmotion,
    BurnoutAssessment,
    CommunityPost,
    EndUser,
    PhysicalActivityMetric,
    PostInteraction,
    SentimentLog,
    UserCourseEnrollment,
)

logger = logging.getLogger(__name__)

ANONYMITY_THRESHOLD = 20


# ---------------------------------------------------------------------------
# Data collection helpers  (all company-scoped, all aggregate-only)
# ---------------------------------------------------------------------------

def _wellness_snapshot(company, start, end):
    """Average energy, stress, and derived wellness score."""
    qs = BaselineCheckIn.objects.filter(
        user__company=company,
        checkin_timestamp__date__gte=start,
        checkin_timestamp__date__lte=end,
    )
    count = qs.count()
    if count < ANONYMITY_THRESHOLD:
        return None

    agg = qs.aggregate(avg_energy=Avg("energy_level"), avg_stress=Avg("stress_level"))
    energy = round(agg["avg_energy"], 2)
    stress = round(agg["avg_stress"], 2)
    wellness = round((energy * 3.5) + ((10 - stress) * 3.5) + 30, 1)

    return {
        "entries": count,
        "avg_energy": energy,
        "avg_stress": stress,
        "wellness_score": wellness,
    }


def _wellness_monthly_trend(company, start, end):
    """Month-by-month energy/stress averages for trend detection."""
    rows = (
        BaselineCheckIn.objects.filter(
            user__company=company,
            checkin_timestamp__date__gte=start,
            checkin_timestamp__date__lte=end,
        )
        .annotate(month=TruncMonth("checkin_timestamp"))
        .values("month")
        .annotate(
            avg_energy=Avg("energy_level"),
            avg_stress=Avg("stress_level"),
            entries=Count("id"),
        )
        .order_by("month")
    )
    return [
        {
            "month": r["month"].strftime("%Y-%m"),
            "avg_energy": round(r["avg_energy"], 2),
            "avg_stress": round(r["avg_stress"], 2),
            "entries": r["entries"],
        }
        for r in rows
        if r["entries"] >= ANONYMITY_THRESHOLD
    ]


def _sleep_snapshot(company, start, end):
    """Average sleep duration in minutes."""
    qs = PhysicalActivityMetric.objects.filter(
        user__company=company,
        recorded_at__date__gte=start,
        recorded_at__date__lte=end,
        sleep_minutes__isnull=False,
    )
    count = qs.count()
    if count < ANONYMITY_THRESHOLD:
        return None

    agg = qs.aggregate(avg_sleep=Avg("sleep_minutes"))
    avg_min = round(agg["avg_sleep"], 1)
    return {
        "entries": count,
        "avg_sleep_minutes": avg_min,
        "avg_sleep_hours": round(avg_min / 60, 1),
        "pct_of_8h_target": round(min((avg_min / 480) * 100, 100), 1),
    }


def _mood_distribution(company, start, end):
    """Proportion of positive / neutral / negative emotion check-ins."""
    qs = BaselineCheckInEmotion.objects.filter(
        checkin__user__company=company,
        checkin__checkin_timestamp__date__gte=start,
        checkin__checkin_timestamp__date__lte=end,
    )
    total = qs.count()
    if total < ANONYMITY_THRESHOLD:
        return None

    rows = qs.values("emotion__category").annotate(count=Count("id"))
    dist = {r["emotion__category"]: r["count"] for r in rows}
    return {
        "entries": total,
        "positive_pct": round(dist.get("positive", 0) / total * 100, 1),
        "neutral_pct": round(dist.get("neutral", 0) / total * 100, 1),
        "negative_pct": round(dist.get("negative", 0) / total * 100, 1),
    }


def _burnout_distribution(company, start, end):
    """Proportion of low / medium / high burnout assessments."""
    qs = BurnoutAssessment.objects.filter(
        user__company=company,
        assessed_at__date__gte=start,
        assessed_at__date__lte=end,
    )
    total = qs.count()
    if total < ANONYMITY_THRESHOLD:
        return None

    rows = qs.values("risk_level__name").annotate(count=Count("id"))
    dist = {r["risk_level__name"]: r["count"] for r in rows}
    return {
        "entries": total,
        "low_pct": round(dist.get("low", 0) / total * 100, 1),
        "medium_pct": round(dist.get("medium", 0) / total * 100, 1),
        "high_pct": round(dist.get("high", 0) / total * 100, 1),
    }


def _community_snapshot(company, start, end):
    """Post count, interaction counts (views, likes, comments)."""
    post_count = CommunityPost.objects.filter(
        user__company=company,
        created_at__date__gte=start,
        created_at__date__lte=end,
    ).count()

    interactions = (
        PostInteraction.objects.filter(
            user__company=company,
            created_at__date__gte=start,
            created_at__date__lte=end,
        )
        .values("interaction_type")
        .annotate(count=Count("id"))
    )
    by_type = {r["interaction_type"]: r["count"] for r in interactions}
    total = post_count + sum(by_type.values())
    if total < ANONYMITY_THRESHOLD:
        return None

    return {
        "total_interactions": total,
        "posts": post_count,
        "views": by_type.get("view", 0),
        "likes": by_type.get("like", 0),
        "comments": by_type.get("comment", 0),
    }


def _course_snapshot(company, start, end):
    """Enrollment and completion stats."""
    qs = UserCourseEnrollment.objects.filter(
        user__company=company,
        enrolled_at__date__gte=start,
        enrolled_at__date__lte=end,
    )
    total = qs.count()
    if total < ANONYMITY_THRESHOLD:
        return None

    completed = qs.filter(status="Completed").count()
    agg = qs.aggregate(avg_progress=Avg("progress_percent"))
    return {
        "enrollments": total,
        "completed": completed,
        "completion_rate_pct": round(completed / total * 100, 1) if total else 0,
        "avg_progress_pct": round(agg["avg_progress"] or 0, 1),
    }


def _active_user_rate(company):
    """Percentage of active users (not time-bounded — org-level stat)."""
    total = EndUser.objects.filter(company=company).count()
    if total < ANONYMITY_THRESHOLD:
        return None
    active = EndUser.objects.filter(company=company, is_active=True).count()
    return {"total_users": total, "active_pct": round(active / total * 100, 1)}


def _sentiment_snapshot(company, start, end):
    """Average sentiment score and category distribution."""
    qs = SentimentLog.objects.filter(
        user__company=company,
        logged_at__date__gte=start,
        logged_at__date__lte=end,
    )
    total = qs.count()
    if total < ANONYMITY_THRESHOLD:
        return None

    agg = qs.aggregate(avg_score=Avg("sentiment_score"))
    cats = qs.values("sentiment_category").annotate(count=Count("id"))
    dist = {r["sentiment_category"]: r["count"] for r in cats}
    return {
        "entries": total,
        "avg_sentiment_score": round(agg["avg_score"], 3),
        "positive_pct": round(dist.get("Positive", 0) / total * 100, 1),
        "neutral_pct": round(dist.get("Neutral", 0) / total * 100, 1),
        "negative_pct": round(dist.get("Negative", 0) / total * 100, 1),
    }


# ---------------------------------------------------------------------------
# Orchestrator — collects all metrics into one snapshot dict
# ---------------------------------------------------------------------------

def collect_company_snapshot(company, start, end):
    """
    Build a fully anonymised data snapshot for a single company.
    Every metric enforces the >=20 threshold independently.
    Returns a dict safe to send to an external LLM.
    """
    return {
        "company_name": company.name,
        "industry": company.industry,
        "period": {"start": start.isoformat(), "end": end.isoformat()},
        "user_base": _active_user_rate(company),
        "wellness": _wellness_snapshot(company, start, end),
        "wellness_trend": _wellness_monthly_trend(company, start, end),
        "sleep": _sleep_snapshot(company, start, end),
        "mood": _mood_distribution(company, start, end),
        "sentiment": _sentiment_snapshot(company, start, end),
        "burnout": _burnout_distribution(company, start, end),
        "community": _community_snapshot(company, start, end),
        "courses": _course_snapshot(company, start, end),
    }


# ---------------------------------------------------------------------------
# Google Gemini integration
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """\
You are an expert organisational wellness analyst for the Thryvv platform.

You will receive a JSON snapshot of **anonymised, aggregate** wellbeing data
for a single organisation over a given period. The data includes average
energy, stress, sleep, mood distribution, burnout risk levels, community
engagement, and course completion rates.

Your job is to produce a structured analysis with actionable recommendations.

Rules:
- NEVER reference or attempt to identify individual employees.
- All insights must be grounded in the data provided.
- Be specific — cite the actual numbers.
- Recommendations should be practical and organisation-level.

Respond with ONLY valid JSON matching this schema (no markdown fences):
{
  "summary": "2-3 sentence executive summary of overall organisational wellbeing",
  "sections": [
    {
      "title": "Section title (e.g. Energy & Stress, Sleep Quality, etc.)",
      "status": "good | caution | concern",
      "insights": ["insight 1", "insight 2"],
      "recommendations": ["recommendation 1", "recommendation 2"]
    }
  ]
}

Include sections for: Energy & Stress, Sleep Quality, Mood & Sentiment,
Burnout Risk, Community Engagement, and Learning & Development.
If a data category is null (insufficient data), note it briefly and skip
detailed analysis for that section.
"""


def generate_insights(company, start=None, end=None):
    """
    Collect anonymised data for *company* and return AI-generated insights.

    Returns a dict with 'summary' and 'sections' keys, or raises on failure.
    """
    if end is None:
        end = date.today()
    if start is None:
        start = end - timedelta(days=90)

    snapshot = collect_company_snapshot(company, start, end)

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        contents=json.dumps(snapshot, default=str),
        config=genai.types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.3,
            response_mime_type="application/json",
        ),
    )

    raw = response.text
    return json.loads(raw)
