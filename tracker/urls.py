from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='tracker/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('log/', views.log_activity_view, name='log_activity'),
    path('log/water/', views.log_quick_water, name='log_quick_water'),
    path('log/steps/', views.log_quick_steps, name='log_quick_steps'),
    path('profile/', views.profile_view, name='profile'),
    path('history/', views.history_view, name='history'),
]
