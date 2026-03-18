# CivicBridge Architecture

## Mission
CivicBridge bridges the urban-rural digital divide for civic complaints under Inclusive Digital Transformation.

## Channels
- Urban channel: web complaint intake from phone or browser.
- Rural channel: toll-free IVR intake powered by Twilio webhook flow.

Both channels are normalized into one complaint table and lifecycle.

## System Components
- Frontend (React, static modules): complaint portal, tracker, analytics, IVR simulation.
- Backend (FastAPI): API orchestration, validation, ticket lifecycle, officer workflows.
- Database (PostgreSQL): complaints, officers, complaint_history.
- AI module (rule based NLP): category, department, urgency, sentiment, summary.
- IVR module: language routing, speech processing adapter, complaint creation.
- Notifications: SMS and email adapters.

## Core Data Flow
1. Citizen submits complaint through web or IVR.
2. AI module classifies issue and computes urgency/sentiment.
3. Ticket ID is generated in format CB-2026-XXXX.
4. Complaint stored in PostgreSQL and history row created.
5. Cluster engine checks 500m density and raises alert if threshold is exceeded.
6. Officer dashboard APIs consume same complaint records.
7. Notification module sends confirmation and update alerts.

## Security Controls
- Input validation and normalization for text fields.
- Phone format validation.
- Upload restriction for image type and size.
- Basic endpoint rate limiting.
- Officer login with hashed password and short-lived token.

## Scalability Notes
- Current version uses direct SQL through psycopg2 for hackathon speed.
- Production evolution path: add Redis-backed rate limit, async queue for notifications, and provider-backed SMS/email services.
- Add object storage and virus scanning for uploaded media in production.
