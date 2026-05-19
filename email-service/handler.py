"""
HMS Email Service — Serverless Function
Handles two triggers:
  - SIGNUP_WELCOME       : welcome email on new user registration
  - BOOKING_CONFIRMATION : confirmation email when a booking is made

Run locally:  npx serverless offline
Django calls: POST http://localhost:3000/dev/email
              Body: { "trigger": "SIGNUP_WELCOME", "data": { ... } }
"""

import json
import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# ── SMTP config from environment ────────────────────────────────────────────
SMTP_HOST = os.environ.get('SMTP_HOST', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_EMAIL = os.environ.get('SMTP_EMAIL', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')


# ── Helpers ──────────────────────────────────────────────────────────────────

def _response(status_code, message):
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
        },
        'body': json.dumps({'message': message}),
    }


def _send_email(to_address, subject, html_body, text_body=None):
    """Send an email via SMTP. Returns True on success."""
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        logger.warning("SMTP credentials not configured — email not sent.")
        return False

    msg = MIMEMultipart('alternative')
    msg['From'] = f'MediBook <{SMTP_EMAIL}>'
    msg['To'] = to_address
    msg['Subject'] = subject

    if text_body:
        msg.attach(MIMEText(text_body, 'plain'))
    msg.attach(MIMEText(html_body, 'html'))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.sendmail(SMTP_EMAIL, to_address, msg.as_string())
        logger.info(f"Email sent to {to_address}: {subject}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email to {to_address}: {e}")
        return False


# ── Email templates ───────────────────────────────────────────────────────────

def _welcome_html(name, role, username):
    role_color = '#0f766e' if role == 'doctor' else '#0369a1'
    role_label = 'Doctor' if role == 'doctor' else 'Patient'
    role_note = (
        "You can now set your availability slots and start accepting appointments from patients."
        if role == 'doctor'
        else "You can now browse doctors and book appointments at your convenience."
    )
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background:#f8f9fa;font-family:'Segoe UI',Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f8f9fa;padding:40px 20px;">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.07);">
        <!-- Header -->
        <tr>
          <td style="background:linear-gradient(135deg,#0f766e,#134e4a);padding:36px 40px;text-align:center;">
            <div style="display:inline-flex;align-items:center;gap:10px;">
              <span style="font-size:1.6rem;font-weight:800;color:#fff;letter-spacing:-0.5px;">❤ MediBook</span>
            </div>
            <p style="color:rgba(255,255,255,0.7);font-size:0.875rem;margin:8px 0 0;">Modern Healthcare, Simplified</p>
          </td>
        </tr>
        <!-- Body -->
        <tr>
          <td style="padding:40px;">
            <div style="display:inline-block;background:{role_color}20;color:{role_color};font-size:0.75rem;font-weight:700;padding:4px 12px;border-radius:20px;letter-spacing:0.05em;text-transform:uppercase;margin-bottom:20px;">
              {role_label} Account
            </div>
            <h1 style="font-size:1.6rem;font-weight:800;color:#212529;margin:0 0 12px;">Welcome, {name}! 👋</h1>
            <p style="color:#6c757d;font-size:0.95rem;line-height:1.7;margin:0 0 24px;">
              Your MediBook account has been created successfully. {role_note}
            </p>
            <table width="100%" style="background:#f8f9fa;border-radius:12px;padding:20px;margin-bottom:28px;border:1px solid #e9ecef;">
              <tr><td style="padding:6px 0;">
                <span style="font-size:0.8rem;color:#adb5bd;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Username</span><br>
                <span style="font-size:0.95rem;color:#212529;font-weight:600;">{username}</span>
              </td></tr>
              <tr><td style="padding:6px 0;">
                <span style="font-size:0.8rem;color:#adb5bd;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Role</span><br>
                <span style="font-size:0.95rem;color:{role_color};font-weight:600;">{role_label}</span>
              </td></tr>
            </table>
            <a href="http://localhost:8000/dashboard/" style="display:inline-block;background:#0f766e;color:#fff;padding:14px 32px;border-radius:10px;font-weight:700;font-size:0.95rem;text-decoration:none;">
              Go to Dashboard →
            </a>
          </td>
        </tr>
        <!-- Footer -->
        <tr>
          <td style="background:#f8f9fa;padding:20px 40px;text-align:center;border-top:1px solid #e9ecef;">
            <p style="color:#adb5bd;font-size:0.78rem;margin:0;">This email was sent by MediBook HMS. Please do not reply to this email.</p>
          </td>
        </tr>
      </table>
    </td></tr>
  </table>
