from django.contrib import admin
from .models import UserProfile

# Registering UserProfile so it's accessible in the Django admin interface
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'height', 'weight')
    search_fields = ('user__username', 'user__email')
