from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class UserProfile(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    height = models.FloatField(default=170.0, help_text="Height in cm")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    birth_date = models.DateField(null=True, blank=True)
    water_goal = models.IntegerField(default=2000, help_text="Daily water goal in ml")
    step_goal = models.IntegerField(default=10000, help_text="Daily step goal")
    sleep_goal = models.FloatField(default=8.0, help_text="Daily sleep goal in hours")
    weight_goal = models.FloatField(null=True, blank=True, help_text="Target weight in kg")

    def __str__(self):
        return f"{self.user.username}'s Profile"

    @property
    def bmi(self):
        latest_log = DailyHealthLog.objects.filter(user=self.user, weight__isnull=False).order_by('-date').first()
        if latest_log and latest_log.weight and self.height:
            height_m = self.height / 100.0
            return round(latest_log.weight / (height_m ** 2), 2)
        return None

    @property
    def bmi_status(self):
        val = self.bmi
        if val is None:
            return "N/A"
        if val < 18.5:
            return "Underweight"
        elif val < 25:
            return "Normal weight"
        elif val < 30:
            return "Overweight"
        else:
            return "Obese"


class DailyHealthLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.localdate)
    weight = models.FloatField(null=True, blank=True, help_text="Weight in kg")
    water_intake = models.IntegerField(default=0, help_text="Water intake in ml")
    sleep_duration = models.FloatField(default=0.0, help_text="Sleep duration in hours")
    steps = models.IntegerField(default=0, help_text="Step count")

    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} Log - {self.date}"
