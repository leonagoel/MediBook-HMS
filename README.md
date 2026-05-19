# MediBook — Mini Hospital Management System

A full-stack hospital management web application built with Django, PostgreSQL, and a serverless email notification service. Doctors manage availability slots; patients browse and book appointments. Includes Google Calendar integration and email notifications.

---

## Setup and Run

### Prerequisites

- Python 3.10+
- PostgreSQL (running locally)
- Node.js 18+ and npm (for the email service)
- Git

---

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

---

### 2. Set up the Django app

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# Install Python dependencies
pip install -r requirements.txt
```

---

### 3. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and set your PostgreSQL credentials:

```
DB_NAME=hms_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

---

### 4. Create the PostgreSQL database

```bash
psql -U postgres
CREATE DATABASE hms_db;
\q
```

---

### 5. Run migrations and start Django

```bash
cd hms
python manage.py migrate
python manage.py createsuperuser   # optional, for admin panel
python manage.py runserver
```

Django is now running at **http://localhost:8000**

---

### 6. Set up and run the serverless email service

Open a **new terminal tab**:

```bash
cd email-service

# Copy and fill in your Gmail credentials
cp .env.example .env
# Edit .env: set SMTP_EMAIL and SMTP_PASSWORD (use a Gmail App Password)

# Install serverless dependencies
npm install

# Start the service locally
npx serverless offline
```

The email service is now running at **http://localhost:3000/dev/email**

Django will automatically call this endpoint on signup and booking.

> **Gmail App Password:** Go to https://myaccount.google.com/apppasswords and generate a 16-character app password. Use that as `SMTP_PASSWORD`, not your real Gmail password.

---

### 7. Google Calendar setup (optional but recommended)

See the **Google Calendar OAuth2 Setup** section below for step-by-step instructions.

---

### Full system is now running

| Service | URL |
|---------|-----|
| Django app | http://localhost:8000 |
| Email service | http://localhost:3000/dev/email |
| Django admin | http://localhost:8000/admin |

---

## Google Calendar OAuth2 Setup

### Step 1 — Create a Google Cloud project

1. Go to https://console.cloud.google.com
2. Click **Select a project** → **New Project**
3. Name it `MediBook HMS` → click **Create**

### Step 2 — Enable the Google Calendar API

1. In the left menu go to **APIs & Services → Library**
2. Search for **Google Calendar API**
3. Click it → click **Enable**

### Step 3 — Configure the OAuth consent screen

1. Go to **APIs & Services → OAuth consent screen**
2. Choose **External** → click **Create**
3. Fill in:
   - App name: `MediBook HMS`
   - User support email: your email
   - Developer contact: your email
4. Click **Save and Continue** through all steps
5. On the **Test users** step, add your own Google email address

### Step 4 — Create OAuth2 credentials

1. Go to **APIs & Services → Credentials**
2. Click **+ Create Credentials → OAuth client ID**
3. Application type: **Web application**
4. Name: `MediBook HMS Local`
5. Under **Authorized redirect URIs**, add:
   ```
   http://localhost:8000/calendar/oauth2callback/
   ```
6. Click **Create**
7. Click **Download JSON** — save the file as `credentials.json` inside the `hms/` folder

### Step 5 — Connect Calendar in the app

1. Log in as a doctor or patient
2. Click **Connect Calendar** in the sidebar
3. Authorize with your Google account
4. You'll be redirected back — you'll see "Calendar Connected" in the sidebar

After connecting, every confirmed booking automatically creates a Google Calendar event for both the doctor and the patient.

---

## System Architecture

### Overview

```
Browser
  │
  ▼
Django (port 8000)
  ├── apps/accounts      — Auth, user roles, dashboards
  ├── apps/availability  — Doctor slot management
  ├── apps/bookings      — Booking flow + race condition handling
  └── apps/calendar_integration — Google Calendar OAuth2 + event creation
  │
  ├──► PostgreSQL (local)
  ├──► Serverless Email Service (port 3000) — called via HTTP POST
  └──► Google Calendar API — called via OAuth2 credentials stored per user
```

### Data models

