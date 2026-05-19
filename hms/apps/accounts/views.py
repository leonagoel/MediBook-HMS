from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from .forms import DoctorSignupForm, PatientSignupForm, CustomLoginForm
from .models import User
from apps.availability.models import AvailabilitySlot
from apps.bookings.models import Booking
import requests
from django.conf import settings


def signup_choice(request):
    return render(request, 'accounts/signup_choice.html')


def doctor_signup(request):
    if request.method == 'POST':
        form = DoctorSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            # Fire welcome email
            _send_welcome_email(user)
            messages.success(request, f'Welcome, Dr. {user.first_name}! Your account is ready.')
            return redirect('/dashboard/')
    else:
        form = DoctorSignupForm()
    return render(request, 'accounts/signup.html', {'form': form, 'role': 'Doctor', 'role_key': 'doctor'})


def patient_signup(request):
    if request.method == 'POST':
        form = PatientSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            _send_welcome_email(user)
            messages.success(request, f'Welcome, {user.first_name}! You can now book appointments.')
            return redirect('/dashboard/')
    else:
        form = PatientSignupForm()
    return render(request, 'accounts/signup.html', {'form': form, 'role': 'Patient', 'role_key': 'patient'})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('/dashboard/')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = CustomLoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('/accounts/login/')


def _send_welcome_email(user):
    try:
        payload = {
            'trigger': 'SIGNUP_WELCOME',
            'data': {
                'name': user.get_full_name_display(),
                'email': user.email,
                'role': user.role,
                'username': user.username,
            }
        }
        requests.post(settings.EMAIL_SERVICE_URL, json=payload, timeout=5)
    except Exception:
        pass  # Email failure should never break signup
