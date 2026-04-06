import argparse
import math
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
    WaterIntakeLog,
)


COMPANY_PROFILES = [
    {"name": "Apex Tech Labs", "industry": "Technology",
        "tier": "Enterprise", "energy_bias": 0.5, "stress_bias": 0.2},
    {"name": "BlueHarbor Finance", "industry": "Finance",
        "tier": "Enterprise", "energy_bias": -0.1, "stress_bias": 0.6},
    {"name": "CareBridge Health", "industry": "Healthcare",
        "tier": "Growth", "energy_bias": 0.2, "stress_bias": 0.35},
    {"name": "Northwind Retail", "industry": "Retail",
        "tier": "Growth", "energy_bias": -0.2, "stress_bias": 0.45},
    {"name": "OpenVista Education", "industry": "Education",
        "tier": "Starter", "energy_bias": 0.1, "stress_bias": 0.1},
    {"name": "GreenPulse Logistics", "industry": "Logistics",
        "tier": "Enterprise", "energy_bias": -0.15, "stress_bias": 0.5},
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
LOCATIONS = ["Singapore", "Toronto", "Vancouver",
             "London", "Sydney", "San Francisco", "Bengaluru"]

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

TOPICS = ["Anxiety", "Work-Life Balance",
          "Family", "Sleep", "Nutrition", "Career"]

APPOINTMENT_TYPES = ["Therapy", "Nutrition", "Coaching"]
APPOINTMENT_STATUS = ["Scheduled", "Completed", "Cancelled"]
CHAT_TOPICS = ["Stress", "Deadlines",
               "Conflict", "Motivation", "Sleep", "Burnout"]
POST_TYPES = ["Question", "Vent", "Success Story", "Reflection"]


def clamp(value, min_v, max_v):
    return max(min_v, min(max_v, value))


def random_dt_for_day(day, hour_min=7, hour_max=22):
    hour = random.randint(hour_min, hour_max)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    return timezone.make_aware(datetime.combine(day, time(hour=hour, minute=minute, second=second)))


def trend_signals(day, start_day, stress_bias=0.0):
    """Return stable long-range trend signals used by all synthetic components."""
    day_index = (day - start_day).days
    yearly = math.sin((2 * math.pi * day_index) / 365.25)
    quarterly = math.sin((2 * math.pi * day_index) / 91.25)
    workload = 0.55 * yearly + 0.35 * quarterly + stress_bias * 0.25
    social = 0.6 * math.cos((2 * math.pi * day_index) /
                            180.0) + 0.2 * quarterly
    learning = 0.5 * math.sin((2 * math.pi * day_index) / 150.0) + 0.2
    return {
        "workload": workload,
        "social": social,
        "learning": learning,
        "yearly": yearly,
    }


def add_one_month(input_date):
    """Return the first day of the next month for a date object."""
    if input_date.month == 12:
        return date(input_date.year + 1, 1, 1)
    return date(input_date.year, input_date.month + 1, 1)


def seed_reference_data():
    print("[1/6] Seeding reference data (emotions, burnout levels)...", flush=True)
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
        Emotion.objects.get_or_create(
            name=name, defaults={"category": category, "is_active": True})

    risk_levels = [
        (1, "low", 1, "#22c55e"),
        (2, "medium", 2, "#f59e0b"),
        (3, "high", 3, "#ef4444"),
    ]
    for rid, name, order, color in risk_levels:
        BurnoutRiskLevel.objects.update_or_create(
            id=rid,
            defaults={"name": name, "severity_order": order,
                      "display_color": color},
        )


def build_companies_with_target_count(target_count):
    if target_count <= 0:
        raise ValueError("--companies must be greater than 0")

    if target_count <= len(COMPANY_PROFILES):
        selected_profiles = COMPANY_PROFILES[:target_count]
    else:
        selected_profiles = []
        repeats = (target_count + len(COMPANY_PROFILES) -
                   1) // len(COMPANY_PROFILES)
        for cycle in range(repeats):
            for base_profile in COMPANY_PROFILES:
                if len(selected_profiles) >= target_count:
                    break

                profile = dict(base_profile)
                if cycle > 0:
                    profile["name"] = f"{base_profile['name']} {cycle + 1}"
                selected_profiles.append(profile)

    print("[2/6] Creating/loading companies...", flush=True)
    companies = []
    for profile in selected_profiles:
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
    print("[3/6] Creating/loading users...", flush=True)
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
    print("[4/6] Seeding static entities (habits, courses, topics, baseline activity)...", flush=True)
    habit_defs = []
    for name, category in HABIT_DEFS:
        habit, _ = HabitDefinition.objects.get_or_create(
            name=name, defaults={"category": category, "is_default": True})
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
            enrolled_at = start_day + \
                timedelta(days=random.randint(0, days // 2))
            status = random.choices(
                ["In Progress", "Completed"], weights=[0.65, 0.35], k=1)[0]
            progress = random.randint(
                20, 95) if status == "In Progress" else 100
            enrollment, created = UserCourseEnrollment.objects.get_or_create(
                user=user,
                course=course,
                defaults={
                    "enrolled_at": timezone.make_aware(datetime.combine(enrolled_at, time(9, 0, 0))),
                    "progress_percent": progress,
                    "status": status,
                },
            )
            if created:
                # enrolled_at uses auto_now_add in Django model; update to historical value after insert.
                historical_enrolled_at = timezone.make_aware(
                    datetime.combine(enrolled_at, time(9, 0, 0)),
                )
                UserCourseEnrollment.objects.filter(pk=enrollment.pk).update(
                    enrolled_at=historical_enrolled_at,
                )

        # Community posts over time — enough to exceed 20/month anonymity threshold.
        post_count = random.randint(18, 35)
        for _ in range(post_count):
            p_day = start_day + timedelta(days=random.randint(0, days - 1))
            topic = random.choice(topics)
            post = CommunityPost.objects.create(
                user=user,
                topic=topic,
                title=f"{topic.name} check-in from {user.first_name}",
                body="Sharing my weekly wellness update and looking for tips.",
                post_type=random.choice(POST_TYPES),
                created_at=timezone.make_aware(
                    datetime.combine(p_day, time(12, 0, 0))),
            )
            historical_created_at = timezone.make_aware(
                datetime.combine(p_day, time(12, 0, 0)),
            )
            CommunityPost.objects.filter(pk=post.pk).update(
                created_at=historical_created_at,
            )

        # Habit completions for last 20 weeks.
        user_habits = UserHabit.objects.filter(user=user)
        for uh in user_habits:
            completion_rows = []
            for w in range(total_weeks - 20, total_weeks):
                if w < 0:
                    continue
                week_start = start_day + timedelta(days=w * 7)
                for d in range(7):
                    c_day = week_start + timedelta(days=d)
                    if c_day > date.today():
                        break
                    if random.random() < 0.68:
                        completion_rows.append(
                            HabitCompletion(
                                user_habit=uh,
                                completion_date=c_day,
                                status=random.choice(
                                    ["Completed", "Completed", "Skipped"]),
                            )
                        )

            if completion_rows:
                HabitCompletion.objects.bulk_create(
                    completion_rows,
                    ignore_conflicts=True,
                )


def generate_longitudinal_data(users, days):
    print(
        f"[5/6] Generating longitudinal time-series for {days} days...", flush=True)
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
    topics = list(ContentTopic.objects.all())
    courses = list(Course.objects.all())

    checkin_count = 0
    activity_count = 0
    sentiment_count = 0
    burnout_count = 0

    for offset in range(days):
        day = start_day + timedelta(days=offset)
        progress_step = max(1, days // 20)
        if offset == 0 or (offset + 1) % progress_step == 0 or (offset + 1) == days:
            print(
                f"  - day {offset + 1}/{days} ({day.isoformat()}) | "
                f"checkins={checkin_count}, activity={activity_count}, "
                f"sentiments={sentiment_count}, burnout={burnout_count}",
                flush=True,
            )
        weekday = day.weekday()  # 0=Mon
        weekend = weekday >= 5

        # Simple seasonality: year-end and start are a bit more stressful.
        month_factor = {1: 0.35, 2: 0.2, 3: 0.1, 4: 0.0, 5: -0.05,
                        6: 0.05, 7: 0.1, 8: 0.15, 9: 0.2, 10: 0.25, 11: 0.3, 12: 0.35}
        seasonal_stress = month_factor.get(day.month, 0.1)

        # Periodic low-activity "dip days" using layered sine waves.
        # Creates recurring troughs where activity drops below the 20-entry
        # anonymity threshold, showcasing the anonymity enforcement feature.
        # Two overlapping cycles (23-day and 37-day) produce an irregular
        # pattern so dips don't feel mechanically periodic.
        dip_wave = (
            math.sin(2 * math.pi * offset / 23.0)
            + 0.6 * math.sin(2 * math.pi * offset / 37.0)
        )
        # When both waves align positively (dip_wave > 1.2), slash activity
        is_dip_day = dip_wave > 1.45
        # Slightly weaker dips that still drop some metrics below threshold
        is_mild_dip = not is_dip_day and dip_wave > 1.3

        for user, profile in users:
            signals = trend_signals(day, start_day, profile["stress_bias"])
            activity_probability = 0.88 if not weekend else 0.78
            activity_probability += 0.06 * signals["social"]
            # On dip days, drastically reduce activity so counts fall below 20
            if is_dip_day:
                activity_probability *= 0.08
            elif is_mild_dip:
                activity_probability *= 0.15
            activity_probability = clamp(activity_probability, 0.42 if not is_dip_day and not is_mild_dip else 0.02, 0.92)
            if random.random() > activity_probability:
                continue

            # Correlated behavior: energy drops when stress rises.
            base_energy = (
                6.2
                + profile["energy_bias"]
                - (0.45 if weekend else 0.0)
                - 0.25 * signals["workload"]
            )
            base_stress = (
                4.5
                + profile["stress_bias"]
                + seasonal_stress
                + (0.35 if weekday in (0, 1) else 0.0)
                + 0.55 * signals["workload"]
            )

            stress = clamp(round(random.gauss(base_stress, 1.45)), 1, 10)
            energy = clamp(
                round(random.gauss(base_energy - (stress - 5) * 0.22, 1.6)), 1, 10)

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
                emotion_pool.extend(random.sample(
                    emotions_by_category["negative"], k=2))
                emotion_pool.extend(random.sample(
                    emotions_by_category["neutral"], k=1))
            elif energy >= 7 and stress <= 4:
                emotion_pool.extend(random.sample(
                    emotions_by_category["positive"], k=2))
                emotion_pool.extend(random.sample(
                    emotions_by_category["neutral"], k=1))
            else:
                emotion_pool.extend(random.sample(
                    emotions_by_category["neutral"], k=1))
                emotion_pool.extend(random.sample(
                    emotions_by_category["positive"], k=1))
                emotion_pool.extend(random.sample(
                    emotions_by_category["negative"], k=1))

            random.shuffle(emotion_pool)
            for pos, emotion in enumerate(emotion_pool[: random.randint(1, 3)], start=1):
                BaselineCheckInEmotion.objects.create(
                    checkin=checkin, emotion=emotion, position=pos)

            steps_baseline = 11000 - stress * 500 + energy * 350
            steps = int(clamp(random.gauss(steps_baseline, 1800), 1200, 22000))
            active_minutes = int(
                clamp(random.gauss(65 + energy * 3 - stress * 2, 18), 5, 200))
            sleep_minutes = int(
                clamp(random.gauss(430 + energy * 6 - stress * 9, 55), 240, 560))

            PhysicalActivityMetric.objects.create(
                user=user,
                recorded_at=random_dt_for_day(day, 18, 23),
                steps_count=steps,
                calories_burned=int(
                    clamp(1500 + steps * 0.045 + active_minutes * 2.5, 1200, 4200)),
                heart_rate_bpm=int(
                    clamp(random.gauss(72 + stress * 1.3, 8), 52, 125)),
                active_minutes=active_minutes,
                distance_meters=round(steps * random.uniform(0.66, 0.82), 2),
                sleep_minutes=sleep_minutes,
                data_source=random.choices(["Manual", "Fitbit", "Apple Watch", "Google Fit"], weights=[
                                           0.1, 0.35, 0.35, 0.2], k=1)[0],
            )
            activity_count += 1

            # Water intake: 2-5 log entries per day (people drink throughout the day).
            # Higher energy / lower stress → better hydration habits.
            # Seasonal: people drink more in warmer months (May-Sep).
            seasonal_hydration = 1.0 + 0.15 * math.sin((2 * math.pi * (day.month - 1)) / 12.0)
            base_daily_ml = int(clamp(
                1400 + energy * 60 - stress * 40 + random.gauss(0, 200),
                600, 3200,
            ) * seasonal_hydration)
            num_entries = random.randint(2, 5)
            remaining_ml = base_daily_ml
            for entry_idx in range(num_entries):
                if entry_idx == num_entries - 1:
                    portion_ml = remaining_ml
                else:
                    portion_ml = int(remaining_ml * random.uniform(0.15, 0.45))
                    remaining_ml -= portion_ml
                portion_ml = max(50, portion_ml)
                WaterIntakeLog.objects.create(
                    user=user,
                    recorded_at=random_dt_for_day(day, 7 + entry_idx * 3, min(8 + entry_idx * 4, 22)),
                    amount_ml=portion_ml,
                    data_source=random.choices(
                        ["Manual", "Fitbit", "Apple Watch", "Google Fit"],
                        weights=[0.25, 0.3, 0.3, 0.15], k=1,
                    )[0],
                )

            # Mood check-ins: not every active user logs mood every day.
            # Higher on weekdays, dips on weekends; peaks mid-year when
            # engagement campaigns run. This gives a distinct curve from
            # habit checkins (which are always 1-per-active-user-day).
            mood_base_prob = 0.70 if not weekend else 0.45
            # Seasonal wave offset from checkins: mood logging peaks ~2 months later
            mood_seasonal = 0.12 * math.sin((2 * math.pi * (day.month - 5)) / 12.0)
            mood_probability = clamp(mood_base_prob + mood_seasonal + 0.08 * signals["social"], 0.35, 0.88)

            if random.random() < mood_probability:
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

            # Keep a visible burnout trend in every time slice.
            burnout_probability = 0.035 + 0.04 * max(signals["workload"], 0)
            if stress >= 8:
                burnout_probability += 0.25

            if random.random() < burnout_probability:
                if stress >= 8:
                    risk = risk_high
                elif stress >= 6:
                    risk = risk_medium
                else:
                    risk = risk_low

                if signals["workload"] > 0.35 and random.random() < 0.35:
                    risk = risk_high
                elif signals["workload"] < -0.2 and random.random() < 0.4:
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

            # Keep community posting active and trending.
            # Higher base probability so posts are a meaningful volume between
            # checkins and mood logs. Seasonal curve peaks late in the year
            # (opposite of mood) so the three lines diverge visually.
            month_post_factor = 1.0 + 0.30 * math.sin((2 * math.pi * (day.month - 9)) / 12.0)
            post_probability = (0.14 + 0.06 * max(signals["social"], 0)) * month_post_factor
            if weekday in (1, 2, 3):
                post_probability += 0.03
            if random.random() < post_probability and topics:
                topic = random.choice(topics)
                post = CommunityPost.objects.create(
                    user=user,
                    topic=topic,
                    title=f"{topic.name} pulse from {user.first_name}",
                    body="Sharing how this week is going and what helped me recover.",
                    post_type=random.choice(POST_TYPES),
                    created_at=random_dt_for_day(day, 10, 21),
                )
                CommunityPost.objects.filter(pk=post.pk).update(
                    created_at=random_dt_for_day(day, 10, 21),
                )
                all_posts.append(post)

            # Course enrollments are generated continuously so completion is visible across months.
            enrollment_probability = 0.0025 + \
                0.004 * max(signals["learning"], 0)
            if random.random() < enrollment_probability and courses:
                course = random.choice(courses)
                completion_likelihood = clamp(
                    0.45 + 0.3 * max(signals["learning"], 0), 0.35, 0.88)

                status = "Completed" if random.random() < completion_likelihood else "In Progress"
                progress = 100 if status == "Completed" else random.randint(
                    12, 88)
                completed_at = None
                if status == "Completed":
                    completion_day = day + \
                        timedelta(days=random.randint(7, 45))
                    completion_day = min(completion_day, date.today())
                    completed_at = timezone.make_aware(
                        datetime.combine(completion_day, time(18, 0, 0)))

                enrollment = UserCourseEnrollment.objects.create(
                    user=user,
                    course=course,
                    enrolled_at=random_dt_for_day(day, 8, 18),
                    completed_at=completed_at,
                    progress_percent=progress,
                    status=status,
                )
                historical_enrolled_at = random_dt_for_day(day, 8, 18)
                UserCourseEnrollment.objects.filter(pk=enrollment.pk).update(
                    enrolled_at=historical_enrolled_at,
                    completed_at=completed_at,
                )

            # Lower-frequency activity records.
            if has_appointments and random.random() < 0.045:
                Appointment.objects.create(
                    user=user,
                    provider_name=random.choice(
                        ["MindCare Clinic", "Dr. Lee", "Aster Wellness", "Balance Center"]),
                    appointment_type=random.choice(APPOINTMENT_TYPES),
                    scheduled_for=random_dt_for_day(day, 8, 18),
                    status=random.choices(APPOINTMENT_STATUS, weights=[
                                          0.25, 0.65, 0.10], k=1)[0],
                )

            if has_ai_chat and random.random() < 0.13:
                AIChatSession.objects.create(
                    user=user,
                    detected_topic=random.choice(CHAT_TOPICS),
                    message_count=random.randint(6, 35),
                )

            if has_post_interactions and all_posts:
                # Month-to-month variation: interaction volume swings ±40% by month
                month_interaction_factor = 1.0 + 0.4 * math.sin((2 * math.pi * day.month) / 12.0 + day.year * 0.3)

                # Views: most common interaction (~45% of users/day, varied by month)
                view_probability = 0.45 * month_interaction_factor
                if random.random() < view_probability:
                    target_post = random.choice(all_posts)
                    pi = PostInteraction.objects.create(
                        user=user,
                        post=target_post,
                        interaction_type="view",
                        comment_body=None,
                    )
                    PostInteraction.objects.filter(pk=pi.pk).update(
                        created_at=random_dt_for_day(day, 8, 22),
                    )

                # Likes/Comments: less frequent (~25% of users/day, varied by month)
                engage_probability = 0.25 * month_interaction_factor
                if random.random() < engage_probability:
                    target_post = random.choice(all_posts)
                    interaction_type = random.choices(["like", "comment"], weights=[0.72, 0.28], k=1)[0]
                    pi = PostInteraction.objects.create(
                        user=user,
                        post=target_post,
                        interaction_type=interaction_type,
                        comment_body="Thanks for sharing this." if interaction_type == "comment" else None,
                    )
                    PostInteraction.objects.filter(pk=pi.pk).update(
                        created_at=random_dt_for_day(day, 8, 22),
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
                event_type=random.choice(
                    ["Workshop", "Seminar", "Social", "Meditation Session"]),
                start_time=random_dt_for_day(event_day, 10, 17),
                end_time=random_dt_for_day(event_day, 18, 21),
            )
            attendees = random.sample(
                [u for u, _p in users], k=min(40, len(users)))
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


def ensure_monthly_coverage(users, companies_with_profiles, days):
    """Backfill minimum per-month activity so slicers always show meaningful data."""
    print("[5.5/6] Ensuring monthly coverage for posts, enrollments, and burnout...", flush=True)

    users_by_company = defaultdict(list)
    for user, _profile in users:
        users_by_company[user.company_id].append(user)

    topics = list(ContentTopic.objects.all())
    courses = list(Course.objects.all())
    risk_low = BurnoutRiskLevel.objects.get(id=1)
    risk_medium = BurnoutRiskLevel.objects.get(id=2)
    risk_high = BurnoutRiskLevel.objects.get(id=3)

    start_day = date.today() - timedelta(days=days - 1)
    cursor = start_day.replace(day=1)
    stop = date.today().replace(day=1)

    all_posts = list(CommunityPost.objects.all())
    has_post_interactions = PostInteraction._meta.db_table in set(connection.introspection.table_names())

    while cursor <= stop:
        month_start = cursor
        month_end = add_one_month(cursor) - timedelta(days=1)
        if month_end > date.today():
            month_end = date.today()

        # Month-to-month variation factor: swings between 0.7x and 1.3x
        month_variation = 1.0 + 0.3 * math.sin((2 * math.pi * cursor.month) / 12.0 + cursor.year * 0.5)

        for company, _profile in companies_with_profiles:
            company_users = users_by_company.get(company.id, [])
            if not company_users:
                continue

            # Community posts floor — need ≥25 per month (above 20 threshold).
            post_count = CommunityPost.objects.filter(
                user__company=company,
                created_at__date__gte=month_start,
                created_at__date__lte=month_end,
            ).count()
            min_posts = int(30 * month_variation)
            missing_posts = max(0, min_posts - post_count)
            for _ in range(missing_posts):
                author = random.choice(company_users)
                post_day = month_start + timedelta(
                    days=random.randint(
                        0, max(0, (month_end - month_start).days)),
                )
                topic = random.choice(topics) if topics else None
                post = CommunityPost.objects.create(
                    user=author,
                    topic=topic,
                    title=f"{(topic.name if topic else 'Wellness')} monthly check-in",
                    body="Monthly reflection and community update.",
                    post_type=random.choice(POST_TYPES),
                )
                CommunityPost.objects.filter(pk=post.pk).update(
                    created_at=timezone.make_aware(
                        datetime.combine(post_day, time(12, 0, 0))),
                )
                all_posts.append(post)

            # Post interactions floor — ensure views, likes, comments ≥25 each per month.
            if has_post_interactions and all_posts:
                month_days = max(1, (month_end - month_start).days + 1)

                for itype, min_count_base in [("view", 40), ("like", 25), ("comment", 15)]:
                    existing = PostInteraction.objects.filter(
                        user__company=company,
                        created_at__date__gte=month_start,
                        created_at__date__lte=month_end,
                        interaction_type=itype,
                    ).count()
                    min_count = int(min_count_base * month_variation)
                    missing = max(0, min_count - existing)
                    for _ in range(missing):
                        actor = random.choice(company_users)
                        int_day = month_start + timedelta(days=random.randint(0, month_days - 1))
                        target_post = random.choice(all_posts)
                        historical_dt = timezone.make_aware(
                            datetime.combine(int_day, time(random.randint(8, 21), random.randint(0, 59), 0))
                        )
                        # auto_now_add ignores created_at in create(); must update after insert
                        pi = PostInteraction.objects.create(
                            user=actor,
                            post=target_post,
                            interaction_type=itype,
                            comment_body="Great insight, thanks!" if itype == "comment" else None,
                        )
                        PostInteraction.objects.filter(pk=pi.pk).update(
                            created_at=historical_dt,
                        )

            # Enrollment + completion floor to avoid 0% slices.
            enrollment_count = UserCourseEnrollment.objects.filter(
                user__company=company,
                enrolled_at__date__gte=month_start,
                enrolled_at__date__lte=month_end,
            ).count()
            min_enrollments = int(12 * month_variation)
            missing_enrollments = max(0, min_enrollments - enrollment_count)

            # Keep at least some completed statuses per month.
            completed_count = UserCourseEnrollment.objects.filter(
                user__company=company,
                enrolled_at__date__gte=month_start,
                enrolled_at__date__lte=month_end,
                status='Completed',
            ).count()
            min_completed = 5

            for idx in range(missing_enrollments):
                learner = random.choice(company_users)
                course = random.choice(courses)
                enroll_day = month_start + timedelta(
                    days=random.randint(
                        0, max(0, (month_end - month_start).days)),
                )

                should_complete = idx < max(0, min_completed - completed_count)
                if not should_complete:
                    should_complete = random.random() < 0.55

                status = 'Completed' if should_complete else 'In Progress'
                progress = 100 if should_complete else random.randint(35, 92)

                enrollment = UserCourseEnrollment.objects.create(
                    user=learner,
                    course=course,
                    progress_percent=progress,
                    status=status,
                )

                completed_at = None
                if should_complete:
                    completion_day = enroll_day + \
                        timedelta(days=random.randint(3, 28))
                    if completion_day > date.today():
                        completion_day = date.today()
                    completed_at = timezone.make_aware(
                        datetime.combine(completion_day, time(18, 0, 0)),
                    )

                UserCourseEnrollment.objects.filter(pk=enrollment.pk).update(
                    enrolled_at=timezone.make_aware(
                        datetime.combine(enroll_day, time(9, 0, 0))),
                    completed_at=completed_at,
                )

            # Burnout assessment floor — ≥25 per month for anonymity threshold.
            burnout_count = BurnoutAssessment.objects.filter(
                user__company=company,
                assessed_at__date__gte=month_start,
                assessed_at__date__lte=month_end,
            ).count()
            min_burnout = int(25 * month_variation)
            missing_burnout = max(0, min_burnout - burnout_count)
            for _ in range(missing_burnout):
                subject = random.choice(company_users)
                assess_day = month_start + timedelta(
                    days=random.randint(
                        0, max(0, (month_end - month_start).days)),
                )
                risk = random.choices(
                    [risk_low, risk_medium, risk_high],
                    weights=[0.45, 0.4, 0.15],
                    k=1,
                )[0]
                BurnoutAssessment.objects.create(
                    user=subject,
                    assessed_at=timezone.make_aware(
                        datetime.combine(assess_day, time(15, 0, 0))),
                    risk_level=risk,
                    assessment_source='ai_generated',
                    confidence_score=round(random.uniform(0.68, 0.95), 2),
                    notes='Coverage backfill entry for stable trend visibility.',
                )

        cursor = add_one_month(cursor)

    # --- Daily floor: guarantee most days exceed anonymity threshold (20) ---
    # Skip intentional dip days (same sine logic as generate_longitudinal_data)
    # so the anonymity feature is showcased on those days.
    print("[5.7/6] Ensuring daily community-data floor (>=25 entries per day, skipping dip days)...", flush=True)
    DAILY_FLOOR = 25  # comfortably above the 20-entry anonymity threshold
    all_users = [u for u, _p in users]
    day_cursor = start_day
    floor_day_offset = 0
    while day_cursor <= date.today():
        # Replicate the dip-day sine logic from generate_longitudinal_data
        dip_wave = (
            math.sin(2 * math.pi * floor_day_offset / 23.0)
            + 0.6 * math.sin(2 * math.pi * floor_day_offset / 37.0)
        )
        is_dip_day = dip_wave > 1.3  # skip floor for both strong and mild dips
        floor_day_offset += 1

        if is_dip_day:
            day_cursor += timedelta(days=1)
            continue

        posts_today = CommunityPost.objects.filter(created_at__date=day_cursor).count()
        views_today = PostInteraction.objects.filter(created_at__date=day_cursor, interaction_type="view").count() if has_post_interactions else 0
        engage_today = PostInteraction.objects.filter(created_at__date=day_cursor).exclude(interaction_type="view").count() if has_post_interactions else 0
        total_today = posts_today + views_today + engage_today

        if total_today < DAILY_FLOOR and all_posts:
            deficit = DAILY_FLOOR - total_today
            # Distribute deficit: ~50% views, ~30% posts, ~20% likes/comments
            n_views = max(1, int(deficit * 0.50))
            n_posts = max(1, int(deficit * 0.30))
            n_engage = max(1, deficit - n_views - n_posts)

            for _ in range(n_posts):
                author = random.choice(all_users)
                topic = random.choice(topics) if topics else None
                post = CommunityPost.objects.create(
                    user=author,
                    topic=topic,
                    title=f"{(topic.name if topic else 'Wellness')} daily pulse",
                    body="Quick daily wellness share.",
                    post_type=random.choice(POST_TYPES),
                )
                CommunityPost.objects.filter(pk=post.pk).update(
                    created_at=random_dt_for_day(day_cursor, 8, 21),
                )
                all_posts.append(post)

            if has_post_interactions:
                for _ in range(n_views):
                    pi = PostInteraction.objects.create(
                        user=random.choice(all_users),
                        post=random.choice(all_posts),
                        interaction_type="view",
                    )
                    PostInteraction.objects.filter(pk=pi.pk).update(
                        created_at=random_dt_for_day(day_cursor, 8, 22),
                    )
                for _ in range(n_engage):
                    itype = random.choices(["like", "comment"], weights=[0.72, 0.28], k=1)[0]
                    pi = PostInteraction.objects.create(
                        user=random.choice(all_users),
                        post=random.choice(all_posts),
                        interaction_type=itype,
                        comment_body="Good read!" if itype == "comment" else None,
                    )
                    PostInteraction.objects.filter(pk=pi.pk).update(
                        created_at=random_dt_for_day(day_cursor, 8, 22),
                    )

        day_cursor += timedelta(days=1)


def build_daily_aggregates(companies_with_profiles, days):
    print("[6/6] Building daily aggregate metrics...", flush=True)
    start_day = date.today() - timedelta(days=days - 1)
    for company_index, (company, _profile) in enumerate(companies_with_profiles, start=1):
        print(
            f"  - aggregates for company {company_index}/{len(companies_with_profiles)}: {company.name}",
            flush=True,
        )
        for offset in range(days):
            day = start_day + timedelta(days=offset)
            checkins = BaselineCheckIn.objects.filter(
                user__company=company, checkin_timestamp__date=day)
            count = checkins.count()
            if count == 0:
                continue

            avg_energy = sum(c.energy_level or 0 for c in checkins) / count
            avg_stress = sum(c.stress_level or 0 for c in checkins) / count
            sentiment = (avg_energy / 10.0 + (10 - avg_stress) / 10.0) / 2

            # Engagement combines participation and stability.
            engagement = clamp(
                45 + avg_energy * 4.2 - (avg_stress - 4.5) * 2.3 + random.uniform(-3, 3), 20, 98)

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
        WaterIntakeLog,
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

    with connection.cursor() as cursor:
        for model in reset_order:
            table_name = model._meta.db_table
            if table_name not in existing_tables:
                continue

            quoted = connection.ops.quote_name(table_name)
            cursor.execute(f"TRUNCATE TABLE {quoted} RESTART IDENTITY CASCADE")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Populate analytics tables with realistic 2-3 year mock data.")
    parser.add_argument(
        "--days",
        type=int,
        default=900,
        help="Number of days of history to generate (default: 900, roughly 2.5 years).",
    )
    parser.add_argument("--users-per-company", type=int, default=28,
                        help="Users to create per company (default: 28).")
    parser.add_argument(
        "--companies",
        type=int,
        default=len(COMPANY_PROFILES),
        help=f"Number of companies to create/use (default: {len(COMPANY_PROFILES)}).",
    )
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed for deterministic output.")
    parser.add_argument("--reset", action="store_true",
                        help="Delete existing analytics data before populating.")
    return parser.parse_args()


def populate():
    args = parse_args()
    random.seed(args.seed)

    print(
        f"Starting data population with seed={args.seed}, days={args.days}, "
        f"users/company={args.users_per_company}, companies={args.companies}",
    )
    maybe_reset_data(args.reset)

    seed_reference_data()
    companies_with_profiles = build_companies_with_target_count(args.companies)
    users = build_users(companies_with_profiles, args.users_per_company)

    print(
        f"Created/loaded {len(companies_with_profiles)} companies and {len(users)} users.")

    seed_static_entities(users, args.days)
    counters = generate_longitudinal_data(users, args.days)
    ensure_monthly_coverage(users, companies_with_profiles, args.days)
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
