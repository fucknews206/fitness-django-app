from django.db import models
from django.contrib.auth.models import User

# This is the UserProfile model. It extends the default Django User model.
# By using a OneToOneField, we link each UserProfile exactly to one Django User.
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(null=True, blank=True)
    height = models.FloatField(null=True, blank=True, help_text="Height in cm")
    weight = models.FloatField(null=True, blank=True, help_text="Weight in kg")
    
    GOAL_CHOICES = [
        ('muscle', 'Build Muscle'),
        ('weight_loss', 'Weight Loss'),
        ('flexibility', 'Flexibility'),
        ('endurance', 'Endurance'),
    ]
    goal = models.CharField(max_length=20, choices=GOAL_CHOICES, default='muscle', help_text="User's fitness goal")

    def __str__(self):
        return f"{self.user.username}'s Profile"
