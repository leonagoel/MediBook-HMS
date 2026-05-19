import json
import os
from django.conf import settings

try:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    GOOGLE_AVAILABLE = True
except ImportError:
    GOOGLE_AVAILABLE = False


def get_calendar_service(user):
    """Build an authenticated Google Calendar service for a user."""
    if not GOOGLE_AVAILABLE:
        return None
    if not user.google_calendar_token:
        return None
    try:
        token_data = json.loads(user.google_calendar_token)
        creds = Credentials(
            token=token_data.get('token'),
            refresh_token=token_data.get('refresh_token'),
            token_uri='https://oauth2.googleapis.com/token',
            client_id=token_data.get('client_id'),
            client_secret=token_data.get('client_secret'),
            scopes=settings.GOOGLE_CALENDAR_SCOPES,
        )
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            # Save refreshed token
            user.google_calendar_token = json.dumps({
                'token': creds.token,
                'refresh_token': creds.refresh_token,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
            })
            user.save(update_fields=['google_calendar_token'])
        return build('calendar', 'v3', credentials=creds)
    except Exception:
        return None


def create_calendar_event(service, title, start_time, end_time, description=''):
    """Create a single calendar event and return the event ID."""
    event = {
        'summary': title,
        'description': description,
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'UTC',
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'UTC',
        },
        'reminders': {
            'useDefault': False,
            'overrides': [
                {'method': 'email', 'minutes': 24 * 60},
                {'method': 'popup', 'minutes': 30},
            ],
        },
    }
    result = service.events().insert(calendarId='primary', body=event).execute()
    return result.get('id', '')


def create_calendar_events(booking):
    """
    Create calendar events for both doctor and patient after a booking.
    Each user gets an event from their own perspective.
    """
    doctor = booking.slot.doctor
    patient = booking.patient
    start = booking.slot.start_time
    end = booking.slot.end_time

    # Patient's calendar event
    patient_service = get_calendar_service(patient)
    if patient_service:
        patient_title = f"Appointment with Dr. {doctor.get_full_name_display()}"
        patient_desc = f"You have an appointment with {doctor.specialization or 'your doctor'}.\nLocation: Clinic"
        event_id = create_calendar_event(patient_service, patient_title, start, end, patient_desc)
        booking.patient_calendar_event_id = event_id
        booking.save(update_fields=['patient_calendar_event_id'])

    # Doctor's calendar event
    doctor_service = get_calendar_service(doctor)
    if doctor_service:
        doctor_title = f"Appointment with {patient.get_full_name_display()}"
        doctor_desc = f"Patient appointment.\nPatient: {patient.get_full_name_display()}\nEmail: {patient.email}"
        event_id = create_calendar_event(doctor_service, doctor_title, start, end, doctor_desc)
        booking.doctor_calendar_event_id = event_id
        booking.save(update_fields=['doctor_calendar_event_id'])
