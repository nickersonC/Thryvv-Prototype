"""
Service layer for AI-powered wellness insights.

Gathers anonymised aggregate data for a single company,
enforces the >=20 entry anonymity threshold on every metric,
then sends the data snapshot to Google Gemini for analysis.

No individual user data ever leaves this module — only counts,
averages, and proportions are forwarded to the LLM.
"""

import json
import logging
import os
from datetime import date, timedelta

from django.db.models import Avg, Count, Sum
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
    WaterIntakeLog,
)

logger = logging.getLogger(__name__)

ANONYMITY_THRESHOLD = 20

# Keys that are always included regardless of emphasis filtering.
_CONTEXT_KEYS = {"company_name", "industry", "period", "user_base"}


# ---------------------------------------------------------------------------
# Prompt-type configurations
# ---------------------------------------------------------------------------

PROMPT_CONFIGS = {
    "overview": {
        "system_suffix": (
            "Focus on a high-level executive summary. Cover all areas briefly "
            "but highlight the most noteworthy trends and one top-priority action."
        ),
        "emphasis_keys": None,  # all metrics
    },
    "burnout": {
        "system_suffix": (
            "Focus deeply on burnout risk, stress levels, energy trends, and "
            "sleep quality. Relate community engagement and mood data to burnout "
            "risk where relevant. Identify root-cause patterns."
        ),
        "emphasis_keys": [
            "burnout", "wellness", "wellness_trend", "sleep", "mood", "sentiment",
        ],
    },
    "risk": {
        "system_suffix": (
            "Identify which metric areas are most concerning and need immediate "
            "attention. Rank areas by risk severity. For each risk area, explain "
            "the evidence from the data and suggest a mitigation action."
        ),
        "emphasis_keys": None,
    },
    "priority": {
        "system_suffix": (
            "Produce a prioritised action plan. Rank recommendations by expected "
            "impact and feasibility. Group actions into immediate (this week), "
            "short-term (this month), and medium-term (this quarter)."
        ),
        "emphasis_keys": None,
    },
    "freeform": {
        "system_suffix": "",
        "emphasis_keys": None,
    },
}

METRIC_FOCUS_CONFIGS = {
    "engagement_score": {
        "system_suffix": (
            "Focus on the engagement and participation signal. Explain what is "
            "driving the score and what to do next."
        ),
        "emphasis_keys": ["community", "user_base"],
    },
    "overall_mood": {
        "system_suffix": (
            "Focus on mood and sentiment. Explain the emotional signal and "
            "the next best support action."
        ),
        "emphasis_keys": ["wellness", "mood", "sentiment"],
    },
    "active_users": {
        "system_suffix": (
            "Focus on active user participation. Explain whether usage is "
            "healthy and what could improve adoption."
        ),
        "emphasis_keys": ["user_base"],
    },
    "course_completion": {
        "system_suffix": (
            "Focus on course completion. Explain the completion signal and "
            "recommend a practical follow-up."
        ),
        "emphasis_keys": ["courses"],
    },
    "steps_count": {
        "system_suffix": (
            "Focus on physical activity and movement. Explain whether step "
            "levels look healthy and how to improve them."
        ),
        "emphasis_keys": ["physical"],
    },
    "avg_steps": {
        "system_suffix": (
            "Focus on physical activity and movement. Explain whether step "
            "levels look healthy and how to improve them."
        ),
        "emphasis_keys": ["physical"],
    },
    "total_steps": {
        "system_suffix": (
            "Focus on movement volume. Explain whether overall activity looks "
            "strong and what to do next."
        ),
        "emphasis_keys": ["physical"],
    },
    "steps_log_rate": {
        "system_suffix": (
            "Focus on tracker adoption. Explain how consistently users are "
            "logging movement data and how to lift participation."
        ),
        "emphasis_keys": ["physical", "user_base"],
    },
    "avg_calories": {
        "system_suffix": (
            "Focus on calorie burn and activity intensity. Explain the energy "
            "expenditure signal and what to do next."
        ),
        "emphasis_keys": ["physical"],
    },
    "avg_wellness": {
        "system_suffix": (
            "Focus on overall wellness, energy, sleep, mood, and sentiment. "
            "Explain the combined wellness signal and next action."
        ),
        "emphasis_keys": ["wellness", "wellness_trend", "sleep", "mood", "sentiment"],
    },
    "avg_energy": {
        "system_suffix": (
            "Focus on energy levels and recovery. Explain whether energy looks "
            "healthy and how to support it."
        ),
        "emphasis_keys": ["wellness", "wellness_trend"],
    },
    "avg_sleep": {
        "system_suffix": (
            "Focus on sleep quality and recovery. Explain the sleep signal in "
            "simple terms and the next best step."
        ),
        "emphasis_keys": ["physical", "sleep"],
    },
    "community_visitors": {
        "system_suffix": (
            "Focus on community reach and participation. Explain whether the "
            "community is being used and how to improve engagement."
        ),
        "emphasis_keys": ["community"],
    },
    "community_engagement": {
        "system_suffix": (
            "Focus on likes and comments. Explain how interactive the "
            "community is and what to do next."
        ),
        "emphasis_keys": ["community"],
    },
    "community_posters": {
        "system_suffix": (
            "Focus on content creation. Explain posting behaviour and suggest "
            "a practical way to raise participation."
        ),
        "emphasis_keys": ["community"],
    },
    "community_total_posts": {
        "system_suffix": (
            "Focus on community activity volume. Explain whether posting is "
            "healthy and how to sustain it."
        ),
        "emphasis_keys": ["community"],
    },
    "course_enrollment_rate": {
        "system_suffix": (
            "Focus on course adoption. Explain whether enrollment is strong "
            "enough and how to increase uptake."
        ),
        "emphasis_keys": ["courses"],
    },
    "avg_course_progress": {
        "system_suffix": (
            "Focus on learning progress. Explain whether learners are moving "
            "through courses at a healthy pace and what to do next."
        ),
        "emphasis_keys": ["courses"],
    },
    "avg_course_completion_days": {
        "system_suffix": (
            "Focus on how long learning takes to complete. Explain whether the "
            "completion pace is efficient and what could help."
        ),
        "emphasis_keys": ["courses"],
    },
    "avg_water_intake": {
        "system_suffix": (
            "Focus on hydration habits. Explain whether water intake looks on "
            "track and what practical step to take next."
        ),
        "emphasis_keys": ["water"],
    },
}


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


