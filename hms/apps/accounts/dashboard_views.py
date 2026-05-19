from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from apps.availability.models import AvailabilitySlot
from apps.bookings.models import Booking
from apps.accounts.models import User
from django.utils import timezone
from django.db.models import Count


@login_required
def dashboard(request):
    user = request.user
    if user.is_doctor():
        return doctor_dashboard(request)
    elif user.is_patient():
        return patient_dashboard(request)
    return redirect('/accounts/login/')


@login_required
def doctor_dashboard(request):
    user = request.user
    now = timezone.now()

    total_slots = AvailabilitySlot.objects.filter(doctor=user).count()
    upcoming_slots = AvailabilitySlot.objects.filter(doctor=user, start_time__gte=now, is_booked=False).count()
    total_bookings = Booking.objects.filter(slot__doctor=user).count()
    upcoming_bookings = Booking.objects.filter(
        slot__doctor=user,
        slot__start_time__gte=now,
        status='confirmed'
    ).select_related('patient', 'slot').order_by('slot__start_time')[:5]

    recent_slots = AvailabilitySlot.objects.filter(
        doctor=user, start_time__gte=now
    ).order_by('start_time')[:8]

    context = {
        'total_slots': total_slots,
        'upcoming_slots': upcoming_slots,
        'total_bookings': total_bookings,
        'upcoming_bookings': upcoming_bookings,
        'recent_slots': recent_slots,
    }
    return render(request, 'accounts/doctor_dashboard.html', context)


@login_required
def patient_dashboard(request):
    user = request.user
    now = timezone.now()

    my_bookings = Booking.objects.filter(
        patient=user,
        slot__start_time__gte=now,
        status='confirmed'
    ).select_related('slot__doctor').order_by('slot__start_time')

    past_bookings = Booking.objects.filter(
        patient=user,
        slot__start_time__lt=now
    ).select_related('slot__doctor').order_by('-slot__start_time')[:5]

    doctors = User.objects.filter(role='doctor').order_by('first_name')

    context = {
        'my_bookings': my_bookings,
        'past_bookings': past_bookings,
        'doctors': doctors,
        'upcoming_count': my_bookings.count(),
    }
    return render(request, 'accounts/patient_dashboard.html', context)
