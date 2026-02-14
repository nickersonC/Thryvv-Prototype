from django.db import models
from django.utils import timezone

# ==========================================
# Module 1: Core & Authentication
# ==========================================

class Company(models.Model):
    name = models.CharField(max_length=255)
    industry = models.CharField(max_length=100)
    subscription_tier = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'companies'  # Matches diagram exactly
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.name

class EndUser(models.Model):
    """
    Mapped to 'users' table in DB to match diagram.
    Class name remains 'EndUser' to avoid conflict with Django's built-in User.
    """
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employees')
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_joined = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    last_login = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'users'  # Matches diagram exactly

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

# ==========================================
# Module 2: Wellness Tracker (Raw Data)
# ==========================================

class PhysicalActivity(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='physical_logs')
    date = models.DateField()
    steps_count = models.IntegerField(default=0)
    calories_burned = models.IntegerField(default=0)
    avg_bpm = models.IntegerField(null=True, blank=True)
    active_minutes = models.IntegerField(default=0)

    class Meta:
        db_table = 'physical_activities'
        unique_together = ('user', 'date')
        verbose_name_plural = 'Physical Activities'

class DailyWellnessLog(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='wellness_logs')
    date = models.DateField()
    
    mood_score = models.IntegerField(null=True, blank=True)
    energy_score = models.IntegerField(null=True, blank=True)
    sleep_quality_score = models.IntegerField(null=True, blank=True)
    sleep_hours = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    wellness_score = models.IntegerField(null=True, blank=True)
    journal_entry = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'daily_wellness_logs'
        unique_together = ('user', 'date')

# ==========================================
# Module 3: Habits & Goals
# ==========================================

class HabitDefinition(models.Model):
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=50)
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = 'habit_definitions'

    def __str__(self):
        return self.name

class UserHabit(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='habits')
    habit_definition = models.ForeignKey(HabitDefinition, on_delete=models.CASCADE)
    assigned_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'user_habits'

    def __str__(self):
        return f"{self.user} - {self.habit_definition}"

class HabitCompletion(models.Model):
    user_habit = models.ForeignKey(UserHabit, on_delete=models.CASCADE, related_name='completions')
    completion_date = models.DateField()
    status = models.CharField(max_length=50)

    class Meta:
        db_table = 'habit_completions'
        unique_together = ('user_habit', 'completion_date')

# ==========================================
# Module 4: Learning & Events
# ==========================================

class Course(models.Model):
    title = models.CharField(max_length=255)
    instructor = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    total_lessons = models.IntegerField(default=0)
    duration_minutes = models.IntegerField(default=0)

    class Meta:
        db_table = 'courses'

    def __str__(self):
        return self.title

class UserCourseEnrollment(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    progress_percent = models.IntegerField(default=0)
    status = models.CharField(max_length=50, default='In Progress')

    class Meta:
        db_table = 'user_course_enrollments'

class Event(models.Model):
    title = models.CharField(max_length=255)
    event_type = models.CharField(max_length=50)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'events'

    def __str__(self):
        return self.title

class EventInteraction(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    viewed_at = models.DateTimeField(null=True, blank=True)
    rsvp_status = models.CharField(max_length=50, null=True, blank=True)
    attended = models.BooleanField(default=False)

    class Meta:
        db_table = 'event_interactions'

# ==========================================
# Module 5: Community & Support
# ==========================================

class ContentTopic(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = 'content_topics'

    def __str__(self):
        return self.name

class CommunityPost(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='posts')
    topic = models.ForeignKey(ContentTopic, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=255)
    body = models.TextField()
    post_type = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'community_posts'

class PostInteraction(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE)
    post = models.ForeignKey(CommunityPost, on_delete=models.CASCADE)
    interaction_type = models.CharField(max_length=20)
    comment_body = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'post_interactions'

class Appointment(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE)
    provider_name = models.CharField(max_length=100)
    appointment_type = models.CharField(max_length=50)
    scheduled_for = models.DateTimeField()
    status = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'appointments'

class AIChatSession(models.Model):
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    detected_topic = models.CharField(max_length=100, null=True, blank=True)
    message_count = models.IntegerField(default=0)

    class Meta:
        db_table = 'ai_chat_sessions'

# ==========================================
# Module 6: Aggregates
# ==========================================

class DailyWellnessMetric(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    date = models.DateField()
    engagement_score = models.FloatField()
    sentiment_score = models.FloatField()
    response_count = models.IntegerField(default=0)

    class Meta:
        db_table = 'daily_wellness_metrics'
        unique_together = ('company', 'date')