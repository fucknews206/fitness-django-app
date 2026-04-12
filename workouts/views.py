from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Workout, Exercise, WorkoutPlan, WorkoutSession, ExerciseProgress
from django.utils import timezone
from django.http import JsonResponse
import json
from .forms import WorkoutForm

@login_required
def workout_list(request):
    workouts = Workout.objects.filter(user=request.user).order_by('-date')
    return render(request, 'workouts/workout_list.html', {'workouts': workouts})

@login_required
def add_workout(request):
    if request.method == 'POST':
        form = WorkoutForm(request.POST)
        if form.is_valid():
            workout = form.save(commit=False)
            workout.user = request.user
            workout.save()
            messages.success(request, 'Workout added successfully!')
            return redirect('workout_list')
    else:
        form = WorkoutForm()
    return render(request, 'workouts/workout_form.html', {'form': form, 'title': 'Add Workout'})

@login_required
def edit_workout(request, pk):
    workout = get_object_or_404(Workout, pk=pk, user=request.user)
    if request.method == 'POST':
        form = WorkoutForm(request.POST, instance=workout)
        if form.is_valid():
            form.save()
            messages.success(request, 'Workout updated successfully!')
            return redirect('workout_list')
    else:
        form = WorkoutForm(instance=workout)
    return render(request, 'workouts/workout_form.html', {'form': form, 'title': 'Edit Workout'})

@login_required
def delete_workout(request, pk):
    workout = get_object_or_404(Workout, pk=pk, user=request.user)
    if request.method == 'POST':
        workout.delete()
        messages.success(request, 'Workout deleted successfully!')
        return redirect('workout_list')
    return render(request, 'workouts/workout_confirm_delete.html', {'workout': workout})

# --- Challenge System Views ---

@login_required
def workout_overview(request):
    # For demo purposes, fetch the latest plan or create one
    plan = WorkoutPlan.objects.filter(user=request.user).order_by('-date').first()
    if not plan:
        plan = WorkoutPlan.objects.create(user=request.user, name="Today's Challenge")
        # Add some exercises if they exist
        exercises = list(Exercise.objects.all()[:5])
        if exercises:
            plan.exercises.add(*exercises)
            
    # Check if there's an active session
    active_session = WorkoutSession.objects.filter(user=request.user, workout_plan=plan, completed=False).first()
    
    context = {
        'plan': plan,
        'active_session': active_session,
        'exercises': plan.exercises.all(),
        # Approximate values
        'estimated_duration': 25,
        'estimated_calories': 350,
        'exercises_count': plan.exercises.count(),
    }
    return render(request, 'workouts/challenge/workout_overview.html', context)

@login_required
def start_session(request):
    if request.method == 'POST':
        plan_id = request.POST.get('plan_id')
        plan = get_object_or_404(WorkoutPlan, id=plan_id, user=request.user)
        
        # Check for existing incomplete session
        session = WorkoutSession.objects.filter(user=request.user, workout_plan=plan, completed=False).first()
        if not session:
            session = WorkoutSession.objects.create(user=request.user, workout_plan=plan)
            
        # Redirect to first exercise (order=1)
        return redirect('exercise_detail', session_id=session.id, order=1)
    return redirect('workout_overview')

@login_required
def exercise_detail(request, session_id, order):
    session = get_object_or_404(WorkoutSession, id=session_id, user=request.user)
    exercises = list(session.workout_plan.exercises.all())
    
    if order < 1 or order > len(exercises):
        return redirect('workout_complete', session_id=session.id)
        
    exercise = exercises[order - 1]
    
    # Create or update progress marker
    progress, created = ExerciseProgress.objects.get_or_create(
        session=session,
        exercise=exercise,
        defaults={'order': order}
    )
    
    context = {
        'session': session,
        'exercise': exercise,
        'order': order,
        'total_exercises': len(exercises)
    }
    return render(request, 'workouts/challenge/exercise_detail.html', context)

@login_required
def exercise_player(request, session_id, order):
    session = get_object_or_404(WorkoutSession, id=session_id, user=request.user)
    exercises = list(session.workout_plan.exercises.all())
    
    if order < 1 or order > len(exercises):
        return redirect('workout_complete', session_id=session.id)
        
    exercise = exercises[order - 1]
    
    context = {
        'session': session,
        'exercise': exercise,
        'order': order,
        'total_exercises': len(exercises),
        'next_order': order + 1,
        'prev_order': order - 1 if order > 1 else None,
    }
    return render(request, 'workouts/challenge/exercise_player.html', context)
