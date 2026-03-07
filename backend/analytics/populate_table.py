import argparse
import os
import random
import sys
from collections import defaultdict
from datetime import date, datetime, time, timedelta

import django
from django.db import connection
from django.utils import timezone
from dotenv import load_dotenv

# ==========================================
# Django setup
# ==========================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, BACKEND_DIR)

ENV_PATH = os.path.join(BACKEND_DIR, ".env")
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from analytics.models import (  # noqa: E402
    AIChatSession,
    Appointment,
    BaselineCheckIn,
    BaselineCheckInEmotion,
    BurnoutAssessment,
    BurnoutRiskLevel,
    Company,
    CommunityPost,
    ContentTopic,
    Course,
    DailyWellnessMetric,
    Emotion,
    EndUser,
    Event,
    EventInteraction,
    HabitCompletion,
    HabitDefinition,
    PhysicalActivityMetric,
    PostInteraction,
    SentimentLog,
    SentimentLogEmotion,
    UserCourseEnrollment,
    UserHabit,
)


COMPANY_PROFILES = [
    {"name": "Apex Tech Labs", "industry": "Technology", "tier": "Enterprise", "energy_bias": 0.5, "stress_bias": 0.2},
    {"name": "BlueHarbor Finance", "industry": "Finance", "tier": "Enterprise", "energy_bias": -0.1, "stress_bias": 0.6},
    {"name": "CareBridge Health", "industry": "Healthcare", "tier": "Growth", "energy_bias": 0.2, "stress_bias": 0.35},
    {"name": "Northwind Retail", "industry": "Retail", "tier": "Growth", "energy_bias": -0.2, "stress_bias": 0.45},
    {"name": "OpenVista Education", "industry": "Education", "tier": "Starter", "energy_bias": 0.1, "stress_bias": 0.1},
    {"name": "GreenPulse Logistics", "industry": "Logistics", "tier": "Enterprise", "energy_bias": -0.15, "stress_bias": 0.5},
]

FIRST_NAMES = [
    "Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Cameron", "Avery", "Harper",
    "Drew", "Skyler", "Parker", "Emerson", "Quinn", "Sage", "Rowan", "Reese", "Kendall", "Hayden",
]
LAST_NAMES = [
    "Tan", "Lim", "Ng", "Chan", "Wong", "Lee", "Goh", "Teo", "Koh", "Ong", "Yeo", "Toh", "Chua", "Ho",
]

AGE_RANGES = ["18-24", "25-34", "35-44", "45-54", "55+"]
EMPLOYMENT = ["Executive", "Manager", "Individual Contributor", "Contractor"]
GENDERS = ["Male", "Female", "Non-binary", "Prefer not to say"]
LOCATIONS = ["Singapore", "Toronto", "Vancouver", "London", "Sydney", "San Francisco", "Bengaluru"]

HABIT_DEFS = [
    ("Hydrate", "Health"),
    ("Meditate 10 min", "Mindfulness"),
    ("Walk 8k steps", "Fitness"),
    ("Sleep before 11pm", "Sleep"),
    ("No sugar drinks", "Nutrition"),
]

COURSES = [
    ("Stress Management Basics", "Mental Health"),
    ("Sleep Optimization", "Sleep Hygiene"),
    ("Desk Mobility", "Physical Wellness"),
    ("Mindful Communication", "Productivity"),
    ("Nutrition for Focus", "Nutrition"),
    ("Burnout Early Signals", "Mental Health"),
]

TOPICS = ["Anxiety", "Work-Life Balance", "Family", "Sleep", "Nutrition", "Career"]

APPOINTMENT_TYPES = ["Therapy", "Nutrition", "Coaching"]
APPOINTMENT_STATUS = ["Scheduled", "Completed", "Cancelled"]
CHAT_TOPICS = ["Stress", "Deadlines", "Conflict", "Motivation", "Sleep", "Burnout"]
POST_TYPES = ["Question", "Vent", "Success Story", "Reflection"]


def clamp(value, min_v, max_v):
    return max(min_v, min(max_v, value))


def random_dt_for_day(day, hour_min=7, hour_max=22):
    hour = random.randint(hour_min, hour_max)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    return timezone.make_aware(datetime.combine(day, time(hour=hour, minute=minute, second=second)))


