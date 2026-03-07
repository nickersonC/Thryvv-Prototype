"""
API serializers for MVP baseline check-in functionality
Updated for normalized emotions with junction tables
"""

from rest_framework import serializers
from .models import (
    Emotion,
    Company,
    BaselineCheckIn,
    BaselineCheckInEmotion,
    SentimentLog,
    SentimentLogEmotion,
    EndUser,
    BurnoutAssessment,
    BurnoutRiskLevel
)


class EmotionSerializer(serializers.ModelSerializer):
    """
    Serializer for emotion reference data
    """
    class Meta:
        model = Emotion
        fields = ['id', 'name', 'category', 'is_active']


class CompanySerializer(serializers.ModelSerializer):
    """Serializer for company dropdown/auth selection."""

    class Meta:
        model = Company
        fields = ['id', 'name', 'industry', 'subscription_tier']


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for EndUser profile data
    """
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = EndUser
        fields = [
            'id',
            'company',
            'company_name',
            'email',
            'first_name',
            'last_name',
            'date_joined',
            'last_login',
            'is_active',
            'age_range',
            'employment_category',
            'location',
            'gender',
            'data_consent_agreed',
            'data_consent_date',
        ]
        read_only_fields = ['id', 'company_name']


class BurnoutRiskLevelSerializer(serializers.ModelSerializer):
    """
    Serializer for burnout risk level reference data
    """
    class Meta:
        model = BurnoutRiskLevel
        fields = ['id', 'name', 'severity_order', 'display_color']
        read_only_fields = ['id']


class BaselineCheckInEmotionSerializer(serializers.ModelSerializer):
    """
    Serializer for check-in emotion junction (includes position)
    """
    emotion_name = serializers.CharField(source='emotion.name', read_only=True)
    emotion_category = serializers.CharField(source='emotion.category', read_only=True)
    
    class Meta:
        model = BaselineCheckInEmotion
        fields = ['id', 'emotion', 'emotion_name', 'emotion_category', 'position']


class BaselineCheckInSerializer(serializers.ModelSerializer):
    """
    Serializer for MVP baseline check-in
    Validates mood (up to 3 emotions via junction table), energy (1-10), stress (1-10)
    """
    mood_emotions = serializers.SerializerMethodField()
    checkin_emotions = BaselineCheckInEmotionSerializer(many=True, read_only=True)
    wellness_score = serializers.ReadOnlyField()
    
    # Write-only fields for creating check-in with emotions
    emotion_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        max_length=3,
        help_text="Array of 1-3 emotion IDs to associate with check-in"
    )
    
    class Meta:
        model = BaselineCheckIn
        fields = [
            'id',
            'user',
            'checkin_timestamp',
            'checkin_emotions',  # Full junction data with position
            'mood_emotions',  # Simple array of emotion names
            'emotion_ids',  # Write-only for creating
            'energy_level',
            'stress_level',
            'wellness_score',  # Computed score
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'checkin_timestamp', 'created_at', 'wellness_score']
    
    def get_mood_emotions(self, obj):
        """Return array of emotion names ordered by position"""
        return obj.mood_emotions
    
    def create(self, validated_data):
        """Create check-in and associated emotions"""
        emotion_ids = validated_data.pop('emotion_ids', [])
        checkin = BaselineCheckIn.objects.create(**validated_data)
        
        # Create junction records with position
        for position, emotion_id in enumerate(emotion_ids, start=1):
            BaselineCheckInEmotion.objects.create(
                checkin=checkin,
                emotion_id=emotion_id,
                position=position
            )
        
        return checkin
    
    def validate(self, data):
        """Ensure at least energy and stress are provided"""
        if not data.get('energy_level'):
            raise serializers.ValidationError("Energy level is required (1-10)")
        if not data.get('stress_level'):
            raise serializers.ValidationError("Stress level is required (1-10)")
        
        # At least one emotion should be selected
        emotion_ids = data.get('emotion_ids', [])
        if len(emotion_ids) == 0:
            raise serializers.ValidationError("At least one emotion is required (up to 3)")
        if len(emotion_ids) > 3:
            raise serializers.ValidationError("Maximum 3 emotions allowed")
        
        # Validate emotion IDs exist
        if emotion_ids:
            valid_emotion_ids = set(Emotion.objects.filter(
                id__in=emotion_ids,
                is_active=True
            ).values_list('id', flat=True))
            
            invalid_ids = set(emotion_ids) - valid_emotion_ids
            if invalid_ids:
                raise serializers.ValidationError(
                    f"Invalid or inactive emotion IDs: {invalid_ids}"
                )


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for MVP user profile with demographics
    """
    class Meta:
        model = EndUser
        fields = [
            'id',
            'email',
            'first_name',
            'last_name',
            'company',
            # MVP Required Fields
            'age_range',
            'employment_category',
            'location',
            'gender',
            'data_consent_agreed',
            'data_consent_date',
            # Metadata
            'date_joined',
            'is_active',
            'last_login',
        ]
        read_only_fields = ['id', 'date_joined', 'last_login']
    
    def validate_data_consent_agreed(self, value):
        """Require consent to be true"""
        if not value:
            raise serializers.ValidationError("Data consent must be agreed to use the platform")
        return value

