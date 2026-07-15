import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta, date as datetime_date
from .models import UserProfile, DailyHealthLog
from .forms import UserRegisterForm, UserProfileForm, DailyHealthLogForm

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            # Update the automatically created profile with height and gender
            profile = user.profile
            profile.height = form.cleaned_data['height']
            profile.gender = form.cleaned_data['gender']
            profile.save()
            
            # Auto login user
            login(request, user)
            messages.success(request, f"Welcome to Purvi Health, {user.username}! Your account has been created.")
            return redirect('dashboard')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = UserRegisterForm()
    return render(request, 'tracker/register.html', {'form': form})

@login_required
def dashboard_view(request):
    user = request.user
    profile = user.profile
    today = timezone.localdate()
    
    # Get or create today's log
    today_log, created = DailyHealthLog.objects.get_or_create(user=user, date=today)
    
    # Retrieve past 7 days of logs (including today)
    dates_list = [today - timedelta(days=i) for i in range(6, -1, -1)]
    logs_dict = {log.date: log for log in DailyHealthLog.objects.filter(user=user, date__in=dates_list)}
    
    chart_dates = []
    chart_weights = []
    chart_water = []
    chart_sleep = []
    chart_steps = []
    
    # Fill in defaults if log doesn't exist for a date
    last_known_weight = None
    # Find last known weight before this period if needed, or scan logs to find latest weight
    latest_weight_log = DailyHealthLog.objects.filter(user=user, weight__isnull=False).order_by('-date').first()
    if latest_weight_log:
        last_known_weight = latest_weight_log.weight
        
    for d in dates_list:
        chart_dates.append(d.strftime('%a (%d %b)'))
        log = logs_dict.get(d)
        if log:
            chart_weights.append(log.weight if log.weight is not None else last_known_weight)
            chart_water.append(log.water_intake)
            chart_sleep.append(log.sleep_duration)
            chart_steps.append(log.steps)
            if log.weight is not None:
                last_known_weight = log.weight
        else:
            chart_weights.append(last_known_weight)
            chart_water.append(0)
            chart_sleep.append(0.0)
            chart_steps.append(0)

    # Goals and Progress
    water_pct = min(int((today_log.water_intake / profile.water_goal) * 100), 100) if profile.water_goal else 0
    sleep_pct = min(int((today_log.sleep_duration / profile.sleep_goal) * 100), 100) if profile.sleep_goal else 0
    steps_pct = min(int((today_log.steps / profile.step_goal) * 100), 100) if profile.step_goal else 0
    
    context = {
        'profile': profile,
        'today_log': today_log,
        'water_pct': water_pct,
        'sleep_pct': sleep_pct,
        'steps_pct': steps_pct,
        'chart_dates': json.dumps(chart_dates),
        'chart_weights': json.dumps(chart_weights),
        'chart_water': json.dumps(chart_water),
        'chart_sleep': json.dumps(chart_sleep),
        'chart_steps': json.dumps(chart_steps),
        'today': today,
    }
    return render(request, 'tracker/dashboard.html', context)

@login_required
def log_activity_view(request):
    user = request.user
    today = timezone.localdate()
    log, created = DailyHealthLog.objects.get_or_create(user=user, date=today)
    
    if request.method == 'POST':
        form = DailyHealthLogForm(request.POST, instance=log)
        if form.is_valid():
            form.save()
            messages.success(request, "Health data logged successfully!")
            return redirect('dashboard')
        else:
            messages.error(request, "Failed to update logs. Verify inputs.")
    else:
        form = DailyHealthLogForm(instance=log)
        
    return render(request, 'tracker/log_activity.html', {'form': form, 'log': log})

@login_required
def log_quick_water(request):
    if request.method == 'POST':
        amount = int(request.POST.get('amount', 250))
        today = timezone.localdate()
        log, created = DailyHealthLog.objects.get_or_create(user=request.user, date=today)
        log.water_intake += amount
        log.save()
        messages.success(request, f"Added {amount}ml water intake!")
    return redirect('dashboard')

@login_required
def log_quick_steps(request):
    if request.method == 'POST':
        steps = int(request.POST.get('steps', 1000))
        today = timezone.localdate()
        log, created = DailyHealthLog.objects.get_or_create(user=request.user, date=today)
        log.steps += steps
        log.save()
        messages.success(request, f"Added {steps} steps!")
    return redirect('dashboard')

@login_required
def profile_view(request):
    user = request.user
    profile = user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "Profile update failed. Correct errors.")
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'tracker/profile.html', {'form': form, 'profile': profile})

@login_required
def history_view(request):
    logs = DailyHealthLog.objects.filter(user=request.user).order_by('-date')
    return render(request, 'tracker/history.html', {
        'logs': logs,
        'today': timezone.localdate()
    })

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')