def seed_reference_data():
    emotions = [
        ("Happy", "positive"),
        ("Excited", "positive"),
        ("Calm", "positive"),
        ("Grateful", "positive"),
        ("Energetic", "positive"),
        ("Hopeful", "positive"),
        ("Confident", "positive"),
        ("Anxious", "negative"),
        ("Stressed", "negative"),
        ("Sad", "negative"),
        ("Angry", "negative"),
        ("Frustrated", "negative"),
        ("Overwhelmed", "negative"),
        ("Tired", "negative"),
        ("Lonely", "negative"),
        ("Bored", "neutral"),
        ("Neutral", "neutral"),
        ("Uncertain", "neutral"),
    ]
    for name, category in emotions:
        Emotion.objects.get_or_create(name=name, defaults={"category": category, "is_active": True})

    risk_levels = [
        (1, "low", 1, "#22c55e"),
        (2, "medium", 2, "#f59e0b"),
        (3, "high", 3, "#ef4444"),
    ]
    for rid, name, order, color in risk_levels:
        BurnoutRiskLevel.objects.update_or_create(
            id=rid,
            defaults={"name": name, "severity_order": order, "display_color": color},
        )


def build_companies():
    companies = []
    for profile in COMPANY_PROFILES:
        company, _ = Company.objects.get_or_create(
            name=profile["name"],
            defaults={
                "industry": profile["industry"],
                "subscription_tier": profile["tier"],
            },
        )
        companies.append((company, profile))
    return companies


def build_users(companies_with_profiles, users_per_company):
    users = []
    start_join = timezone.now() - timedelta(days=730)
    user_index = 1

    for company, profile in companies_with_profiles:
        for _ in range(users_per_company):
            first_name = random.choice(FIRST_NAMES)
            last_name = random.choice(LAST_NAMES)
            email = f"{company.name.split()[0].lower()}.user{user_index}@example.com"
            user_index += 1

            joined_at = start_join + timedelta(days=random.randint(0, 550))
            user, _ = EndUser.objects.get_or_create(
                email=email,
                defaults={
                    "company": company,
                    "first_name": first_name,
                    "last_name": last_name,
                    "date_joined": joined_at,
                    "is_active": True,
                    "age_range": random.choice(AGE_RANGES),
                    "employment_category": random.choices(
                        EMPLOYMENT, weights=[0.08, 0.22, 0.62, 0.08], k=1
                    )[0],
                    "location": random.choice(LOCATIONS),
                    "gender": random.choice(GENDERS),
                    "data_consent_agreed": True,
                    "data_consent_date": joined_at,
                },
            )
            users.append((user, profile))
    return users


