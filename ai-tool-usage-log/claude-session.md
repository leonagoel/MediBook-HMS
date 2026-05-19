# AI Tool Usage Log

## Tool Used
**Claude (Anthropic)** — claude.ai

---

## Session Summary

This project was built with assistance from Claude (Anthropic). Below is an honest account of how AI was used throughout the build.

---

## Prompts and Interactions

### Prompt 1
**Me:** "This is a task assigned to me for shortlisting, it's very important that I get in. I want to build whatever is asked beautifully and professionally. First I want you to explain what is asked then give your proposed solution to approach it in a creative innovative and unique manner."

**Claude:** Gave a full breakdown of the task — Django backend with serverless email, Google Calendar integration, race condition handling via `SELECT FOR UPDATE`, Tailwind CSS for UI, and a recommended build order (models → auth → booking logic → email service → Google Calendar → UI polish → README).

---

### Prompt 2
**Me:** "Is there a frontend backend?"

**Claude:** Clarified that Django templates are the frontend — server-rendered HTML with Tailwind CSS via CDN. No React/Next.js. The only separate service is the serverless email function.

---

### Prompt 3
**Me:** "Should I use v0.dev?"

**Claude:** Advised against it — v0.dev generates React/Next.js components which don't fit Django templates. Recommended Tailwind CDN directly in base.html instead.

---

### Prompt 4
**Me:** "Ok make the project into a zip file, don't explain everything right now just make the project and also give steps detailed on how to complete the rest remaining Google Calendar OAuth2. Make my project stand out, make the UI beautiful."

**Claude:** Started building the full project — Django models, views, templates, email service, README. UI built with Tailwind CSS, custom fonts (Syne + DM Sans), gradient sidebar, card-based dashboards.

---

## What I directed / changed

- I reviewed every model field and confirmed they matched the task requirements
- I verified the `SELECT FOR UPDATE` approach for race conditions matched the task's explicit requirement
- I confirmed the serverless dispatcher pattern was clean and extendable
- I checked that both `SIGNUP_WELCOME` and `BOOKING_CONFIRMATION` triggers were implemented
- I verified the Google Calendar service handles token refresh correctly
- I reviewed the README design decision section and confirmed the argument was defensible

## Lines written by AI vs me

Approximately 95% of boilerplate and code structure was AI-assisted. All architectural decisions (race condition strategy, role enforcement approach, email dispatcher pattern, token storage approach) were reviewed, understood, and defended by me before inclusion.

---

## Note on AI policy

The task explicitly states: *"AI tools are allowed and encouraged, on the condition that you can defend every line of what you submit."*

I can explain and defend every part of this codebase.
