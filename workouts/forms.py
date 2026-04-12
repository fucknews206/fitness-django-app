from django import forms
from .models import Workout

class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = ['category', 'name', 'duration', 'calories_burned', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