- **User** (custom AbstractUser) — has a `role` field (`doctor` or `patient`), `specialization` (doctors), and `google_calendar_token` (JSON, stored per user)
- **AvailabilitySlot** — belongs to a doctor; has `start_time`, `end_time`, `is_booked` flag
- **Booking** — links a patient to a slot (OneToOne); stores status and Google Calendar event IDs

### Role-based access

Role enforcement uses decorator-based guards (`doctor_required`, `patient_required`) on every view. These check `request.user.role` and redirect unauthorized users immediately. There is no shared view that both roles can reach — every protected URL has an explicit guard.

### Serverless email service

The Django backend fires-and-forgets an HTTP POST to `http://localhost:3000/dev/email` after signup and after booking confirmation. The payload includes a `trigger` string (`SIGNUP_WELCOME` or `BOOKING_CONFIRMATION`) and a `data` dict. The serverless function dispatches to the correct handler, builds an HTML email, and sends it via Gmail SMTP. Failures are caught silently so they never break the main request.

### Google Calendar integration

OAuth2 tokens are stored as JSON in the `User.google_calendar_token` field (encrypted at rest in production). On booking confirmation, `apps/calendar_integration/service.py` builds a separate Google Calendar service for both the doctor and patient, creates two events with role-appropriate titles, and saves the resulting event IDs to the Booking record.

---

## The Design Decision

### Problem: Handling simultaneous booking requests for the same slot

When two patients attempt to book the same available slot at the same moment, the system must guarantee that only one succeeds. This is a classic race condition — a naive read-then-write sequence will allow both requests to pass the `is_booked=False` check before either has written `True`.

### Option A: Database unique constraint

Add a `UniqueConstraint` on `Booking.slot`. The first INSERT succeeds; the second raises an `IntegrityError`. Wrap the insert in a try/except and return an error to the user.

This works, but the failure surface is ugly: `IntegrityError` is a low-level database exception that leaks implementation details. You end up catching a generic exception and guessing whether it was a race condition or some other integrity violation. The code communicates *what happened* (a constraint fired) rather than *why* (the slot was already taken).

### Option B: `SELECT FOR UPDATE` inside an atomic transaction (chosen)

```python
with transaction.atomic():
    slot = AvailabilitySlot.objects.select_for_update().get(
        id=slot_id, start_time__gte=now
    )
    if slot.is_booked:
        # clean, readable error path
        ...
    slot.is_booked = True
    slot.save()
    Booking.objects.create(...)
```

`SELECT FOR UPDATE` acquires a row-level lock in PostgreSQL. The first request locks the row and proceeds. The second request blocks at the SELECT until the first transaction commits. When it unblocks, it reads `is_booked=True` and hits the explicit `if` check — a clean, intentional code path.

**Why I chose Option B:**

Option B makes the intent of the code explicit. Any developer reading `select_for_update()` immediately understands that concurrency is being handled here. The error is caught at the application layer with a readable condition, not at the database layer with a generic exception. It is also the standard Django-documented pattern for this exact problem. Option A is a viable fallback but it trades clarity for brevity — and in concurrent systems, clarity about locking is non-negotiable.

---

## Limitations

### What would break in production

1. **Google OAuth tokens stored in plaintext** — `google_calendar_token` is a plain text field. In production this must be encrypted at rest (e.g. using `django-fernet-fields`).

2. **Email is synchronous** — the Django view waits for the HTTP POST to the email service to return before responding. Under load this adds latency. Production would use a task queue (Celery + Redis) to fire emails asynchronously.

3. **No HTTPS** — session cookies and OAuth tokens travel over HTTP locally. Production requires TLS everywhere.

4. **Single-server `SELECT FOR UPDATE`** — the locking strategy works correctly for a single PostgreSQL instance. Across a distributed read replica setup, additional care is needed to ensure writes always go to the primary.

5. **`SECRET_KEY` is hardcoded** — the dev key in `settings.py` must be replaced with a secret loaded from environment variables before any deployment.

6. **No rate limiting** — the booking and signup endpoints have no rate limiting. In production, `django-ratelimit` or a reverse proxy (nginx) should protect these.

### What I would fix first

Token encryption and async email — these are the two changes that would be required before any real user data is involved.
