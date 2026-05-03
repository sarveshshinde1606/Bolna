# Voice-based Payment Reconciliation Assistant

A Django full stack application for an enterprise accounts receivable workflow: checking invoice payment status from a web dashboard or through a Bolna Voice AI agent.

## 1. Enterprise Use Case

**Use case:** Accounts receivable teams at a B2B company need to answer customer and internal finance queries like "Has invoice INV-103 been paid?" without opening spreadsheets, ERP exports, or bank reconciliation reports.

**Problem:** Manual invoice lookup is slow, repetitive, and error-prone. Support or finance operators often need to switch tools just to confirm whether a payment was received.

**Workflow:**

```text
User asks about invoice status
  -> Web app or Bolna voice agent captures invoice ID
  -> Django backend checks mock reconciliation data
  -> Backend compares expected vs received amount
  -> User receives payment status and mismatch amount
```

**Outcome metric:** Reduce average invoice status lookup time to under 10 seconds per query.

## 2. Architecture

```text
User
  |
  | voice/text query
  v
Web App or Bolna Agent
  |
  | GET /check-invoice?id=INV-103
  | POST /bolna-webhook
  v
Django Backend
  |
  | expected vs received payment logic
  v
JSON Output
  |
  v
Dashboard result card or voice-ready response
```

## 3. Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Django |
| Frontend | Django Templates, HTML, CSS, JavaScript |
| API | Django JsonResponse |
| Voice integration | Bolna webhook/API action |
| CORS | django-cors-headers |
| Data | In-memory mock invoice dictionary |
| Deployment | Render or Railway with Gunicorn |

## 4. Folder Structure

```text
backend/
  manage.py
  requirements.txt
  paymentreconciliation/
    settings.py
    urls.py
    asgi.py
    wsgi.py
  core/
    views.py
    urls.py
    tests.py
    templates/
      index.html
```

## 5. Backend Logic

Mock invoice data:

```python
INVOICES = {
    "INV-101": {"expected": 1200, "received": 1200},
    "INV-102": {"expected": 800, "received": 0},
    "INV-103": {"expected": 500, "received": 300},
}
```

Status logic:

```text
If received >= expected: status = "Paid"
Else: status = "Pending"

mismatch = expected - received
```

## 6. Run Locally

From the repository root:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

If your machine already has Django installed through Anaconda, this also works:

```bash
cd backend
/opt/anaconda3/bin/python3 manage.py runserver
```

## 7. API Endpoints

### Check Invoice

```http
GET /check-invoice?id=INVOICE_ID
```

Example:

```bash
curl "http://127.0.0.1:8000/check-invoice?id=INV-103"
```

Response:

```json
{
  "invoiceId": "INV-103",
  "status": "Pending",
  "expected": 500,
  "received": 300,
  "mismatch": 200
}
```

Invalid invoice:

```json
{
  "error": "Invoice not found",
  "message": "No invoice exists for ID INV-999."
}
```

### Bolna Webhook

```http
POST /bolna-webhook
Content-Type: application/json
```

Request:

```json
{
  "transcript": "Can you check whether invoice INV-103 has been paid?"
}
```

Response:

```json
{
  "reply": "Invoice INV-103 is Pending. Expected amount is 500, received amount is 300, and mismatch is 200.",
  "invoice": {
    "invoiceId": "INV-103",
    "status": "Pending",
    "expected": 500,
    "received": 300,
    "mismatch": 200
  }
}
```

## 8. Web App

The frontend is served from `backend/core/templates/index.html`.

It includes:

- Manual invoice ID lookup
- Loading state
- Error state
- Result card
- Voice agent panel with microphone input and spoken response
- Full flow display: User -> Web app -> Bolna-style webhook -> Django logic -> Output

The local voice agent uses browser APIs:

- `SpeechRecognition` / `webkitSpeechRecognition` to capture the user's spoken invoice query
- `POST /bolna-webhook` to run the same backend flow Bolna would call
- `speechSynthesis` to speak the assistant response back to the user

Use Chrome or Edge for the microphone demo. Some browsers do not support the Web Speech API.

## 9. Bolna Agent Setup

The repository includes the backend webhook and local browser voice agent. To create the hosted Bolna agent, create an agent inside the Bolna dashboard and connect it to the deployed Django webhook below.

Webhook URL:

```text
https://YOUR-DOMAIN/bolna-webhook
```

Method:

```text
POST
```

Headers:

```text
Content-Type: application/json
```

Body:

```json
{
  "transcript": "{{user_transcript}}"
}
```

Structured prompt:

```text
You are a financial assistant for enterprise payment reconciliation.

Goal:
Help finance and support users check invoice payment status quickly.

Instructions:
1. Listen to the user's request and identify an invoice ID. Invoice IDs look like INV-101, INV-102, or INV-103.
2. If the user does not provide an invoice ID, ask for it.
3. Call the webhook:
   POST https://YOUR-DOMAIN/bolna-webhook
   Body: {"transcript": "<user transcript>"}
4. Use the webhook reply to answer the user.
5. If an invoice is pending, clearly mention expected amount, received amount, and mismatch.
6. If an invoice is not found, politely say that the invoice ID does not exist.

Keep the answer short, direct, and professional.

Example:
User: "Can you check invoice INV-103?"
Assistant: "Invoice INV-103 is Pending. Expected amount is 500, received amount is 300, and mismatch is 200."
```

## 10. Demo Flow for Screen Recording

Recommended recording script:

1. Open `http://127.0.0.1:8000/`.
2. Show the enterprise use case and outcome metric at the top of the page.
3. In Web App Lookup, click `INV-101` and show the Paid result.
4. Click `INV-103` and show the Pending result with mismatch.
5. In Voice Agent, click `Start Listening` and say: `Can you check whether invoice INV-103 has been paid?`
6. Allow microphone access if the browser asks.
7. Show the flow: User -> Web app -> Bolna-style webhook -> Django logic -> Output.
8. Show the voice-ready response.
9. The browser speaks the assistant response aloud.

This demonstrates:

```text
User -> Web app -> Agent webhook -> Backend logic -> Output
```

## 11. Deployment

### Render

1. Push the repository to GitHub.
2. Create a Render Web Service.
3. Set root directory to `backend`.
4. Build command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

5. Start command:

```bash
gunicorn paymentreconciliation.wsgi:application
```

6. Environment variables:

```text
DJANGO_SECRET_KEY=<secure-secret>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=<your-render-domain>
CORS_ALLOWED_ORIGINS=https://<your-bolna-or-frontend-origin>
```

### Railway

1. Create a Railway project from GitHub.
2. Set service root directory to `backend`.
3. Add the same environment variables.
4. Use start command:

```bash
gunicorn paymentreconciliation.wsgi:application
```

### Static Frontend Handling

The frontend is a Django template served at `/`. Production static collection is configured with:

```bash
python manage.py collectstatic --noinput
```

`STATIC_ROOT` is `backend/staticfiles`.

## 12. Submission Checklist

- Screen recording of the full flow
- GitHub repository link
- Deployed Render/Railway link if available
- README with problem statement, architecture, setup, API examples, Bolna prompt, and deployment notes

## 13. Code Quality

- Shared reconciliation logic lives in `get_invoice_status()`.
- Voice response formatting lives in `voice_reply()`.
- API routes are isolated in `core/urls.py`.
- CORS is enabled for external API access.
- Tests cover direct API lookup and transcript-based webhook lookup.
