from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError
from django.utils import timezone
from .models import Booking
from apps.availability.models import AvailabilitySlot
from apps.calendar_integration.service import create_calendar_events
from django.conf import settings
import requests


def patient_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_patient():
            messages.error(request, 'Access denied. Patients only.')
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return login_required(wrapper)


@patient_required
def book_slot(request, slot_id):
    """
    Race condition handled via SELECT FOR UPDATE inside an atomic transaction.
    Two patients hitting this simultaneously: one acquires the row lock,
    the other waits. When the lock is released, the second finds is_booked=True
    and gets a clean 'slot already taken' error — no double-booking possible.
    """
    if request.method != 'POST':
        return redirect('/availability/doctors/')

    try:
        with transaction.atomic():
            # Lock the row — only one request proceeds at a time
            slot = AvailabilitySlot.objects.select_for_update().get(
                id=slot_id,
                start_time__gte=timezone.now()
            )

            if slot.is_booked:
                messages.error(request, 'Sorry — this slot was just booked by someone else.')
                return redirect(f'/availability/doctor/{slot.doctor_id}/slots/')

            if slot.doctor == request.user:
                messages.error(request, 'You cannot book your own slot.')
                return redirect('/dashboard/')

            # Mark booked and create booking atomically
            slot.is_booked = True
            slot.save(update_fields=['is_booked'])

            booking = Booking.objects.create(
                patient=request.user,
                slot=slot,
                status=Booking.STATUS_CONFIRMED,
            )

        # Outside transaction: fire async side effects
        _send_booking_confirmation(booking)
        _create_calendar_events(booking)

        messages.success(
            request,
            f'Appointment confirmed with Dr. {slot.doctor.get_full_name_display()} on {slot.start_time.strftime("%b %d, %Y at %H:%M")}!'
        )
        return redirect('/bookings/my/')

    except AvailabilitySlot.DoesNotExist:
        messages.error(request, 'Slot not found or has already passed.')
        return redirect('/availability/doctors/')


@patient_required
def my_bookings(request):
    now = timezone.now()
    upcoming = Booking.objects.filter(
        patient=request.user,
        slot__start_time__gte=now,
        status='confirmed'
    ).select_related('slot__doctor').order_by('slot__start_time')

    past = Booking.objects.filter(
        patient=request.user,
        slot__start_time__lt=now,
    ).select_related('slot__doctor').order_by('-slot__start_time')

    return render(request, 'bookings/my_bookings.html', {
        'upcoming': upcoming,
        'past': past,
    })


@patient_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, patient=request.user)
    if request.method == 'POST':
        if booking.slot.start_time <= timezone.now():
            messages.error(request, 'Cannot cancel a past appointment.')
        else:
            with transaction.atomic():
                booking.status = Booking.STATUS_CANCELLED
                booking.save(update_fields=['status'])
                booking.slot.is_booked = False
                booking.slot.save(update_fields=['is_booked'])
            messages.success(request, 'Appointment cancelled.')
    return redirect('/bookings/my/')


def _send_booking_confirmation(booking):
    try:
        payload = {
            'trigger': 'BOOKING_CONFIRMATION',
            'data': {
                'patient_name': booking.patient.get_full_name_display(),
                'patient_email': booking.patient.email,
                'doctor_name': f"Dr. {booking.slot.doctor.get_full_name_display()}",
                'doctor_email': booking.slot.doctor.email,
                'date': booking.slot.start_time.strftime('%B %d, %Y'),
                'time': booking.slot.start_time.strftime('%H:%M'),
                'end_time': booking.slot.end_time.strftime('%H:%M'),
                'specialization': booking.slot.doctor.specialization,
            }
        }
        requests.post(settings.EMAIL_SERVICE_URL, json=payload, timeout=5)
    except Exception:
        pass


def _create_calendar_events(booking):
    try:
        create_calendar_events(booking)
    except Exception:
        pass
