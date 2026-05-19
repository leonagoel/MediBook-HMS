from django.db import models
from django.conf import settings
from django.utils import timezone


class AvailabilitySlot(models.Model):
    doctor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='availability_slots',
        limit_choices_to={'role': 'doctor'}
    )
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    is_booked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['start_time']
        unique_together = ('doctor', 'start_time')

    def __str__(self):
        return f"Dr. {self.doctor.get_full_name()} — {self.start_time.strftime('%b %d, %Y %H:%M')}"

    def is_future(self):
        return self.start_time > timezone.now()

    def duration_minutes(self):
        delta = self.end_time - self.start_time
        return int(delta.total_seconds() / 60)

    @property
    def status_display(self):
        if self.is_booked:
            return 'Booked'
        if not self.is_future():
            return 'Expired'
        return 'Available'

    @property
    def status_class(self):
        if self.is_booked:
            return 'booked'
        if not self.is_future():
            return 'expired'
        return 'available'
