from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.home, name='home'),
    path('residents/', views.resident_list, name='resident_list'),
    path('residents/new/', views.resident_create, name='resident_create'),
    path('lessons/', views.lesson_list, name='lesson_list'),
    path('lessons/new/', views.lesson_create, name='lesson_create'),
    path('medical/', views.medical_list, name='medical_list'),
    path('medical/new/', views.medical_create, name='medical_create'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('residents/<int:pk>/edit/', views.resident_edit, name='resident_edit'),
    path('residents/<int:pk>/delete/', views.resident_delete, name='resident_delete'),
    path('lessons/<int:pk>/edit/', views.lesson_edit, name='lesson_edit'),
    path('lessons/<int:pk>/delete/', views.lesson_delete, name='lesson_delete'),
    path('medical/<int:pk>/edit/', views.medical_edit, name='medical_edit'),
    path('medical/<int:pk>/delete/', views.medical_delete, name='medical_delete'),
    path('rooms/', views.room_list, name='room_list'),
    path('rooms/new/', views.room_create, name='room_create'),
    path('rooms/<int:pk>/edit/', views.room_edit, name='room_edit'),
    path('rooms/<int:pk>/delete/', views.room_delete, name='room_delete'),
]