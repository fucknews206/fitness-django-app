from django import forms
from .models import HealthMetric, NutritionLog

class HealthMetricForm(forms.ModelForm):
    class Meta:
        model = HealthMetric
        fields = ['weight', 'steps', 'water_intake', 'sleep_hours']

class NutritionLogForm(forms.ModelForm):
    class Meta:
        model = NutritionLog
        fields = ['meal_name', 'calories']
