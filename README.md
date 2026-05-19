<div align="center">

<img src="medibook_banner.png" alt="MediBook HMS Banner" width="100%"/>

### *Where Care Meets Code — Hospital Management, Engineered with Precision*

---

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.x-092E20?style=for-the-badge&logo=django&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Local-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-18+-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)
![Serverless](https://img.shields.io/badge/Serverless-Email_Service-FD5750?style=for-the-badge&logo=serverless&logoColor=white)
![Google Calendar](https://img.shields.io/badge/Google_Calendar-OAuth2-4285F4?style=for-the-badge&logo=googlecalendar&logoColor=white)

</div>

---

## 🏥 What is MediBook?

**MediBook** is a full-stack **Hospital Management System** designed to bridge the gap between doctors and patients through a clean, role-driven web interface. Doctors publish availability; patients browse, book, and get notified — all in real time.

Under the hood, it's built on **Django + PostgreSQL**, protected by **row-level database locking** to guarantee zero double-bookings, enriched by **Google Calendar OAuth2** integration, and supported by a **serverless email notification** microservice.

> Built as an internship project to demonstrate production-aware engineering — not just code that works, but code that scales, communicates, and handles the hard parts.

---

## ✨ Feature Highlights

| Feature | Details |
|---|---|
| 🔐 **Role-Based Auth** | Separate `doctor` and `patient` dashboards with decorator-level guards |
| 📅 **Slot Management** | Doctors define availability windows; patients browse and reserve |
| ⚡ **Race Condition Safety** | `SELECT FOR UPDATE` inside atomic transactions prevents double-bookings |
| 📧 **Email Notifications** | Serverless microservice sends HTML emails on signup and booking |
| 🗓️ **Google Calendar Sync** | OAuth2-powered — every confirmed booking auto-creates calendar events for both parties |
| 🛡️ **Clean Error Paths** | Application-layer concurrency checks, not raw database exceptions |

---

## 🗂️ System Architecture

```
                          ┌─────────────────────┐
                          │       Browser        │
                          └────────┬────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────┐
                    │       Django  (port 8000)     │
                    │                              │
                    │  ┌─────────────────────────┐ │
                    │  │ apps/accounts            │ │  ← Auth, roles, dashboards
                    │  │ apps/availability        │ │  ← Doctor slot management
                    │  │ apps/bookings            │ │  ← Booking + race condition lock
                    │  │ apps/calendar_integration│ │  ← Google Calendar OAuth2
                    │  └─────────────────────────┘ │
                    └──────┬──────────┬────────────┘
                           │          │
               ┌───────────▼──┐  ┌────▼──────────────────┐
               │  PostgreSQL  │  │  Serverless Email Svc  │
               │  (local DB)  │  │  (port 3000 / Node.js) │
               └──────────────┘  └───────────────────────┘
                                           │
                                 ┌─────────▼──────────┐
                                 │  Google Calendar API│
                                 │  (OAuth2 per user)  │
                                 └────────────────────┘
```

---

## 🧬 Data Models

```
User (custom AbstractUser)
  ├── role             → "doctor" | "patient"
  ├── specialization   → (doctors only)
  └── google_calendar_token → JSON (OAuth2 token, per user)

AvailabilitySlot
  ├── doctor           → FK → User
  ├── start_time
  ├── end_time
  └── is_booked        → Boolean flag

Booking
  ├── patient          → FK → User
  ├── slot             → OneToOne → AvailabilitySlot
  ├── status
  ├── doctor_event_id  → Google Calendar event ID
  └── patient_event_id → Google Calendar event ID
```

---

## ⚙️ Setup & Installation

### Prerequisites

Before you begin, ensure you have the following installed:

- **Python** 3.10+
- **PostgreSQL** (running locally)
- **Node.js** 18+ and npm
- **Git**

---

### Step 1 — Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

---

### Step 2 — Set Up the Django Application

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# Install Python dependencies
pip install -r requirements.txt
```

---

### Step 3 — Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` and fill in your PostgreSQL credentials:

```env
DB_NAME=hms_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

---

### Step 4 — Create the PostgreSQL Database

```bash
psql -U postgres
CREATE DATABASE hms_db;
\q
```

---

### Step 5 — Run Migrations & Start Django

```bash
cd hms
python manage.py migrate
python manage.py createsuperuser   # optional — unlocks /admin panel
python manage.py runserver
```

> ✅ Django is now live at **http://localhost:8000**

---

### Step 6 — Set Up the Serverless Email Service

Open a **new terminal tab** and run:

```bash
cd email-service

# Copy and populate credentials
cp .env.example .env
# Edit .env → set SMTP_EMAIL and SMTP_PASSWORD

npm install
npx serverless offline
```

> ✅ Email service is live at **http://localhost:3000/dev/email**

Django will call this endpoint automatically on user signup and booking confirmation.

> 💡 **Gmail App Password:** Don't use your real Gmail password. Instead, go to [https://myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) and generate a 16-character app password. Set that as `SMTP_PASSWORD`.

---

### Step 7 — Google Calendar Setup *(Optional but Recommended)*

See the [Google Calendar OAuth2 Setup](#-google-calendar-oauth2-setup) section below.

---

### 🚀 Everything Running

| Service | URL |
|---|---|
| Django Application | http://localhost:8000 |
| Serverless Email Service | http://localhost:3000/dev/email |
| Django Admin Panel | http://localhost:8000/admin |

---

## 📆 Google Calendar OAuth2 Setup

### Step 1 — Create a Google Cloud Project

1. Go to [https://console.cloud.google.com](https://console.cloud.google.com)
2. Click **Select a project → New Project**
3. Name it `MediBook HMS` → click **Create**

### Step 2 — Enable the Google Calendar API

1. Navigate to **APIs & Services → Library**
2. Search for **Google Calendar API**
3. Click it → click **Enable**

### Step 3 — Configure the OAuth Consent Screen

1. Go to **APIs & Services → OAuth consent screen**
2. Choose **External** → click **Create**
3. Fill in:
   - **App name:** `MediBook HMS`
   - **User support email:** your email
   - **Developer contact:** your email
4. Click **Save and Continue** through all steps
5. On the **Test users** step — add your own Google email

### Step 4 — Create OAuth2 Credentials

1. Go to **APIs & Services → Credentials**
2. Click **+ Create Credentials → OAuth client ID**
3. Application type: **Web application**
4. Name: `MediBook HMS Local`
5. Under **Authorized redirect URIs**, add:
   ```
   http://localhost:8000/calendar/oauth2callback/
   ```
6. Click **Create** → **Download JSON**
7. Save the downloaded file as `credentials.json` inside the `hms/` directory

### Step 5 — Connect Calendar in the App

1. Log in as a doctor or patient
2. Click **Connect Calendar** in the sidebar
3. Authorize with your Google account
4. You'll be redirected back with a **"Calendar Connected"** confirmation

> After connecting, every confirmed booking automatically creates a Google Calendar event for **both** the doctor and the patient.

---

## 🧠 The Engineering Decision: Solving the Race Condition

### The Problem

When two patients simultaneously attempt to book the same slot, a naive `read → check → write` flow will let both pass the `is_booked=False` check before either has committed a write. Classic race condition.

### Option A: Database Unique Constraint

Add a `UniqueConstraint` on `Booking.slot`. The first `INSERT` wins; the second raises `IntegrityError`.

**The downside:** `IntegrityError` is a low-level exception that bleeds database internals into your application logic. You catch a generic error and infer meaning from it — fragile and opaque.

### Option B: `SELECT FOR UPDATE` in an Atomic Transaction ✅ *(Chosen)*

```python
with transaction.atomic():
    slot = AvailabilitySlot.objects.select_for_update().get(
        id=slot_id, start_time__gte=now
    )
    if slot.is_booked:
        # Clean, intentional, readable error path
        return error_response("This slot is no longer available.")

    slot.is_booked = True
    slot.save()
    Booking.objects.create(...)
```

`SELECT FOR UPDATE` acquires a **row-level lock** in PostgreSQL. The first request locks the row and proceeds. The second request **blocks at the SELECT** until the first transaction commits. When it unblocks, it reads `is_booked=True` and exits through an explicit, readable `if` condition — not a database exception.

**Why this is better:**

- ✅ **Intent is explicit** — any developer reading `select_for_update()` immediately understands concurrency is managed here
- ✅ **Error is caught at the application layer** — clean conditional, not a raw exception
- ✅ **Django-documented pattern** — aligned with framework best practices
- ✅ **Readable failure path** — code communicates *why* it failed, not just *what* failed

---

## ⚠️ Known Limitations & Production Roadmap

These are honest assessments of what would need to change before this system handles real user data at scale.

| Limitation | Impact | Recommended Fix |
|---|---|---|
| 🔓 OAuth tokens stored in plaintext | Security risk with real users | Encrypt with `django-fernet-fields` |
| 🐢 Email sending is synchronous | Adds latency under load | Async with **Celery + Redis** |
| 🔒 No HTTPS | Session/token exposure | TLS everywhere via nginx or a cloud provider |
| 🗄️ Single-server `SELECT FOR UPDATE` | Won't scale across read replicas | Route all writes to primary explicitly |
| 🗝️ `SECRET_KEY` is hardcoded in `settings.py` | Critical security hole | Load from environment variables |
| 🚫 No rate limiting | Booking/signup endpoints are exposed | Add `django-ratelimit` or nginx rate limits |

### 🔧 What Gets Fixed First

> **Token encryption** and **async email** — these two changes are required before any real patient data should be handled. Everything else is scalability; these two are safety.

---

## 📁 Project Structure

```
medibook/
├── hms/                          # Django project root
│   ├── apps/
│   │   ├── accounts/             # Auth, user roles, dashboards
│   │   ├── availability/         # Doctor slot management
│   │   ├── bookings/             # Booking flow + SELECT FOR UPDATE
│   │   └── calendar_integration/ # Google Calendar OAuth2 + events
│   ├── credentials.json          # Google OAuth2 credentials (local only)
│   ├── manage.py
│   └── settings.py
├── email-service/                # Serverless Node.js email microservice
│   ├── handler.js
│   ├── serverless.yml
│   └── .env.example
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🤝 Contributing

This project was built as an internship deliverable. If you're reviewing or extending it:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit with clear messages: `git commit -m "feat: add slot cancellation flow"`
4. Push and open a Pull Request

---

<div align="center">

---

*Built with care, engineered with intent.*

**MediBook HMS** — *Because the details matter in healthcare, and in code.*

</div>
