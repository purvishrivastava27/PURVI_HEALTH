from django.contrib import admin
from .models import UserProfile, DailyHealthLog

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'height', 'gender', 'water_goal', 'step_goal', 'sleep_goal')
    search_fields = ('user__username', 'gender')

@admin.register(DailyHealthLog)
class DailyHealthLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'weight', 'water_intake', 'sleep_duration', 'steps')
    list_filter = ('date', 'user')
    search_fields = ('user__username', 'date')
