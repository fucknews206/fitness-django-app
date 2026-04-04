from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
import datetime
import json
from .models import HealthMetric, NutritionLog, FoodItem
from .forms import HealthMetricForm, NutritionLogForm
from workouts.models import WorkoutSession

@login_required
def progress(request):
    metrics = HealthMetric.objects.filter(user=request.user).order_by('-date')
    # For charts, we could pass JSON or just data lists
    weights = [m.weight for m in metrics if m.weight is not None]
    dates = [m.date.strftime('%Y-%m-%d') for m in metrics if m.weight is not None]

    context = {
        'metrics': metrics,
        'weight_data': list(reversed(weights)),
        'date_data': list(reversed(dates)),
    }
    return render(request, 'health/progress.html', context)

@login_required
def add_metric(request):
    if request.method == 'POST':
        form = HealthMetricForm(request.POST)
        if form.is_valid():
            metric = form.save(commit=False)
            metric.user = request.user
            metric.save()
            messages.success(request, 'Health metric logged!')
            return redirect('progress')
    else:
        form = HealthMetricForm()
    return render(request, 'health/metric_form.html', {'form': form})

@login_required
def log_nutrition(request):
    if request.method == 'POST':
        form = NutritionLogForm(request.POST)
        if form.is_valid():
            log = form.save(commit=False)
            log.user = request.user
            log.save()
            messages.success(request, 'Nutrition logged successfully!')
            return redirect('nutrition_dashboard')
    else:
        form = NutritionLogForm()
    return render(request, 'health/nutrition_form.html', {'form': form})

@login_required
def nutrition_dashboard(request):
    today = timezone.now().date()
    
    # 1. Daily Metrics
    daily_calories_burned = WorkoutSession.objects.filter(user=request.user, completed=True, date__date=today).aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
    daily_calories_consumed = NutritionLog.objects.filter(user=request.user, date=today).aggregate(Sum('calories'))['calories__sum'] or 0
    
    # 2. Calculate Recommendation
    goal = request.user.userprofile.goal if hasattr(request.user, 'userprofile') else 'muscle'
    base_bmr = 2000
    if goal == 'weight_loss':
        target_calories = base_bmr + daily_calories_burned - 400
        suggestion = "Goal: Weight Loss -> Keep intake slightly below your total burn. You have burned high calories recently, but maintain a deficit." if daily_calories_burned > 300 else "Goal: Weight Loss -> Keep intake below your total burn."
    elif goal == 'endurance' or goal == 'flexibility':
        target_calories = base_bmr + daily_calories_burned
        suggestion = "Goal: Maintenance -> Balance your intake carefully with your daily burn to sustain performance."
    else: # muscle
        target_calories = base_bmr + daily_calories_burned + 400
        suggestion = "Goal: Muscle Gain -> Aim for a calorie surplus! Since you burned calories today, make sure to eat even more to fuel growth." if daily_calories_burned > 0 else "Goal: Muscle Gain -> Aim for a calorie surplus."
        
    remaining_calories = max(0, target_calories - daily_calories_consumed)
    
    # Suggest 3 foods that fit within the remaining calories!
    food_suggestions = FoodItem.objects.filter(calories__lte=remaining_calories).order_by('-calories')[:3]
        
    recent_nutrition = NutritionLog.objects.filter(user=request.user).order_by('-date')[:10]
    
    # 3. Chart Data (Consumed vs Burned array)
    chart_labels = []
    calories_burned_data = []
    calories_consumed_data = []

    for i in range(6, -1, -1):
        d = today - datetime.timedelta(days=i)
        chart_labels.append(d.strftime('%a'))
        cals_b = WorkoutSession.objects.filter(user=request.user, completed=True, date__date=d).aggregate(Sum('calories_burned'))['calories_burned__sum'] or 0
        calories_burned_data.append(cals_b)
        cals_c = NutritionLog.objects.filter(user=request.user, date=d).aggregate(Sum('calories'))['calories__sum'] or 0
        calories_consumed_data.append(cals_c)

    context = {
        'daily_calories_burned': daily_calories_burned,
        'daily_calories_consumed': daily_calories_consumed,
        'target_calories': target_calories,
        'remaining_calories': remaining_calories,
        'food_suggestions': food_suggestions,
        'suggestion': suggestion,
        'goal_display': goal.replace('_', ' ').title(),
        'recent_nutrition': recent_nutrition,
        'chart_labels': json.dumps(chart_labels),
        'calories_burned_data': json.dumps(calories_burned_data),
        'calories_consumed_data': json.dumps(calories_consumed_data),
    }
    return render(request, 'health/nutrition_dashboard.html', context)