class SentimentLogEmotionSerializer(serializers.ModelSerializer):
    """
    Serializer for sentiment log emotion junction (includes confidence)
    """
    emotion_name = serializers.CharField(source='emotion.name', read_only=True)
    emotion_category = serializers.CharField(source='emotion.category', read_only=True)
    
    class Meta:
        model = SentimentLogEmotion
        fields = ['id', 'emotion', 'emotion_name', 'emotion_category', 'confidence_score']


class SentimentLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AI-powered sentiment tracking
    """
    emotions = serializers.SerializerMethodField()
    sentiment_emotions = SentimentLogEmotionSerializer(many=True, read_only=True)
    
    class Meta:
        model = SentimentLog
        fields = [
            'id',
            'user',
            'logged_at',
            'sentiment_category',
            'sentiment_score',
            'sentiment_emotions',  # Full junction data with confidence
            'emotions',  # Simple array of emotion names
            'trigger_source',
            'trigger_id',
            'content_snippet',
        ]
        read_only_fields = ['id', 'logged_at']
    
    def get_emotions(self, obj):
        """Return array of emotion names ordered by confidence"""
        return obj.emotions

class DailyAggregateSerializer(serializers.Serializer):
    """
    Serializer for company-level daily wellness aggregates
    All data computed dynamically - no database storage
    """
    date = serializers.DateField()
    company_name = serializers.CharField()
    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    participation_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    avg_energy_level = serializers.DecimalField(max_digits=4, decimal_places=2)
    avg_stress_level = serializers.DecimalField(max_digits=4, decimal_places=2)
    top_emotions = serializers.DictField()
    sentiment_distribution = serializers.DictField()
    avg_steps = serializers.IntegerField()
    avg_active_minutes = serializers.IntegerField()
    avg_sleep_hours = serializers.DecimalField(max_digits=4, decimal_places=1)


class CheckInSummarySerializer(serializers.Serializer):
    """
    Summary serializer for user's recent check-ins
    """
    latest_checkin = BaselineCheckInSerializer(read_only=True)
    weekly_avg_energy = serializers.DecimalField(max_digits=4, decimal_places=2)
    weekly_avg_stress = serializers.DecimalField(max_digits=4, decimal_places=2)
    total_checkins = serializers.IntegerField()
    top_mood_emotion = serializers.CharField()


class BurnoutAssessmentSerializer(serializers.ModelSerializer):
    """
    Serializer for burnout risk assessments.
    Writes using risk_level_id (integer FK), reads with nested risk_level details.
    """
    risk_level_id = serializers.PrimaryKeyRelatedField(
        queryset=BurnoutRiskLevel.objects.all(),
        source='risk_level',
        write_only=True,
        help_text="Risk level ID: 1=low, 2=medium, 3=high"
    )
    risk_level = BurnoutRiskLevelSerializer(read_only=True)
    
    class Meta:
        model = BurnoutAssessment
        fields = [
            'id',
            'user',
            'assessed_at',
            'risk_level_id',  # Write-only for creating/updating
            'risk_level',     # Read-only nested details for display
            'assessment_source',
            'confidence_score',
            'notes',
            'created_at',
        ]
        read_only_fields = ['id', 'assessed_at', 'created_at']
    
    def validate(self, data):
        """Validate risk level and confidence score consistency"""
        assessment_source = data.get('assessment_source')
        confidence_score = data.get('confidence_score')
        
        # AI-generated assessments should have confidence score
        if assessment_source == 'ai_generated' and confidence_score is None:
            raise serializers.ValidationError(
                "AI-generated assessments require a confidence_score"
            )
        
        # Non-AI assessments shouldn't have confidence score
        if assessment_source != 'ai_generated' and confidence_score is not None:
            raise serializers.ValidationError(
                "Only AI-generated assessments can have a confidence_score"
            )
        
        return data


class BurnoutProportionSerializer(serializers.Serializer):
    """
    Serializer for burnout risk proportion data for graphs
    """
    date = serializers.DateField()
    low_count = serializers.IntegerField()
    medium_count = serializers.IntegerField()
    high_count = serializers.IntegerField()
    total_count = serializers.IntegerField()
    low_percentage = serializers.DecimalField(max_digits=5, decimal_places=2)
    medium_percentage = serializers.DecimalField(max_digits=5, decimal_places=2)
    high_percentage = serializers.DecimalField(max_digits=5, decimal_places=2)
