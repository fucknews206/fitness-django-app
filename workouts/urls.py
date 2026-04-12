from django.urls import path
from . import views

urlpatterns = [
    path('', views.workout_list, name='workout_list'),
    path('new/', views.add_workout, name='add_workout'),
    path('<int:pk>/edit/', views.edit_workout, name='edit_workout'),
    path('<int:pk>/delete/', views.delete_workout, name='delete_workout'),
]