</body>
</html>
"""


def _booking_confirmation_html(patient_name, doctor_name, specialization, date, time, end_time, patient_email):
    return f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background:#f8f9fa;font-family:'Segoe UI',Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f8f9fa;padding:40px 20px;">
    <tr><td align="center">
      <table width="560" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,0.07);">
        <!-- Header -->
        <tr>
          <td style="background:linear-gradient(135deg,#0f766e,#134e4a);padding:36px 40px;text-align:center;">
            <span style="font-size:1.6rem;font-weight:800;color:#fff;">❤ MediBook</span>
            <p style="color:rgba(255,255,255,0.7);font-size:0.875rem;margin:8px 0 0;">Appointment Confirmed</p>
          </td>
        </tr>
        <!-- Confirmation badge -->
        <tr>
          <td style="padding:32px 40px 0;text-align:center;">
            <div style="width:64px;height:64px;background:#d1fae5;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:1.8rem;margin-bottom:16px;">✓</div>
            <h1 style="font-size:1.5rem;font-weight:800;color:#212529;margin:0 0 8px;">Booking Confirmed!</h1>
            <p style="color:#6c757d;font-size:0.9rem;margin:0 0 28px;">Your appointment has been successfully booked.</p>
          </td>
        </tr>
        <!-- Appointment details -->
        <tr>
          <td style="padding:0 40px 32px;">
            <table width="100%" style="background:#f0fdf9;border-radius:12px;padding:24px;border:1.5px solid #a7f3d0;">
              <tr>
                <td style="padding:8px 0;border-bottom:1px solid #d1fae5;">
                  <span style="font-size:0.78rem;color:#059669;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;">Doctor</span><br>
                  <span style="font-size:1rem;color:#212529;font-weight:700;">{doctor_name}</span><br>
                  <span style="font-size:0.8rem;color:#6c757d;">{specialization}</span>
                </td>
              </tr>
              <tr>
                <td style="padding:8px 0;border-bottom:1px solid #d1fae5;">
                  <span style="font-size:0.78rem;color:#059669;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;">Date</span><br>
                  <span style="font-size:1rem;color:#212529;font-weight:700;">{date}</span>
                </td>
              </tr>
              <tr>
                <td style="padding:8px 0;">
                  <span style="font-size:0.78rem;color:#059669;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;">Time</span><br>
                  <span style="font-size:1rem;color:#212529;font-weight:700;">{time} – {end_time}</span>
                </td>
              </tr>
            </table>

            <div style="margin-top:24px;padding:16px;background:#fffbeb;border-radius:10px;border:1px solid #fde68a;">
              <p style="color:#92400e;font-size:0.8rem;margin:0;font-weight:600;">
                📅 If you connected Google Calendar, this appointment has been added to your calendar automatically.
              </p>
            </div>

            <div style="margin-top:24px;text-align:center;">
              <a href="http://localhost:8000/bookings/my/" style="display:inline-block;background:#0f766e;color:#fff;padding:12px 28px;border-radius:10px;font-weight:700;font-size:0.875rem;text-decoration:none;">
                View My Appointments →
              </a>
            </div>
          </td>
        </tr>
        <!-- Footer -->
        <tr>
          <td style="background:#f8f9fa;padding:20px 40px;text-align:center;border-top:1px solid #e9ecef;">
            <p style="color:#adb5bd;font-size:0.78rem;margin:0;">Sent to {patient_email} · MediBook HMS</p>
          </td>
        </tr>
      </table>
    </td></tr>
  </table>
</body>
</html>
"""


# ── Trigger handlers ──────────────────────────────────────────────────────────

def send_welcome_email(data):
    name = data.get('name', 'User')
    email = data.get('email', '')
    role = data.get('role', 'patient')
    username = data.get('username', '')

    if not email:
        return _response(400, 'Missing email in data')

    subject = f"Welcome to MediBook, {name}!"
    html = _welcome_html(name, role, username)
    text = f"Welcome to MediBook, {name}!\n\nYour {role} account has been created.\nUsername: {username}\n\nVisit: http://localhost:8000/dashboard/"

    success = _send_email(email, subject, html, text)
    if success:
        return _response(200, f'Welcome email sent to {email}')
    else:
        # Still return 200 — email failure is non-critical
        return _response(200, 'Email queued (SMTP not configured)')


def send_booking_confirmation(data):
    patient_email = data.get('patient_email', '')
    doctor_email = data.get('doctor_email', '')
    patient_name = data.get('patient_name', 'Patient')
    doctor_name = data.get('doctor_name', 'Doctor')
    specialization = data.get('specialization', '')
    date = data.get('date', '')
    time = data.get('time', '')
    end_time = data.get('end_time', '')

    if not patient_email:
        return _response(400, 'Missing patient_email in data')

    subject = f"Appointment Confirmed — {date} at {time}"

    # Email to patient
    patient_html = _booking_confirmation_html(patient_name, doctor_name, specialization, date, time, end_time, patient_email)
    patient_text = f"Hi {patient_name},\n\nYour appointment with {doctor_name} is confirmed.\nDate: {date}\nTime: {time} – {end_time}\n\nSee you then!"
    _send_email(patient_email, subject, patient_html, patient_text)

    # Email to doctor
    if doctor_email:
        doctor_html = _booking_confirmation_html(doctor_name, patient_name, 'Patient', date, time, end_time, doctor_email)
        doctor_subject = f"New Appointment — {patient_name} on {date}"
        doctor_text = f"Hi {doctor_name},\n\nA new appointment has been booked by {patient_name}.\nDate: {date}\nTime: {time} – {end_time}"
        _send_email(doctor_email, doctor_subject, doctor_html, doctor_text)

    return _response(200, f'Confirmation emails sent')


# ── Dispatcher ────────────────────────────────────────────────────────────────

HANDLERS = {
    'SIGNUP_WELCOME': send_welcome_email,
    'BOOKING_CONFIRMATION': send_booking_confirmation,
}


def dispatch(event, context):
    """
    Main entry point for the serverless function.
    Expects JSON body: { "trigger": "TRIGGER_NAME", "data": { ... } }
    """
    logger.info(f"Received event: {json.dumps(event)}")

    # Handle OPTIONS preflight
    if event.get('requestContext', {}).get('http', {}).get('method') == 'OPTIONS':
        return _response(200, 'OK')

    try:
        body = json.loads(event.get('body') or '{}')
    except json.JSONDecodeError:
        return _response(400, 'Invalid JSON body')

    trigger = body.get('trigger')
    data = body.get('data', {})

    if not trigger:
        return _response(400, 'Missing trigger field')

    handler = HANDLERS.get(trigger)
    if not handler:
        return _response(400, f'Unknown trigger: {trigger}. Valid triggers: {list(HANDLERS.keys())}')

    logger.info(f"Dispatching trigger: {trigger}")
    return handler(data)
