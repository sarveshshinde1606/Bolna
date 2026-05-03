# API Documentation

## Payment Reconciliation API Reference

### Base URL
```
http://localhost:8000
```

---

## Endpoints

### 1. Check Invoice Status

**Endpoint:** `GET /check-invoice/`

**Description:** Check the payment status of an invoice

**Query Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `id` | string | Yes | Invoice ID (e.g., INV-101) |

**Example Requests:**

```bash
# cURL
curl "http://localhost:8000/check-invoice/?id=INV-101"

# JavaScript (Fetch)
fetch('/check-invoice/?id=INV-101')
    .then(res => res.json())
    .then(data => console.log(data));

# Python (requests)
import requests
response = requests.get('http://localhost:8000/check-invoice/?id=INV-101')
print(response.json())
```

---

## Response Formats

### Success Response (200 OK)

```json
{
    "success": true,
    "invoiceId": "INV-101",
    "status": "Paid",
    "expected": 1200,
    "received": 1200,
    "mismatch": 0,
    "message": "Invoice INV-101 payment status is Paid"
}
```

**Response Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Always true for successful responses |
| `invoiceId` | string | The invoice ID (uppercase) |
| `status` | string | "Paid" or "Pending" |
| `expected` | number | Expected payment amount |
| `received` | number | Amount received |
| `mismatch` | number | Difference (expected - received) |
| `message` | string | Human-readable status message |

---

### Error Responses

#### 400 - Missing Invoice ID

```json
{
    "success": false,
    "error": "Invoice ID is required",
    "message": "Please provide an invoice ID using ?id=INVOICE_ID"
}
```

#### 404 - Invoice Not Found

```json
{
    "success": false,
    "error": "Invoice not found",
    "message": "Invoice ID 'INV-999' does not exist in the system"
}
```

#### 500 - Server Error

```json
{
    "success": false,
    "error": "Server error",
    "message": "[Error details]"
}
```

---

## Status Logic

The API determines invoice status based on this logic:

```
If received >= expected:
    status = "Paid"
    mismatch = 0
Else:
    status = "Pending"
    mismatch = expected - received
```

---

## Mock Data

The API comes pre-loaded with the following invoices:

| Invoice ID | Expected | Received | Status | Mismatch |
|-----------|----------|----------|--------|----------|
| INV-101 | 1200 | 1200 | Paid | 0 |
| INV-102 | 800 | 0 | Pending | 800 |
| INV-103 | 500 | 300 | Pending | 200 |

---

## Usage Examples

### Example 1: Check Fully Paid Invoice

**Request:**
```bash
curl "http://localhost:8000/check-invoice/?id=INV-101"
```

**Response:**
```json
{
    "success": true,
    "invoiceId": "INV-101",
    "status": "Paid",
    "expected": 1200,
    "received": 1200,
    "mismatch": 0,
    "message": "Invoice INV-101 payment status is Paid"
}
```

### Example 2: Check Pending Invoice

**Request:**
```bash
curl "http://localhost:8000/check-invoice/?id=INV-102"
```

**Response:**
```json
{
    "success": true,
    "invoiceId": "INV-102",
    "status": "Pending",
    "expected": 800,
    "received": 0,
    "mismatch": 800,
    "message": "Invoice INV-102 payment status is Pending"
}
```

### Example 3: Check Partially Paid Invoice

**Request:**
```bash
curl "http://localhost:8000/check-invoice/?id=INV-103"
```

**Response:**
```json
{
    "success": true,
    "invoiceId": "INV-103",
    "status": "Pending",
    "expected": 500,
    "received": 300,
    "mismatch": 200,
    "message": "Invoice INV-103 payment status is Pending"
}
```

---

## CORS Headers

The API includes the following CORS headers for cross-origin requests:

```
Access-Control-Allow-Origin: http://localhost:3000, http://localhost:8000, etc.
Access-Control-Allow-Methods: GET, OPTIONS
Access-Control-Allow-Headers: Content-Type
Access-Control-Allow-Credentials: true
```

---

## Rate Limiting

Currently, there is no rate limiting applied. For production, implement rate limiting using `django-ratelimit`:

```bash
pip install django-ratelimit
```

---

## Authentication

The current API has no authentication. For production with Bolna integration, add API key authentication:

```python
from django.http import JsonResponse

def require_api_key(view_func):
    def wrapper(request, *args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if api_key != settings.BOLNA_API_KEY:
            return JsonResponse({'error': 'Unauthorized'}, status=401)
        return view_func(request, *args, **kwargs)
    return wrapper
```

Usage:
```bash
curl -H "X-API-Key: your-api-key" "http://localhost:8000/check-invoice/?id=INV-101"
```

---

## Integration with Bolna Voice AI

### Making Requests from Bolna

Bolna can call this API using HTTP integration:

```yaml
integrations:
  http:
    - name: "check_invoice"
      method: "GET"
      endpoint: "http://your-backend-url/check-invoice/"
      params:
        - name: "id"
          from: "invoice_id"  # From extracted entity
```

### Example Voice Interaction

**User:** "Check the status of invoice INV-101"

**Bolna Flow:**
1. Extract entity: `invoice_id = "INV-101"`
2. Call API: `GET /check-invoice/?id=INV-101`
3. Parse response
4. Generate speech: "Invoice INV-101 is paid. The expected amount was one thousand two hundred rupees and we have received one thousand two hundred rupees."

---

## Webhooks (Future)

Plan to add webhook support for payment status updates:

```bash
POST /webhooks/payment-update
```

Body:
```json
{
    "invoiceId": "INV-101",
    "newStatus": "Paid",
    "receivedAmount": 1200,
    "timestamp": "2026-05-03T18:30:00Z"
}
```

---

## Changelog

### v1.0 (Current)
- ✅ Invoice status checking
- ✅ CORS support
- ✅ Error handling
- ✅ Mock data

### v2.0 (Planned)
- 🔜 Database integration
- 🔜 Authentication
- 🔜 Rate limiting
- 🔜 Webhooks
- 🔜 Multiple currencies
- 🔜 Batch status check

---

## Support

For issues or questions:
1. Check the troubleshooting section in README.md
2. Review code comments in views.py
3. Test with the included mock data
