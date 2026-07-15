from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from .models import UserProfile, DailyHealthLog

class HealthTrackerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password123')
        
    def test_profile_creation_signal(self):
        """Test that a UserProfile is automatically created when a User is created."""
        self.assertIsNotNone(self.user.profile)
        self.assertEqual(self.user.profile.height, 170.0)

    def test_bmi_calculation(self):
        """Test BMI calculation and BMI status categorization."""
        profile = self.user.profile
        profile.height = 180.0  # 1.8 meters
        profile.save()

        # Create a log entry with weight 72 kg
        # BMI = 72 / (1.8^2) = 72 / 3.24 = 22.22
        log = DailyHealthLog.objects.create(
            user=self.user,
            date=timezone.localdate(),
            weight=72.0,
            water_intake=1500,
            sleep_duration=7.5,
            steps=8000
        )
        
        self.assertEqual(profile.bmi, 22.22)
        self.assertEqual(profile.bmi_status, "Normal weight")

        # Let's test overweight status with weight 90 kg
        # BMI = 90 / 3.24 = 27.78
        log.weight = 90.0
        log.save()
        
        self.assertEqual(profile.bmi, 27.78)
        self.assertEqual(profile.bmi_status, "Overweight")
