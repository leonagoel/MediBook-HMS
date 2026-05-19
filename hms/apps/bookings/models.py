from django.db import models
from django.conf import settings


class Booking(models.Model):
    STATUS_CONFIRMED = 'confirmed'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings',
        limit_choices_to={'role': 'patient'}
    )
    slot = models.OneToOneField(
        'availability.AvailabilitySlot',
        on_delete=models.CASCADE,
        related_name='booking'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_CONFIRMED)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    # Google Calendar event IDs
    patient_calendar_event_id = models.CharField(max_length=200, blank=True)
    doctor_calendar_event_id = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.patient.get_full_name()} with Dr. {self.slot.doctor.get_full_name()} @ {self.slot.start_time.strftime('%b %d %H:%M')}"
