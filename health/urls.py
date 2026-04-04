from django.urls import path
from . import views

urlpatterns = [
    path('progress/', views.progress, name='progress'),
    path('new/', views.add_metric, name='add_metric'),
    path('nutrition/', views.nutrition_dashboard, name='nutrition_dashboard'),
    path('nutrition/log/', views.log_nutrition, name='log_nutrition'),
]
