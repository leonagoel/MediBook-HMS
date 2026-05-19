from django import forms
from .models import AvailabilitySlot
from django.utils import timezone


class AvailabilitySlotForm(forms.ModelForm):
    start_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        input_formats=['%Y-%m-%dT%H:%M'],
    )
    end_time = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = AvailabilitySlot
        fields = ['start_time', 'end_time', 'notes']
        widgets = {
            'notes': forms.TextInput(attrs={'placeholder': 'Optional notes (e.g. In-person only)'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')
        now = timezone.now()

        if start and end:
            if start >= end:
                raise forms.ValidationError("End time must be after start time.")
            if start < now:
                raise forms.ValidationError("Cannot create slots in the past.")
            duration = (end - start).total_seconds() / 60
            if duration < 15:
                raise forms.ValidationError("Slot must be at least 15 minutes.")
            if duration > 180:
                raise forms.ValidationError("Slot cannot exceed 3 hours.")
        return cleaned_data
