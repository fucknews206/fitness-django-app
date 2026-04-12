from django.db import models
from django.contrib.auth.models import User

# WorkoutCategory allows us to categorize workouts (e.g., Strength, Cardio, Flexibility)
class WorkoutCategory(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "Workout Categories"

    def __str__(self):
        return self.name

# Workout model represents a single exercise session by a user.
class Workout(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workouts')
    category = models.ForeignKey(WorkoutCategory, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=200, help_text="E.g., Bench Press, Morning Run")
    duration = models.PositiveIntegerField(help_text="Duration in minutes")
    calories_burned = models.PositiveIntegerField(help_text="Estimated calories burned", null=True, blank=True)
    notes = models.TextField(blank=True, help_text="Additional workout details")
    date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} on {self.date}"

# Challenge System Models
class Exercise(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    image = models.CharField(max_length=100, help_text="Image filename in static/images/", blank=True)
    duration = models.PositiveIntegerField(null=True, blank=True, help_text="Duration in seconds")
    reps = models.PositiveIntegerField(null=True, blank=True, help_text="Number of reps")
    exercise_type = models.CharField(max_length=50, help_text="e.g., Strength, Cardio Warm-up")

    def __str__(self):
        return self.name

class WorkoutPlan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_plans')
    date = models.DateField(auto_now_add=True)
    exercises = models.ManyToManyField(Exercise)
    name = models.CharField(max_length=100, default="Today's Workout")

    def __str__(self):
        return f"{self.name} - {self.date}"

class WorkoutSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_sessions')
    workout_plan = models.ForeignKey(WorkoutPlan, on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)
    total_calories = models.PositiveIntegerField(default=0)
    total_duration = models.PositiveIntegerField(default=0) # in seconds

    def __str__(self):
        return f"Session for {self.workout_plan.name} on {self.date}"

class ExerciseProgress(models.Model):
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name='exercises_progress')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    order = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)
    time_spent = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.exercise.name} in Session {self.session.id}"
