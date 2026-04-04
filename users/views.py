from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm
from .models import UserProfile
from workouts.models import Workout, WorkoutSession, ExerciseProgress
from health.models import HealthMetric, NutritionLog, FoodItem
from django.db.models import Sum, Count, Q
from django.utils import timezone
import datetime
import json

def home(request):
    if request.user.is_authenticated:
        return redirect('login_redirect')
    return render(request, 'users/home.html')

@login_required
def login_redirect(request):
    if request.user.is_superuser or request.user.is_staff:
        return redirect('admin_dashboard')
    else:
        return redirect('dashboard')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Create a user profile automatically
            goal = form.cleaned_data.get('goal', 'muscle')
            UserProfile.objects.create(user=user, goal=goal)
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    return render(request, 'users/register.html', {'form': form})

@login_required
def profile(request):
    # Ensure profile exists
    if not hasattr(request.user, 'userprofile'):
        UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=request.user.userprofile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'Your profile has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.userprofile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'users/profile.html', context)

@login_required
def dashboard(request):
    # Use WorkoutSession for more accurate completion tracking
    workouts = WorkoutSession.objects.filter(user=request.user, completed=True).annotate(
        exercises_count=Count('exercises_progress', filter=Q(exercises_progress__completed=True))
    ).order_by('-date')[:5]
    total_workouts = WorkoutSession.objects.filter(user=request.user, completed=True).count()
    total_calories = WorkoutSession.objects.filter(user=request.user, completed=True).aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
    total_duration = WorkoutSession.objects.filter(user=request.user, completed=True).aggregate(Sum('total_duration'))['total_duration__sum'] or 0
    
    latest_metric = HealthMetric.objects.filter(user=request.user).first()
    
    # Calculate BMI if weight and height are present
    bmi = None
    if latest_metric and latest_metric.weight and hasattr(request.user, 'userprofile') and request.user.userprofile.height:
        height_m = request.user.userprofile.height / 100
        bmi = round(latest_metric.weight / (height_m * height_m), 1)

    # Reminder System
    today = timezone.now().date()
    pending_workout = not WorkoutSession.objects.filter(user=request.user, date__date=today, completed=True).exists()

    # Daily Metrics
    daily_calories_burned = WorkoutSession.objects.filter(user=request.user, completed=True, date__date=today).aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
    daily_calories_consumed = NutritionLog.objects.filter(user=request.user, date=today).aggregate(Sum('calories'))['calories__sum'] or 0
    daily_duration_seconds = WorkoutSession.objects.filter(user=request.user, completed=True, date__date=today).aggregate(Sum('total_duration'))['total_duration__sum'] or 0
    daily_exercises = ExerciseProgress.objects.filter(session__user=request.user, session__date__date=today, completed=True).count()
    
    # 7-day Historical Arrays
    chart_labels = []
    calories_burned_data = []
    calories_consumed_data = []
    weight_data = []
    consistency_data = []

    for i in range(6, -1, -1):
        d = today - datetime.timedelta(days=i)
        chart_labels.append(d.strftime('%a'))
        
        cals_b = WorkoutSession.objects.filter(user=request.user, completed=True, date__date=d).aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
        calories_burned_data.append(cals_b)
        
        cals_c = NutritionLog.objects.filter(user=request.user, date=d).aggregate(Sum('calories'))['calories__sum'] or 0
        calories_consumed_data.append(cals_c)
        
        w_metric = HealthMetric.objects.filter(user=request.user, date=d).last()
        if w_metric and w_metric.weight:
            weight_data.append(w_metric.weight)
        else:
            if weight_data:
                weight_data.append(weight_data[-1])
            else:
                last_known = HealthMetric.objects.filter(user=request.user, date__lte=d, weight__isnull=False).order_by('-date').first()
                weight_data.append(last_known.weight if last_known else None)
                
        has_workout = WorkoutSession.objects.filter(user=request.user, completed=True, date__date=d).exists()
        consistency_data.append(100 if has_workout else 0)

    # --- Weekly Progress ---
    week_start = today - datetime.timedelta(days=today.weekday())  # Monday of current week
    weekly_workouts_done = WorkoutSession.objects.filter(
        user=request.user, completed=True, date__date__gte=week_start
    ).count()
    weekly_total = 7
    weekly_pct = round((weekly_workouts_done / weekly_total) * 100)

    # --- Today's Summary & Nutrition Insight ---
    goal = getattr(getattr(request.user, 'userprofile', None), 'goal', 'muscle')
    
    base_bmr = 2000
    if goal == 'weight_loss':
        adjusted_base = base_bmr - 300
    elif goal == 'muscle':
        adjusted_base = base_bmr + 300
    else:  # endurance, flexibility, etc.
        adjusted_base = base_bmr
    target_calories = adjusted_base + daily_calories_burned
        
    remaining_calories = max(0, target_calories - daily_calories_consumed)
    
    completed_today = not pending_workout

    # --- Streak Calculation ---
    streak = 0
    temp_date = today
    if WorkoutSession.objects.filter(user=request.user, completed=True, date__date=temp_date).exists():
        streak += 1
        temp_date -= datetime.timedelta(days=1)
        while WorkoutSession.objects.filter(user=request.user, completed=True, date__date=temp_date).exists():
            streak += 1
            temp_date -= datetime.timedelta(days=1)
    else:
        temp_date -= datetime.timedelta(days=1)
        if WorkoutSession.objects.filter(user=request.user, completed=True, date__date=temp_date).exists():
            streak += 1
            temp_date -= datetime.timedelta(days=1)
            while WorkoutSession.objects.filter(user=request.user, completed=True, date__date=temp_date).exists():
                streak += 1
                temp_date -= datetime.timedelta(days=1)

    # --- Today's Workout Details ---
    from workouts.models import WorkoutPlan
    plan = WorkoutPlan.objects.filter(user=request.user, date=today).first()
    workout_name = plan.name if plan else "Today's Challenge"
    workout_duration_minutes = 25
    workout_calories_estimate = 350
    if plan:
        all_items = list(plan.exercises.all()) + list(plan.custom_workouts.all())
        if all_items:
            total_secs = 0
            for item in all_items:
                if hasattr(item, 'notes'):
                    total_secs += (item.duration or 0) * 60
                else:
                    total_secs += item.duration or 30
            workout_duration_minutes = max(1, total_secs // 60)

    # --- Motivation Logic ---

    # Goal-specific tip
    goal_messages = {
        'weight_loss': "Consistency is key for weight loss — you're doing great!",
        'muscle':      "Intensity builds muscle — push harder every session!",
        'flexibility': "Regular practice is everything for flexibility — stay disciplined!",
        'endurance':   "Endurance is built rep by rep — never skip a day!",
    }
    goal_tip = goal_messages.get(goal, "Stay consistent and trust the process!")

    # Activity-based dynamic motivation
    completed_today = not pending_workout
    if completed_today and weekly_workouts_done >= 5:
        motivation_msg = "Amazing consistency! You're on fire this week 🔥"
        motivation_icon = "fa-fire"
        motivation_color = "#cbff00"
    elif completed_today:
        motivation_msg = "Great job completing today's workout! Keep it up 💪"
        motivation_icon = "fa-circle-check"
        motivation_color = "#22c55e"
    elif weekly_workouts_done >= 4:
        motivation_msg = "Strong week! Finish it strong with today's workout 🎯"
        motivation_icon = "fa-bullseye"
        motivation_color = "#3b82f6"
    elif weekly_workouts_done == 0:
        motivation_msg = "Let's get started — your first workout this week awaits! 🚀"
        motivation_icon = "fa-rocket"
        motivation_color = "#f97316"
    else:
        motivation_msg = "You've missed a few days — let's get back on track!"
        motivation_icon = "fa-arrow-rotate-left"
        motivation_color = "#f97316"

    context = {
        'workouts': workouts,
        'total_workouts': total_workouts,
        'total_calories': total_calories,
        'total_duration_seconds': total_duration,

        'daily_calories_burned': daily_calories_burned,
        'daily_calories_consumed': daily_calories_consumed,
        'daily_duration_seconds': daily_duration_seconds,
        'daily_duration_minutes': daily_duration_seconds // 60,
        'daily_exercises': daily_exercises,

        'latest_metric': latest_metric,
        'bmi': bmi,
        'pending_workout': pending_workout,
        
        # Today's Summary
        'target_calories': target_calories,
        'remaining_calories': remaining_calories,

        # Today's Workout Hero
        'workout_name': workout_name,
        'workout_duration_minutes': workout_duration_minutes,
        'workout_calories_estimate': workout_calories_estimate,

        # Weekly progress
        'streak': streak,
        'weekly_workouts_done': weekly_workouts_done,
        'weekly_total': weekly_total,
        'weekly_pct': weekly_pct,

        # Motivation
        'motivation_msg': motivation_msg,
        'motivation_icon': motivation_icon,
        'motivation_color': motivation_color,
        'goal_tip': goal_tip,

        # Charts
        'chart_labels': json.dumps(chart_labels),
        'calories_burned_data': json.dumps(calories_burned_data),
        'calories_consumed_data': json.dumps(calories_consumed_data),
        'weight_data': json.dumps(weight_data),
        'consistency_data': json.dumps(consistency_data),
    }
    return render(request, 'users/dashboard.html', context)