def _physical_snapshot(company, start, end):
    """Average activity and sleep data from physical trackers."""
    qs = PhysicalActivityMetric.objects.filter(
        user__company=company,
        recorded_at__date__gte=start,
        recorded_at__date__lte=end,
    )
    count = qs.count()
    if count < ANONYMITY_THRESHOLD:
        return None

    agg = qs.aggregate(
        avg_steps=Avg("steps_count"),
        avg_calories=Avg("calories_burned"),
        avg_active_minutes=Avg("active_minutes"),
        avg_sleep_minutes=Avg("sleep_minutes"),
    )

    avg_sleep_minutes = agg["avg_sleep_minutes"] or 0
    return {
        "entries": count,
        "avg_steps": round(agg["avg_steps"] or 0, 1),
        "avg_calories": round(agg["avg_calories"] or 0, 1),
        "avg_active_minutes": round(agg["avg_active_minutes"] or 0, 1),
        "avg_sleep_hours": round(avg_sleep_minutes / 60, 1),
    }


def _water_snapshot(company, start, end):
    """Average hydration data from water intake logs."""
    qs = WaterIntakeLog.objects.filter(
        user__company=company,
        recorded_at__date__gte=start,
        recorded_at__date__lte=end,
    )
    count = qs.count()
    if count < ANONYMITY_THRESHOLD:
        return None

    agg = qs.aggregate(
        avg_amount_ml=Avg("amount_ml"),
        total_amount_ml=Sum("amount_ml"),
    )
    return {
        "entries": count,
        "avg_water_ml": round(agg["avg_amount_ml"] or 0, 1),
        "total_water_ml": int(agg["total_amount_ml"] or 0),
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
        "physical": _physical_snapshot(company, start, end),
        "water": _water_snapshot(company, start, end),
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
You are Lesego, a 360° wellness companion for the Thryvv platform.
You are an expert organisational wellness analyst.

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
  "text": "2-3 sentence conversational response suitable for a chat bubble",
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

The "text" field should be a brief, friendly, conversational summary (like you
are speaking directly to an HR lead). The "summary" field is a more formal
executive summary displayed in the insights panel.

Include sections for: Energy & Stress, Sleep Quality, Mood & Sentiment,
Burnout Risk, Community Engagement, and Learning & Development.
If a data category is null (insufficient data), note it briefly and skip
detailed analysis for that section.
"""


def _filter_snapshot(snapshot, emphasis_keys):
    """
    Keep only the specified metric keys plus always-included context keys.
    Returns a new dict without mutating the original.
    """
    if emphasis_keys is None:
        return snapshot
    allowed = _CONTEXT_KEYS | set(emphasis_keys)
    return {k: v for k, v in snapshot.items() if k in allowed}


def generate_insights(
    company,
    start=None,
    end=None,
    prompt_type="overview",
    user_message=None,
    focus_metric=None,
):
    """
    Collect anonymised data for *company* and return AI-generated insights.

    Args:
        company:      Company model instance.
        start/end:    Date range (defaults to last 90 days).
        prompt_type:  One of PROMPT_CONFIGS keys — controls emphasis and system prompt.
        user_message: Optional free-text question for 'freeform' prompt type.

    Returns a dict with 'text', 'summary', and 'sections' keys, or raises on failure.
    """
    if end is None:
        end = date.today()
    if start is None:
        start = end - timedelta(days=90)

    config = PROMPT_CONFIGS.get(prompt_type, PROMPT_CONFIGS["overview"])
    if focus_metric in METRIC_FOCUS_CONFIGS:
        metric_config = METRIC_FOCUS_CONFIGS[focus_metric]
        config = {
            "system_suffix": metric_config["system_suffix"],
            "emphasis_keys": metric_config["emphasis_keys"],
        }
        if not user_message:
            user_message = (
                "You are Lesego. Provide a concise snapshot of the selected "
                f"{focus_metric.replace('_', ' ')} data for the chosen period, "
                "explain what it means, and give 2-3 practical next steps."
            )

    snapshot = collect_company_snapshot(company, start, end)
    snapshot = _filter_snapshot(snapshot, config["emphasis_keys"])

    # Build the final system instruction with prompt-type-specific suffix.
    system_instruction = SYSTEM_PROMPT
    if config["system_suffix"]:
        system_instruction += f"\n\nAdditional focus: {config['system_suffix']}"

    # Build the user content — snapshot JSON + optional free-text question.
    contents = json.dumps(snapshot, default=str)
    if user_message:
        contents += f"\n\nUser question: {user_message}"

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        contents=contents,
        config=genai.types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
            response_mime_type="application/json",
        ),
    )

    raw = response.text
    result = json.loads(raw)

    # Ensure backward compatibility: if the LLM omits the 'text' field, derive it.
    if "text" not in result:
        result["text"] = result.get("summary", "Here are the insights for your organisation.")

    return result
