from django.contrib import admin
from .models import WorkoutCategory, Workout

# Register your models here so they can be managed via the Django Admin
@admin.register(WorkoutCategory)
class WorkoutCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'category', 'date', 'duration')
    list_filter = ('category', 'date', 'user')
    search_fields = ('name', 'notes')
