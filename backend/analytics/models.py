from django.db import models

class Company(models.Model):
    name = models.CharField(max_length=255)
    industry = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class DailyWellnessMetric(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    date = models.DateField()
    engagement_score = models.FloatField()
    sentiment_score = models.FloatField()
    response_count = models.IntegerField(default=0)

    class Meta:
        db_table = 'daily_wellness_metrics'
        unique_together = ('company', 'date')