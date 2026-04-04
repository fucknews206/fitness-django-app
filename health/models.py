from django.db import models
from django.contrib.auth.models import User

# HealthMetric tracks daily health data for users.
class HealthMetric(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='health_metrics')
    weight = models.FloatField(null=True, blank=True, help_text="Weight in kg")
    steps = models.PositiveIntegerField(null=True, blank=True, help_text="Number of steps")
    water_intake = models.FloatField(null=True, blank=True, help_text="Water intake in liters")
    sleep_hours = models.FloatField(null=True, blank=True, help_text="Hours of sleep")
    date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"Health Metrics for {self.user.username} on {self.date}"

class NutritionLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='nutrition_logs')
    date = models.DateField(auto_now_add=True)
    meal_name = models.CharField(max_length=100, blank=True, help_text="Optional name, e.g., Breakfast, Chicken Salad")
    calories = models.PositiveIntegerField(help_text="Calories consumed")

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} - {self.meal_name} - {self.calories} kcal"

class FoodItem(models.Model):
    name = models.CharField(max_length=100)
    calories = models.PositiveIntegerField(help_text="Calories per serving")
    protein = models.PositiveIntegerField(default=0, help_text="Protein in grams")
    carbs = models.PositiveIntegerField(default=0, help_text="Carbs in grams")
    fat = models.PositiveIntegerField(default=0, help_text="Fat in grams")
    image_url = models.URLField(blank=True, null=True, help_text="Image URL")
    
    def __str__(self):
        return f"{self.name} ({self.calories} kcal)"
