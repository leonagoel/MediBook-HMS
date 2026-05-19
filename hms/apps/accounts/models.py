from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_DOCTOR = 'doctor'
    ROLE_PATIENT = 'patient'
    ROLE_CHOICES = [
        (ROLE_DOCTOR, 'Doctor'),
        (ROLE_PATIENT, 'Patient'),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    specialization = models.CharField(max_length=100, blank=True, help_text="For doctors only")
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    # Google Calendar OAuth tokens
    google_calendar_token = models.TextField(blank=True, null=True)
    google_calendar_connected = models.BooleanField(default=False)

    def is_doctor(self):
        return self.role == self.ROLE_DOCTOR

    def is_patient(self):
        return self.role == self.ROLE_PATIENT

    def get_full_name_display(self):
        name = self.get_full_name()
        if name.strip():
            return name
        return self.username

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
