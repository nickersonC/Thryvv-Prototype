import os
import sys
import django
import random
from datetime import date, timedelta
from dotenv import load_dotenv

# ==========================================
# 1. SETUP DJANGO ENVIRONMENT
# ==========================================
# 1. Get the backend folder (parent of analytics/)
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.dirname(current_dir)

# 2. Add 'backend' to python path so Django can find 'core' module
sys.path.insert(0, backend_dir)

# 3. Load .env file (CRITICAL for DB Password)
env_path = os.path.join(backend_dir, '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)
else:
    print(f"Warning: .env file not found at {env_path}")

# 4. Initialize Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

# ==========================================
# 2. IMPORTS (Must come AFTER django.setup())
# ==========================================
from django.utils import timezone
from analytics.models import (
    Company, EndUser, DailyWellnessMetric,
    PhysicalActivityMetric, BaselineCheckIn, BaselineCheckInEmotion, Emotion,
    HabitDefinition, UserHabit, HabitCompletion,
    Course, UserCourseEnrollment,
    Event, EventInteraction,
    ContentTopic, CommunityPost, PostInteraction,
    Appointment, AIChatSession
)

def populate():
    print("Starting data population...")
    
    # Consistency Seed
    random.seed(42)

    # 1. Create Companies
    companies = []
    industries = ['Tech', 'Finance', 'Healthcare', 'Retail', 'Education']
    for i in range(5):
        c, _ = Company.objects.get_or_create(
            name=f"Company_{i+1}",
            defaults={
                'industry': industries[i],
                'subscription_tier': 'Enterprise'
            }
        )
        companies.append(c)
    print(f"Created {len(companies)} companies.")

    # 2. Create Users
    users = []
    for i in range(100):
        company = random.choice(companies)
        u, created = EndUser.objects.get_or_create(
            email=f"user{i}@example.com",
            defaults={
                'company': company,
                'first_name': f"User{i}",
                'last_name': "Doe",
                'is_active': True
            }
        )
        users.append(u)
    print(f"Created {len(users)} users.")

    # 3. Create Daily Logs (Last 7 days)
    start_date = date.today() - timedelta(days=7)
    
    for day_offset in range(8):
        current_date = start_date + timedelta(days=day_offset)
        for user in users:
            # 80% chance of activity
            if random.random() > 0.2:
                # Physical Activity
                PhysicalActivityMetric.objects.get_or_create(
                    user=user,
                    recorded_at=timezone.make_aware(timezone.datetime.combine(current_date, timezone.datetime.min.time())),
                    defaults={
                        'steps_count': random.randint(2000, 15000),
                        'calories_burned': random.randint(1500, 3000),
                        'heart_rate_bpm': random.randint(60, 90),
                        'active_minutes': random.randint(10, 120),
                        'data_source': 'Manual'
                    }
                )
                # Baseline Check-in
                emotions = Emotion.objects.filter(is_active=True)[:3]
                checkin, created = BaselineCheckIn.objects.get_or_create(
                    user=user,
                    checkin_timestamp=timezone.make_aware(timezone.datetime.combine(current_date, timezone.datetime.min.time())),
                    defaults={
                        'energy_level': random.randint(1, 10),
                        'stress_level': random.randint(1, 10),
                        'notes': "Feeling okay today." if random.random() > 0.5 else "A bit stressed."
                    }
                )
                # Add up to 3 emotions to check-in
                if created and emotions.exists():
                    for pos, emotion in enumerate(emotions[:3], 1):
                        BaselineCheckInEmotion.objects.get_or_create(
                            checkin=checkin,
                            emotion=emotion,
                            position=pos
                        )
    print("Created PhysicalActivityMetric and BaselineCheckIn entries.")

    # 4. Habits
    habit_defs = []
    habit_names = ['Drink Water', 'Meditate', 'Walk 5k', 'No Sugar', 'Read 10 pages']
    for name in habit_names:
        h, _ = HabitDefinition.objects.get_or_create(name=name, category='General')
        habit_defs.append(h)

    user_habits = []
    for user in users:
        for h_def in habit_defs:
            uh, _ = UserHabit.objects.get_or_create(user=user, habit_definition=h_def)
            user_habits.append(uh)
    
    for uh in user_habits:
        for day_offset in range(5):
            d = start_date + timedelta(days=day_offset)
            HabitCompletion.objects.get_or_create(
                user_habit=uh,
                completion_date=d,
                defaults={'status': random.choice(['Completed', 'Skipped'])}
            )
    print("Created Habits and Completions.")

    # 5. Courses
    courses = []
    instructors = [
        'Dr. Sarah Collins', 'Prof. James Miller', 'Coach Mike', 
        'Dr. Emily Chen', 'Prof. Alan Grant', 'Lisa Ray (Nutritionist)'
    ]
    categories = ['Mental Health', 'Physical Wellness', 'Nutrition', 'Productivity', 'Sleep Hygiene']
    
    for i in range(15):
        c, _ = Course.objects.get_or_create(
            title=f"Course {i+1}: {random.choice(['Basics', 'Advanced', 'Masterclass'])}", 
            defaults={
                'instructor': random.choice(instructors),
                'category': random.choice(categories),
                'total_lessons': random.randint(5, 20),
                'duration_minutes': random.randint(30, 180)
            }
        )
        courses.append(c)
    
    for user in users:
        selected_courses = random.sample(courses, 5)
        for c in selected_courses:
            UserCourseEnrollment.objects.get_or_create(
                user=user, 
                course=c,
                defaults={
                    'progress_percent': random.randint(0, 100),
                    'status': random.choice(['In Progress', 'Completed'])
                }
            )
    print("Created Courses and Enrollments.")

    # 6. Events
    events = []
    event_types = ['Workshop', 'Seminar', 'Social', 'Meditation Session']
    for i in range(10):
        e, _ = Event.objects.get_or_create(
            title=f"Event {i+1}: Wellness Session",
            defaults={
                'event_type': random.choice(event_types),
                'start_time': timezone.now()
            }
        )
        events.append(e)

    for user in users:
        selected_events = random.sample(events, 6)
        for e in selected_events:
            EventInteraction.objects.get_or_create(
                user=user,
                event=e,
                defaults={'rsvp_status': random.choice(['Going', 'Maybe']), 'attended': random.choice([True, False])}
            )

    # 7. Community
    topics = []
    for t_name in ['Anxiety', 'Work-Life Balance', 'Family', 'Sleep', 'Nutrition']:
        t, _ = ContentTopic.objects.get_or_create(name=t_name)
        topics.append(t)
    
    all_posts = []
    for user in users:
        for _ in range(5):
            p, _ = CommunityPost.objects.get_or_create(
                user=user,
                title=f"Question about {random.choice(topics).name}",
                defaults={
                    'topic': random.choice(topics),
                    'body': "Does anyone else feel this way?",
                    'post_type': random.choice(['Question', 'Vent', 'Success Story'])
                }
            )
            all_posts.append(p)
    
    # Interactions
    for _ in range(600):
        PostInteraction.objects.create(
            user=random.choice(users),
            post=random.choice(all_posts),
            interaction_type=random.choice(['Like', 'Comment']),
            comment_body="Great post!"
        )

    # 8. Appointments & AI Chat
    providers = ['Dr. Jones', 'Sarah Lee', 'Mindful Clinic', 'Nutrition Experts Inc.']
    for user in users:
        for _ in range(5):
            Appointment.objects.create(
                user=user,
                provider_name=random.choice(providers),
                appointment_type=random.choice(['Therapy', 'Nutrition', 'Coaching']),
                scheduled_for=timezone.now(),
                status=random.choice(['Completed', 'Scheduled'])
            )
            AIChatSession.objects.create(
                user=user,
                detected_topic=random.choice(['Stress', 'Deadlines', 'Insomnia', 'Conflict']),
                message_count=random.randint(5, 20)
            )

    # 9. Aggregate Data
    print("Aggregating data...")
    for company in companies:
        for day_offset in range(8):
            d = start_date + timedelta(days=day_offset)
            checkins = BaselineCheckIn.objects.filter(user__company=company, checkin_timestamp__date=d)
            count = checkins.count()
            
            if count > 0:
                # Calculate average energy and stress for the day
                avg_energy = sum([c.energy_level for c in checkins if c.energy_level]) / count
                avg_stress = sum([c.stress_level for c in checkins if c.stress_level]) / count
                # Create sentiment score from wellness metrics (0-1 scale)
                sentiment = (avg_energy / 10.0 + (10 - avg_stress) / 10.0) / 2
                
                DailyWellnessMetric.objects.update_or_create(
                    company=company,
                    date=d,
                    defaults={
                        'engagement_score': random.uniform(50, 90),
                        'sentiment_score': round(sentiment, 2),
                        'response_count': count
                    }
                )

    print("Successfully populated database with logical mock data!")

if __name__ == '__main__':
    populate()