def seed_static_entities(users, days):
    habit_defs = []
    for name, category in HABIT_DEFS:
        habit, _ = HabitDefinition.objects.get_or_create(name=name, defaults={"category": category, "is_default": True})
        habit_defs.append(habit)

    for user, _profile in users:
        sampled_habits = random.sample(habit_defs, k=3)
        for h in sampled_habits:
            UserHabit.objects.get_or_create(user=user, habit_definition=h)

    instructors = [
        "Dr. Sarah Collins", "Prof. James Miller", "Coach Mike", "Dr. Emily Chen", "Prof. Alan Grant", "Lisa Ray",
    ]
    course_models = []
    for title, category in COURSES:
        course, _ = Course.objects.get_or_create(
            title=title,
            defaults={
                "instructor": random.choice(instructors),
                "category": category,
                "total_lessons": random.randint(6, 18),
                "duration_minutes": random.randint(45, 180),
            },
        )
        course_models.append(course)

    topics = []
    for t in TOPICS:
        topic, _ = ContentTopic.objects.get_or_create(name=t)
        topics.append(topic)

    start_day = date.today() - timedelta(days=days - 1)
    total_weeks = max(1, days // 7)

    for user, _profile in users:
        for course in random.sample(course_models, k=min(3, len(course_models))):
            enrolled_at = start_day + timedelta(days=random.randint(0, days // 2))
            status = random.choices(["In Progress", "Completed"], weights=[0.65, 0.35], k=1)[0]
            progress = random.randint(20, 95) if status == "In Progress" else 100
            UserCourseEnrollment.objects.get_or_create(
                user=user,
                course=course,
                defaults={
                    "enrolled_at": timezone.make_aware(datetime.combine(enrolled_at, time(9, 0, 0))),
                    "progress_percent": progress,
                    "status": status,
                },
            )

        # Community posts over time.
        post_count = random.randint(8, 20)
        for _ in range(post_count):
            p_day = start_day + timedelta(days=random.randint(0, days - 1))
            topic = random.choice(topics)
            CommunityPost.objects.create(
                user=user,
                topic=topic,
                title=f"{topic.name} check-in from {user.first_name}",
                body="Sharing my weekly wellness update and looking for tips.",
                post_type=random.choice(POST_TYPES),
                created_at=timezone.make_aware(datetime.combine(p_day, time(12, 0, 0))),
            )

        # Habit completions for last 20 weeks.
        user_habits = UserHabit.objects.filter(user=user)
        for uh in user_habits:
            for w in range(total_weeks - 20, total_weeks):
                if w < 0:
                    continue
                week_start = start_day + timedelta(days=w * 7)
                for d in range(7):
                    c_day = week_start + timedelta(days=d)
                    if c_day > date.today():
                        break
                    if random.random() < 0.68:
                        HabitCompletion.objects.get_or_create(
                            user_habit=uh,
                            completion_date=c_day,
                            defaults={"status": random.choice(["Completed", "Completed", "Skipped"])},
                        )


def generate_longitudinal_data(users, days):
    existing_tables = set(connection.introspection.table_names())
    has_sentiment_emotions = SentimentLogEmotion._meta.db_table in existing_tables
    has_appointments = Appointment._meta.db_table in existing_tables
    has_ai_chat = AIChatSession._meta.db_table in existing_tables
    has_post_interactions = PostInteraction._meta.db_table in existing_tables
    has_events = Event._meta.db_table in existing_tables
    has_event_interactions = EventInteraction._meta.db_table in existing_tables

    emotions_by_category = defaultdict(list)
    for emotion in Emotion.objects.filter(is_active=True):
        emotions_by_category[emotion.category].append(emotion)

    risk_low = BurnoutRiskLevel.objects.get(id=1)
    risk_medium = BurnoutRiskLevel.objects.get(id=2)
    risk_high = BurnoutRiskLevel.objects.get(id=3)

    start_day = date.today() - timedelta(days=days - 1)
    all_posts = list(CommunityPost.objects.all())

    checkin_count = 0
    activity_count = 0
    sentiment_count = 0
    burnout_count = 0

    for offset in range(days):
        day = start_day + timedelta(days=offset)
        weekday = day.weekday()  # 0=Mon
        weekend = weekday >= 5

        # Simple seasonality: year-end and start are a bit more stressful.
        month_factor = {1: 0.35, 2: 0.2, 3: 0.1, 4: 0.0, 5: -0.05, 6: 0.05, 7: 0.1, 8: 0.15, 9: 0.2, 10: 0.25, 11: 0.3, 12: 0.35}
        seasonal_stress = month_factor.get(day.month, 0.1)

        for user, profile in users:
            activity_probability = 0.72 if not weekend else 0.58
            if random.random() > activity_probability:
                continue

            # Correlated behavior: energy drops when stress rises.
            base_energy = 6.2 + profile["energy_bias"] - (0.45 if weekend else 0.0)
            base_stress = 4.5 + profile["stress_bias"] + seasonal_stress + (0.35 if weekday in (0, 1) else 0.0)

            stress = clamp(round(random.gauss(base_stress, 1.45)), 1, 10)
            energy = clamp(round(random.gauss(base_energy - (stress - 5) * 0.22, 1.6)), 1, 10)

            checkin_dt = random_dt_for_day(day, 7, 21)
            note = random.choice([
                "Focused day with manageable tasks.",
                "A little overwhelmed but coping well.",
                "Sleep quality affected my mood today.",
                "Good energy after a walk and proper breaks.",
                "Workload was heavy; taking recovery steps.",
            ])

            checkin = BaselineCheckIn.objects.create(
                user=user,
                checkin_timestamp=checkin_dt,
                energy_level=energy,
                stress_level=stress,
                notes=note,
            )
            checkin_count += 1

            emotion_pool = []
            if stress >= 7:
                emotion_pool.extend(random.sample(emotions_by_category["negative"], k=2))
                emotion_pool.extend(random.sample(emotions_by_category["neutral"], k=1))
            elif energy >= 7 and stress <= 4:
                emotion_pool.extend(random.sample(emotions_by_category["positive"], k=2))
                emotion_pool.extend(random.sample(emotions_by_category["neutral"], k=1))
            else:
                emotion_pool.extend(random.sample(emotions_by_category["neutral"], k=1))
                emotion_pool.extend(random.sample(emotions_by_category["positive"], k=1))
                emotion_pool.extend(random.sample(emotions_by_category["negative"], k=1))

            random.shuffle(emotion_pool)
            for pos, emotion in enumerate(emotion_pool[: random.randint(1, 3)], start=1):
                BaselineCheckInEmotion.objects.create(checkin=checkin, emotion=emotion, position=pos)

            steps_baseline = 11000 - stress * 500 + energy * 350
            steps = int(clamp(random.gauss(steps_baseline, 1800), 1200, 22000))
            active_minutes = int(clamp(random.gauss(65 + energy * 3 - stress * 2, 18), 5, 200))
            sleep_minutes = int(clamp(random.gauss(430 + energy * 6 - stress * 9, 55), 240, 560))

            PhysicalActivityMetric.objects.create(
                user=user,
                recorded_at=random_dt_for_day(day, 18, 23),
                steps_count=steps,
                calories_burned=int(clamp(1500 + steps * 0.045 + active_minutes * 2.5, 1200, 4200)),
                heart_rate_bpm=int(clamp(random.gauss(72 + stress * 1.3, 8), 52, 125)),
                active_minutes=active_minutes,
                distance_meters=round(steps * random.uniform(0.66, 0.82), 2),
                sleep_minutes=sleep_minutes,
                data_source=random.choices(["Manual", "Fitbit", "Apple Watch", "Google Fit"], weights=[0.1, 0.35, 0.35, 0.2], k=1)[0],
            )
            activity_count += 1

            sentiment_score = round(clamp(((energy - stress) / 10.0) + random.uniform(-0.15, 0.15), -1.0, 1.0), 2)
            if sentiment_score > 0.2:
                category = "Positive"
            elif sentiment_score < -0.2:
                category = "Negative"
            else:
                category = "Neutral"

            s_log = SentimentLog.objects.create(
                user=user,
                logged_at=random_dt_for_day(day, 20, 23),
                sentiment_category=category,
                sentiment_score=sentiment_score,
                trigger_source="daily_checkin",
                trigger_id=checkin.id,
                content_snippet=f"Auto-generated from check-in ({energy=}, {stress=}).",
            )
            sentiment_count += 1

            if has_sentiment_emotions:
                for emotion in emotion_pool[:2]:
                    SentimentLogEmotion.objects.create(
                        sentiment_log=s_log,
                        emotion=emotion,
                        confidence_score=round(random.uniform(0.62, 0.97), 2),
                    )

            # Burnout assessments every ~2 weeks or on sustained high stress days.
            if offset % 14 == 0 or stress >= 8:
                if stress >= 8:
                    risk = risk_high
                elif stress >= 6:
                    risk = risk_medium
                else:
                    risk = risk_low
                BurnoutAssessment.objects.create(
                    user=user,
                    assessed_at=random_dt_for_day(day, 14, 19),
                    risk_level=risk,
                    assessment_source=random.choices(
                        ["self_reported", "ai_generated", "manager_assigned"],
                        weights=[0.55, 0.35, 0.10],
                        k=1,
                    )[0],
                    confidence_score=round(random.uniform(0.65, 0.96), 2),
                    notes="Generated from recent stress and energy patterns.",
                )
                burnout_count += 1

            # Lower-frequency activity records.
            if has_appointments and random.random() < 0.045:
                Appointment.objects.create(
                    user=user,
                    provider_name=random.choice(["MindCare Clinic", "Dr. Lee", "Aster Wellness", "Balance Center"]),
                    appointment_type=random.choice(APPOINTMENT_TYPES),
                    scheduled_for=random_dt_for_day(day, 8, 18),
                    status=random.choices(APPOINTMENT_STATUS, weights=[0.25, 0.65, 0.10], k=1)[0],
                )

            if has_ai_chat and random.random() < 0.13:
                AIChatSession.objects.create(
                    user=user,
                    detected_topic=random.choice(CHAT_TOPICS),
                    message_count=random.randint(6, 35),
                )

            if has_post_interactions and all_posts and random.random() < 0.22:
                target_post = random.choice(all_posts)
                interaction_type = random.choices(["Like", "Comment"], weights=[0.72, 0.28], k=1)[0]
                PostInteraction.objects.create(
                    user=user,
                    post=target_post,
                    interaction_type=interaction_type,
                    comment_body="Thanks for sharing this." if interaction_type == "Comment" else None,
                )

    # Seed events across date range after user behavior exists.
    event_titles = [
        "Wellness Checkpoint", "Mindfulness Circle", "Sleep Improvement Workshop", "Nutrition AMA", "Stress Reset Session",
    ]
    start_day = date.today() - timedelta(days=days - 1)
    if has_events and has_event_interactions:
        for week in range(0, days, 7):
            event_day = start_day + timedelta(days=week + random.randint(0, 5))
            event = Event.objects.create(
                title=random.choice(event_titles),
                event_type=random.choice(["Workshop", "Seminar", "Social", "Meditation Session"]),
                start_time=random_dt_for_day(event_day, 10, 17),
                end_time=random_dt_for_day(event_day, 18, 21),
            )
            attendees = random.sample([u for u, _p in users], k=min(40, len(users)))
            for attendee in attendees:
                EventInteraction.objects.create(
                    user=attendee,
                    event=event,
                    viewed_at=random_dt_for_day(event_day, 8, 20),
                    rsvp_status=random.choice(["Going", "Maybe", "Declined"]),
                    attended=random.random() < 0.72,
                )

    return {
        "checkins": checkin_count,
        "activity": activity_count,
        "sentiments": sentiment_count,
        "burnout": burnout_count,
    }


def build_daily_aggregates(companies_with_profiles, days):
    start_day = date.today() - timedelta(days=days - 1)
    for company, _profile in companies_with_profiles:
        for offset in range(days):
            day = start_day + timedelta(days=offset)
            checkins = BaselineCheckIn.objects.filter(user__company=company, checkin_timestamp__date=day)
            count = checkins.count()
            if count == 0:
                continue

            avg_energy = sum(c.energy_level or 0 for c in checkins) / count
            avg_stress = sum(c.stress_level or 0 for c in checkins) / count
            sentiment = (avg_energy / 10.0 + (10 - avg_stress) / 10.0) / 2

            # Engagement combines participation and stability.
            engagement = clamp(45 + avg_energy * 4.2 - (avg_stress - 4.5) * 2.3 + random.uniform(-3, 3), 20, 98)

            DailyWellnessMetric.objects.update_or_create(
                company=company,
                date=day,
                defaults={
                    "engagement_score": round(engagement, 2),
                    "sentiment_score": round(sentiment, 2),
                    "response_count": count,
                },
            )


def maybe_reset_data(reset):
    if not reset:
        return

    print("Reset enabled: deleting existing analytics demo data...")
    existing_tables = set(connection.introspection.table_names())
    reset_order = [
        PostInteraction,
        EventInteraction,
        SentimentLogEmotion,
        BaselineCheckInEmotion,
        DailyWellnessMetric,
        BurnoutAssessment,
        AIChatSession,
        Appointment,
        PhysicalActivityMetric,
        SentimentLog,
        BaselineCheckIn,
        UserCourseEnrollment,
        HabitCompletion,
        UserHabit,
        CommunityPost,
        Event,
        Course,
        HabitDefinition,
        ContentTopic,
        EndUser,
        Company,
    ]

    for model in reset_order:
        if model._meta.db_table in existing_tables:
            model.objects.all().delete()


def parse_args():
    parser = argparse.ArgumentParser(description="Populate analytics tables with realistic 2-year mock data.")
    parser.add_argument("--days", type=int, default=730, help="Number of days of history to generate (default: 730).")
    parser.add_argument("--users-per-company", type=int, default=28, help="Users to create per company (default: 28).")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for deterministic output.")
    parser.add_argument("--reset", action="store_true", help="Delete existing analytics data before populating.")
    return parser.parse_args()


def populate():
    args = parse_args()
    random.seed(args.seed)

    print(f"Starting data population with seed={args.seed}, days={args.days}, users/company={args.users_per_company}")
    maybe_reset_data(args.reset)

    seed_reference_data()
    companies_with_profiles = build_companies()
    users = build_users(companies_with_profiles, args.users_per_company)

    print(f"Created/loaded {len(companies_with_profiles)} companies and {len(users)} users.")

    seed_static_entities(users, args.days)
    counters = generate_longitudinal_data(users, args.days)
    build_daily_aggregates(companies_with_profiles, args.days)

    print("Population complete.")
    print(f"  Companies: {len(companies_with_profiles)}")
    print(f"  Users: {len(users)}")
    print(f"  Check-ins: {counters['checkins']}")
    print(f"  Physical metrics: {counters['activity']}")
    print(f"  Sentiment logs: {counters['sentiments']}")
    print(f"  Burnout assessments: {counters['burnout']}")
    print(f"  Daily aggregates: {DailyWellnessMetric.objects.count()}")


if __name__ == "__main__":
    populate()
