"""
MVP-aligned Django models for Thryvv Digital Behavioral Sensing Engine
Supports TimescaleDB columnar storage for time-series data
Fully normalized to 3NF/BCNF with proper foreign key relationships
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


# ==========================================
# REFERENCE DATA (Lookup Tables)
# ==========================================

class Emotion(models.Model):
    """
    Master list of all valid emotions that can be selected.
    Used in junction tables for normalized many-to-many relationships.
    """
    CATEGORY_CHOICES = [
        ('positive', 'Positive'),
        ('negative', 'Negative'),
        ('neutral', 'Neutral'),
    ]
    
    name = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'emotions'
        ordering = ['category', 'name']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.category})"


class BurnoutRiskLevel(models.Model):
    """
    Reference table for burnout risk levels with fixed IDs.
    Used to normalize burnout_assessments table.
    IDs: 1=low, 2=medium, 3=high
    """
    SEVERITY_CHOICES = [
        (1, 'Low Risk'),
        (2, 'Medium Risk'),
        (3, 'High Risk'),
    ]
    
    id = models.AutoField(primary_key=True)
    name = models.CharField(
        max_length=20, 
        unique=True,
        choices=[('low', 'Low'), ('medium', 'Medium'), ('high', 'High')]
    )
    severity_order = models.IntegerField(unique=True, help_text="1=low, 2=medium, 3=high")
    display_color = models.CharField(max_length=20, help_text="Hex color for UI (e.g., '#22c55e')")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'burnout_risk_levels'
        ordering = ['severity_order']
        indexes = [
            models.Index(fields=['severity_order']),
        ]
    
    def __str__(self):
        return f"{self.name} (severity: {self.severity_order})"


# ==========================================
# ENHANCED USER PROFILE (MVP Requirements)
# ==========================================

class Company(models.Model):
    """B2B organization using the platform"""
    name = models.CharField(max_length=255)
    industry = models.CharField(max_length=100)
    subscription_tier = models.CharField(max_length=50, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'companies'
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.name
    
    def get_daily_aggregate(self, date):
        """
        Calculate company-wide wellness aggregate for a specific date dynamically
        Returns dict with all aggregate metrics computed on-demand
        """
        from django.db.models import Avg, Count, Q
        
        # Get all check-ins for the date
        checkins = BaselineCheckIn.objects.filter(
            user__company=self,
            checkin_timestamp__date=date
        )
        
        # Basic stats
        total_users = self.employees.filter(is_active=True).count()
        active_users = checkins.values('user').distinct().count()
        
        # Wellness metrics
        wellness_stats = checkins.aggregate(
            avg_energy=Avg('energy_level'),
            avg_stress=Avg('stress_level'),
            total_checkins=Count('id')
        )
        
        # Top emotions (using junction table with proper aggregation)
        emotion_stats = BaselineCheckInEmotion.objects.filter(
            checkin__user__company=self,
            checkin__checkin_timestamp__date=date
        ).values(
            'emotion__name'
        ).annotate(
            count=Count('emotion')
        ).order_by('-count')[:5]
        
        top_emotions = {stat['emotion__name']: stat['count'] for stat in emotion_stats}
        
        # Sentiment distribution
        sentiment_stats = SentimentLog.objects.filter(
            user__company=self,
            logged_at__date=date
        ).aggregate(
            positive=Count('id', filter=Q(sentiment_category='Positive')),
            negative=Count('id', filter=Q(sentiment_category='Negative')),
            neutral=Count('id', filter=Q(sentiment_category='Neutral'))
        )
        
        # Physical activity metrics
        physical_stats = PhysicalActivityMetric.objects.filter(
            user__company=self,
            recorded_at__date=date
        ).aggregate(
            avg_steps=Avg('steps_count'),
            avg_active_minutes=Avg('active_minutes'),
            avg_sleep_minutes=Avg('sleep_minutes')
        )
        
        return {
            'date': date,
            'total_users': total_users,
            'active_users': active_users,
            'participation_rate': round((active_users / total_users * 100), 2) if total_users > 0 else 0,
            'avg_energy_level': round(wellness_stats['avg_energy'], 2) if wellness_stats['avg_energy'] else 0,
            'avg_stress_level': round(wellness_stats['avg_stress'], 2) if wellness_stats['avg_stress'] else 0,
            'top_emotions': top_emotions,
            'sentiment_distribution': sentiment_stats,
            'avg_steps': int(physical_stats['avg_steps']) if physical_stats['avg_steps'] else 0,
            'avg_active_minutes': int(physical_stats['avg_active_minutes']) if physical_stats['avg_active_minutes'] else 0,
            'avg_sleep_hours': round(physical_stats['avg_sleep_minutes'] / 60, 1) if physical_stats['avg_sleep_minutes'] else 0,
        }


class EndUser(models.Model):
    """
    Employee user with MVP-required profile fields
    """
    # Original fields
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='employees')
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_joined = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    last_login = models.DateTimeField(null=True, blank=True)
    
    # MVP Required Fields
    age_range = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        choices=[
            ('18-24', '18-24'),
            ('25-34', '25-34'),
            ('35-44', '35-44'),
            ('45-54', '45-54'),
            ('55+', '55+'),
        ]
    )
    employment_category = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        choices=[
            ('Executive', 'Executive'),
            ('Manager', 'Manager'),
            ('Individual Contributor', 'Individual Contributor'),
            ('Contractor', 'Contractor'),
        ]
    )
    location = models.CharField(max_length=100, blank=True, null=True)  # City, State/Country
    
    gender = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        choices=[
            ('Male', 'Male'),
            ('Female', 'Female'),
            ('Non-binary', 'Non-binary'),
            ('Prefer not to say', 'Prefer not to say'),
        ]
    )
    
    data_consent_agreed = models.BooleanField(default=False)
    data_consent_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    def get_recent_wellness_stats(self, days=7):
        """
        Calculate wellness statistics dynamically for the last N days
        Returns dict with avg_energy, avg_stress, checkin_count
        All computed on-demand from raw data
        """
        from datetime import timedelta
        from django.db.models import Avg, Count
        
        since = timezone.now() - timedelta(days=days)
        stats = self.baseline_checkins.filter(
            checkin_timestamp__gte=since
        ).aggregate(
            avg_energy=Avg('energy_level'),
            avg_stress=Avg('stress_level'),
            checkin_count=Count('id')
        )
        
        # Calculate average wellness score from averages
        avg_wellness = 0
        if stats['avg_energy'] and stats['avg_stress']:
            avg_wellness = round(
                (stats['avg_energy'] * 3.5) + ((10 - stats['avg_stress']) * 3.5) + 30, 
                2
            )
        
        return {
            'avg_energy': round(stats['avg_energy'], 2) if stats['avg_energy'] else 0,
            'avg_stress': round(stats['avg_stress'], 2) if stats['avg_stress'] else 0,
            'checkin_count': stats['checkin_count'],
            'avg_wellness_score': avg_wellness
        }
    
    @staticmethod
    def _calculate_avg_wellness(avg_energy, avg_stress):
        """Helper to calculate wellness score from averages"""
        if not avg_energy or not avg_stress:
            return 0
        return round((avg_energy * 3.5) + ((10 - avg_stress) * 3.5) + 30, 2)


# ==========================================
# BASELINE CHECK-IN (MVP Core Feature)
# ==========================================

class BaselineCheckIn(models.Model):
    """
    MVP-defined daily check-in: Mood (up to 3 emotions via junction table), Energy, Stress
    Stored in TimescaleDB hypertable for efficient time-series queries
    """
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='baseline_checkins')
    checkin_timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    
    # Energy: 1-10 slider
    energy_level = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        null=True,
        blank=True
    )
    
    # Stress: 1-10 slider
    stress_level = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        null=True,
        blank=True
    )
    
    # Optional notes
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'baseline_checkins'
        ordering = ['-checkin_timestamp']
        indexes = [
            models.Index(fields=['user', '-checkin_timestamp']),
            models.Index(fields=['energy_level']),
            models.Index(fields=['stress_level']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.checkin_timestamp.date()}"
    
    @property
    def mood_emotions(self):
        """
        Return list of emotions ordered by position (1st, 2nd, 3rd).
        Fetches from junction table with proper JOIN.
        """
        return [
            bce.emotion.name 
            for bce in self.checkin_emotions.select_related('emotion').order_by('position')
        ]
    
    @property
    def wellness_score(self):
        """Calculate overall wellness score using MVP formula"""
        if self.energy_level is None or self.stress_level is None:
            return None
        
        # Formula: (Energy * 35%) + ((10 - Stress) * 35%) + 30%
        # Normalized to 0-100 scale
        energy_component = self.energy_level * 3.5
        stress_component = (10 - self.stress_level) * 3.5
        return round(energy_component + stress_component + 30, 2)


class BaselineCheckInEmotion(models.Model):
    """
    Junction table linking baseline check-ins to emotions (many-to-many).
    Supports ranking up to 3 emotions per check-in with position field.
    """
    checkin = models.ForeignKey(BaselineCheckIn, on_delete=models.CASCADE, related_name='checkin_emotions')
    emotion = models.ForeignKey(Emotion, on_delete=models.CASCADE, related_name='baseline_checkins')
    position = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        help_text="Rank: 1st, 2nd, or 3rd emotion"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'baseline_checkin_emotions'
        unique_together = [
            ('checkin', 'emotion'),  # Each emotion appears once per check-in
            ('checkin', 'position'),  # Each position (1,2,3) appears once per check-in
        ]
        ordering = ['checkin', 'position']
        indexes = [
            models.Index(fields=['checkin', 'position']),
            models.Index(fields=['emotion']),
        ]
    
    def __str__(self):
        return f"{self.checkin.user.email} - {self.emotion.name} (#{self.position})"


# ==========================================
# RAW BEHAVIORAL DATA (Columnar Storage)
# ==========================================

class PhysicalActivityMetric(models.Model):
    """
    Time-series physical activity data from wearables
    TimescaleDB hypertable for efficient columnar storage
    """
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='physical_metrics')
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)
    
    # Raw metrics
    steps_count = models.IntegerField(default=0)
    calories_burned = models.IntegerField(default=0)
    heart_rate_bpm = models.IntegerField(null=True, blank=True)
    active_minutes = models.IntegerField(default=0)
    distance_meters = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    sleep_minutes = models.IntegerField(null=True, blank=True)
    
    # Source tracking
    data_source = models.CharField(
        max_length=50,
        choices=[
            ('Fitbit', 'Fitbit'),
            ('Apple Watch', 'Apple Watch'),
            ('Google Fit', 'Google Fit'),
            ('Manual', 'Manual Entry'),
        ],
        default='Manual'
    )

    class Meta:
        db_table = 'physical_activity_metrics'
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['user', '-recorded_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.recorded_at.date()}"


class WaterIntakeLog(models.Model):
    """
    Time-series water intake data for hydration monitoring.
    TimescaleDB hypertable for efficient columnar storage.
    """
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='water_intake_logs')
    recorded_at = models.DateTimeField(default=timezone.now, db_index=True)

    # Intake measurement (millilitres per entry)
    amount_ml = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(5000)],
    )

    # Source tracking (mirrors PhysicalActivityMetric)
    data_source = models.CharField(
        max_length=50,
        choices=[
            ('Fitbit', 'Fitbit'),
            ('Apple Watch', 'Apple Watch'),
            ('Google Fit', 'Google Fit'),
            ('Manual', 'Manual Entry'),
        ],
        default='Manual',
    )

    class Meta:
        db_table = 'water_intake_logs'
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['user', '-recorded_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.amount_ml}ml - {self.recorded_at.date()}"


# ==========================================
# WELLNESS SENTIMENT TRACKING
# ==========================================

class SentimentLog(models.Model):
    """
    Emotional sentiment tracking over time
    Supports AI-powered sentiment analysis from various sources
    """
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='sentiment_logs')
    logged_at = models.DateTimeField(default=timezone.now, db_index=True)
    
    # Sentiment analysis
    SENTIMENT_CHOICES = [
        ('Positive', 'Positive'),
        ('Negative', 'Negative'),
        ('Neutral', 'Neutral'),
        ('Mixed', 'Mixed'),
    ]
    sentiment_category = models.CharField(max_length=30, choices=SENTIMENT_CHOICES)
    sentiment_score = models.DecimalField(
        max_digits=3, 
        decimal_places=2,
        validators=[MinValueValidator(-1.0), MaxValueValidator(1.0)],
        help_text="Sentiment score from -1.0 (very negative) to 1.0 (very positive)"
    )
    
    # Context
    TRIGGER_SOURCE_CHOICES = [
        ('daily_checkin', 'Daily Check-in'),
        ('journal_entry', 'Journal Entry'),
        ('chat_session', 'AI Chat Session'),
        ('community_post', 'Community Post'),
    ]
    trigger_source = models.CharField(max_length=50, choices=TRIGGER_SOURCE_CHOICES)
    trigger_id = models.IntegerField(null=True, blank=True, help_text="ID of source record")
    
    # Text content snippet
    content_snippet = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'sentiment_logs'
        ordering = ['-logged_at']
        indexes = [
            models.Index(fields=['user', '-logged_at']),
            models.Index(fields=['sentiment_category']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.sentiment_category} ({self.logged_at.date()})"
    
    @property
    def emotions(self):
        """
        Return list of detected emotions ordered by confidence score.
        Fetches from junction table with proper JOIN.
        """
        return [
            sle.emotion.name 
            for sle in self.sentiment_emotions.select_related('emotion').order_by('-confidence_score')
        ]


class SentimentLogEmotion(models.Model):
    """
    Junction table linking sentiment logs to emotions (many-to-many).
    Includes AI confidence score for each detected emotion.
    """
    sentiment_log = models.ForeignKey(SentimentLog, on_delete=models.CASCADE, related_name='sentiment_emotions')
    emotion = models.ForeignKey(Emotion, on_delete=models.CASCADE, related_name='sentiment_logs')
    confidence_score = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score from 0.0 to 1.0"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'sentiment_log_emotions'
        unique_together = [('sentiment_log', 'emotion')]
        ordering = ['sentiment_log', '-confidence_score']
        indexes = [
            models.Index(fields=['sentiment_log', '-confidence_score']),
            models.Index(fields=['emotion']),
        ]
    
    def __str__(self):
        return f"{self.sentiment_log.user.email} - {self.emotion.name} ({self.confidence_score})"


# ==========================================
# BURNOUT RISK TRACKING
# ==========================================

class BurnoutAssessment(models.Model):
    """
    Time-series burnout risk assessments for proportion graphs.
    Supports self-reported, AI-generated, or manager-assigned assessments.
    Stored in TimescaleDB hypertable for efficient time-series queries.
    """
    user = models.ForeignKey(EndUser, on_delete=models.CASCADE, related_name='burnout_assessments')
    assessed_at = models.DateTimeField(default=timezone.now, db_index=True)
    
    # Risk level (normalized FK to reference table)
    risk_level = models.ForeignKey(
        BurnoutRiskLevel,
        on_delete=models.RESTRICT,
        related_name='assessments',
        help_text="Burnout risk level: 1=low, 2=medium, 3=high"
    )
    
    # Assessment source
    SOURCE_CHOICES = [
        ('self_reported', 'Self-Reported'),
        ('ai_generated', 'AI-Generated'),
        ('manager_assigned', 'Manager-Assigned'),
    ]
    assessment_source = models.CharField(max_length=30, choices=SOURCE_CHOICES)
    
    # Optional AI confidence score
    confidence_score = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score from 0.0 to 1.0 (only for AI-generated assessments)"
    )
    
    # Optional notes
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'burnout_assessments'
        ordering = ['-assessed_at']
        indexes = [
            models.Index(fields=['user', '-assessed_at']),
            models.Index(fields=['risk_level']),
            models.Index(fields=['assessment_source']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.risk_level.name} ({self.assessed_at.date()})"


# ==========================================
# AGGREGATED METRICS (Computed Dynamically)
# ==========================================

# NOTE: No aggregate storage tables - all metrics calculated on-demand
# Use Django aggregation queries or database views for performance
# See mvp_views.py for dynamic aggregate calculation examples


# ==========================================
# PRESERVED MODELS (From Original Schema)
# ==========================================

# Keep these models for backward compatibility
# They can coexist with new MVP models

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
# ANALYTICS AGGREGATES (For Dashboard)
# ==========================================

class DailyWellnessMetric(models.Model):
    """
    Aggregated daily wellness metrics for a company
    Used for dashboard display and analytics
    """
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    date = models.DateField(db_index=True)
    engagement_score = models.FloatField(null=True, blank=True)
    sentiment_score = models.FloatField(null=True, blank=True)
    response_count = models.IntegerField(default=0)

    class Meta:
        db_table = 'daily_wellness_metrics'
        unique_together = ('company', 'date')
        ordering = ['-date']
        indexes = [
            models.Index(fields=['company', '-date']),
        ]

    def __str__(self):
        return f"{self.company.name} - {self.date}"
