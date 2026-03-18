# CivicBridge API Documentation

## Base URL
- Local: http://localhost:8000

## Endpoints

### POST /complaint
Creates a complaint from urban web/mobile flow.

Multipart fields:
- citizen_name
- phone
- location
- latitude
- longitude
- category
- description
- channel
- village
- language
- image

Returns:
- ticket_id
- category
- department
- urgency
- sentiment
- summary
- resolution_eta
- duplicate_of
- cluster_alert

### GET /complaint/{ticket_id}
Returns a complaint for tracking.

### GET /complaints
Lists complaints.

Query parameters:
- status
- category
- channel

### PUT /complaint/{ticket_id}/status
Updates complaint status.

JSON body:
- status: Pending | In Progress | Resolved
- updated_by
- notes

### GET /analytics
Returns dashboard and transparency metrics.

### POST /ivr/call
Twilio/IVR webhook endpoint.

Expected form fields:
- Digits (1 Tamil, 2 Hindi, 3 Telugu, 4 English)
- CallerName
- Village
- SpeechResult or RecordingUrl
- DaysIssueExists
- From

## Officer APIs

### POST /officers/register
Registers officer.

### POST /officers/login
Returns auth token.

### GET /officers/complaints?token=...&status=...
Returns department complaints for logged officer.

### PUT /officers/complaints/{ticket_id}/escalate
Logs escalation in complaint history.

## Run Locally
1. Copy .env.example to .env and adjust values if needed.
2. Start services with docker compose up --build.
3. Open frontend/index.html in a local static server.
4. Health check: GET /health.
