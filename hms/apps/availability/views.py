from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import AvailabilitySlot
from .forms import AvailabilitySlotForm
from apps.accounts.models import User


def doctor_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_doctor():
            messages.error(request, 'Access denied. Doctors only.')
            return redirect('/dashboard/')
        return view_func(request, *args, **kwargs)
    return login_required(wrapper)


@doctor_required
def manage_slots(request):
    now = timezone.now()
    slots = AvailabilitySlot.objects.filter(doctor=request.user).order_by('start_time')
    upcoming = slots.filter(start_time__gte=now)
    past = slots.filter(start_time__lt=now).order_by('-start_time')[:10]

    form = AvailabilitySlotForm()
    context = {
        'slots': upcoming,
        'past_slots': past,
        'form': form,
    }
    return render(request, 'availability/manage_slots.html', context)


@doctor_required
def create_slot(request):
    if request.method == 'POST':
        form = AvailabilitySlotForm(request.POST)
        if form.is_valid():
            slot = form.save(commit=False)
            slot.doctor = request.user
            # Check for overlapping slots
            overlapping = AvailabilitySlot.objects.filter(
                doctor=request.user,
                start_time__lt=slot.end_time,
                end_time__gt=slot.start_time,
            )
            if overlapping.exists():
                messages.error(request, 'This slot overlaps with an existing slot.')
            else:
                slot.save()
                messages.success(request, f'Slot created: {slot.start_time.strftime("%b %d, %Y %H:%M")}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{error}')
    return redirect('/availability/manage/')


@doctor_required
def delete_slot(request, slot_id):
    slot = get_object_or_404(AvailabilitySlot, id=slot_id, doctor=request.user)
    if slot.is_booked:
        messages.error(request, 'Cannot delete a booked slot.')
    else:
        slot.delete()
        messages.success(request, 'Slot deleted.')
    return redirect('/availability/manage/')


@login_required
def doctor_slots_public(request, doctor_id):
    """Public view for patients to see a doctor's available slots."""
    doctor = get_object_or_404(User, id=doctor_id, role='doctor')
    now = timezone.now()
    slots = AvailabilitySlot.objects.filter(
        doctor=doctor,
        start_time__gte=now,
        is_booked=False,
    ).order_by('start_time')
    context = {
        'doctor': doctor,
        'slots': slots,
    }
    return render(request, 'availability/doctor_slots.html', context)


@login_required
def browse_doctors(request):
    """Patient-facing doctor browser."""
    doctors = User.objects.filter(role='doctor').order_by('first_name')
    now = timezone.now()
    doctors_with_slots = []
    for doc in doctors:
        available_count = AvailabilitySlot.objects.filter(
            doctor=doc, start_time__gte=now, is_booked=False
        ).count()
        doctors_with_slots.append({
            'doctor': doc,
            'available_slots': available_count,
        })
    return render(request, 'availability/browse_doctors.html', {'doctors_with_slots': doctors_with_slots})
