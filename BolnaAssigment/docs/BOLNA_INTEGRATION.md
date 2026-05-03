# Bolna Voice AI Integration Guide

## Overview

This guide explains how to integrate the Payment Reconciliation API with Bolna Voice AI agent to enable voice-based invoice status checking.

---

## Architecture

```
┌──────────────┐
│  User Voice  │
└──────┬───────┘
       │ "Check invoice INV-101"
       │
       ▼
┌──────────────────────────┐
│  Bolna Voice AI Agent    │
│  ├─ NLU Engine           │
│  ├─ Entity Extraction    │
│  └─ HTTP Integration     │
└──────┬───────────────────┘
       │ GET /check-invoice/?id=INV-101
       │
       ▼
┌──────────────────────────┐
│  Django Backend API      │
│  ├─ Invoice Lookup       │
│  └─ Status Calculation   │
└──────┬───────────────────┘
       │ JSON Response
       │
       ▼
┌──────────────────────────┐
│  Bolna Response Engine   │
│  ├─ Parse JSON           │
│  ├─ Generate Speech      │
│  └─ Play Audio           │
└──────┬───────────────────┘
       │
       ▼
┌──────────────┐
│  User Hears  │
│  Voice Reply │
└──────────────┘
```

---

## Setup Steps

### Step 1: Deploy Backend

Ensure your Django backend is accessible from Bolna:

```bash
# Local development
python manage.py runserver

# Or deploy to Render/Railway (see README.md)
```

**Note:** Bolna needs a public URL, not localhost. Use Render or Railway deployment.

### Step 2: Create Bolna Agent

1. Go to [Bolna Dashboard](https://console.bolna.dev)
2. Create a new Agent
3. Configure Voice (choose input/output language)
4. Add an HTTP integration

### Step 3: Configure HTTP Integration

In Bolna Agent settings, add an HTTP integration:

**Integration Type:** `HTTP`

**Configuration:**

```yaml
http_integrations:
  - name: "check_payment_status"
    method: "GET"
    base_url: "https://your-backend-url.onrender.com"  # Replace with your URL
    endpoint: "/check-invoice/"
    headers:
      - name: "Content-Type"
        value: "application/json"
```

### Step 4: Create Agent Prompt

Add this system prompt to your Bolna agent:

```plaintext
You are a professional financial assistant for payment reconciliation.

Your primary role is to help users check the payment status of their invoices using a dedicated API.

## Instructions:
1. Listen carefully to the user's query
2. Extract the invoice ID (format: INV-XXX where XXX are numbers)
3. Call the payment status API with the extracted invoice ID
4. Parse the response and provide a clear, friendly voice response

## API Details:
- Endpoint: https://your-backend-url/check-invoice/
- Parameter: id={INVOICE_ID}
- Returns: JSON with status, expected amount, received amount, pending amount

## Response Guidelines:
- Always confirm which invoice you're checking
- Format amounts clearly (e.g., "one thousand two hundred rupees")
- If payment is pending, mention the pending amount
- Use professional but friendly tone
- Be concise but informative

## Examples:

User: "Check invoice 101"
Response: "Let me check invoice INV-101 for you. This invoice is fully paid. The expected amount was 1,200 rupees, and we have received the complete payment. All good!"

User: "What's the status of INV-102?"
Response: "Checking invoice INV-102... This invoice is pending payment. The expected amount is 800 rupees, but we haven't received any payment yet. Please contact the customer for payment."

User: "Is INV-103 paid?"
Response: "Checking invoice INV-103... This invoice is partially paid. We've received 300 rupees out of the expected 500 rupees. There's still a pending amount of 200 rupees."

User: "Check invoice 999"
Response: "I couldn't find invoice INV-999 in the system. Could you please verify the invoice number? The format should be INV-XXX where XXX are numbers."
```

---

## Bolna Configuration File (YAML)

Create a `bolna-agent-config.yaml` file:

```yaml
agent:
  name: "Payment Reconciliation Assistant"
  version: "1.0"
  language: "en"
  
agent_config:
  # Voice settings
  voice:
    input_voice_id: "default"  # User's voice input
    output_voice_id: "default" # Agent's voice output
    language: "en-IN"          # Indian English
  
  # System prompt
  system_prompt: |
    You are a professional financial assistant for payment reconciliation.
    
    Your role:
    - Extract invoice ID from user queries
    - Call the payment reconciliation API
    - Provide clear voice responses about payment status
    
    API Endpoint: https://your-backend-url/check-invoice/?id={INVOICE_ID}
    
    Response Format:
    - Always mention the invoice ID
    - State if it's Paid or Pending
    - If pending, mention the pending amount
    - Use friendly, professional tone
  
  # HTTP integrations
  integrations:
    http:
      - name: "check_invoice"
        method: "GET"
        base_url: "https://your-backend-url.onrender.com"
        endpoint: "/check-invoice/"
        timeout: 5
        retry:
          max_attempts: 2
          backoff_factor: 1
        headers:
          - name: "Content-Type"
            value: "application/json"
        params:
          - name: "id"
            type: "string"
            description: "Invoice ID to check"
            required: true
            from: "extracted_invoice_id"

  # Entity extraction
  entity_extraction:
    invoice_id:
      pattern: "INV-\\d{3}"
      description: "Invoice identifier in format INV-XXX"
      extraction_method: "regex"
  
  # Call handling
  call_config:
    max_call_duration: 600  # 10 minutes
    silence_timeout: 30     # seconds
    greeting: "Hello! I'm your payment reconciliation assistant. How can I help you today?"
    fallback_response: "I'm sorry, I didn't understand that. Could you please tell me the invoice number you'd like to check?"

# Logging and monitoring
logging:
  level: "INFO"
  format: "json"

monitoring:
  enable_metrics: true
  error_tracking: true
```

---

## API Response Handling

### Bolna Response Mapping

Map API response fields to voice output:

```yaml
response_mapping:
  success:
    type: "boolean"
    field: "success"
  
  invoice_id:
    type: "string"
    field: "invoiceId"
    format: "{field}"
  
  payment_status:
    type: "string"
    field: "status"
    mapping:
      "Paid": "fully paid"
      "Pending": "pending payment"
  
  expected_amount:
    type: "number"
    field: "expected"
    format: "{field} rupees"
  
  received_amount:
    type: "number"
    field: "received"
    format: "{field} rupees"
  
  pending_amount:
    type: "number"
    field: "mismatch"
    condition: "mismatch > 0"
    format: "{field} rupees pending"
```

---

## Voice Response Templates

### Paid Invoice Response

**Condition:** `status == "Paid" && mismatch == 0`

**Template:**
```
"Invoice {invoiceId} is fully paid. 
The expected amount was {expected} rupees, 
and we have received the complete payment. 
All good!"
```

### Pending Invoice Response

**Condition:** `status == "Pending" && received == 0`

**Template:**
```
"Invoice {invoiceId} is pending payment. 
The expected amount is {expected} rupees, 
but we haven't received any payment yet. 
Please follow up with the customer."
```

### Partially Paid Response

**Condition:** `status == "Pending" && received > 0`

**Template:**
```
"Invoice {invoiceId} is partially paid. 
We've received {received} rupees out of {expected} rupees. 
There's still a pending amount of {mismatch} rupees."
```

### Not Found Response

**Condition:** `success == false && error == "Invoice not found"`

**Template:**
```
"I couldn't find invoice {invoiceId} in the system. 
Could you please verify the invoice number? 
The format should be INV followed by three digits."
```

---

## Testing Bolna Integration

### Step 1: Local Testing

```bash
# Start Django server
python manage.py runserver

# Test API manually
curl "http://localhost:8000/check-invoice/?id=INV-101"
```

### Step 2: Bolna Test Tool

Use Bolna's test interface:
1. Open Bolna Dashboard
2. Go to your agent
3. Click "Test Agent"
4. Try voice commands:
   - "Check invoice 101"
   - "What's the status of INV-102?"
   - "Is INV-103 paid?"

### Step 3: Production Testing

After deployment:
1. Connect Bolna to production URL
2. Place test calls
3. Verify responses

---

## Error Handling

### API Errors

If the API returns an error, Bolna should respond with:

```plaintext
"I'm having trouble accessing the invoice system. 
Could you try again in a moment? 
If the problem persists, please contact support."
```

### Timeout Handling

If API request times out:

```plaintext
"The system is taking longer than expected. 
Please try again in a moment."
```

### Invalid Invoice ID

If extraction fails:

```plaintext
"I didn't catch the invoice number clearly. 
Could you please tell me the invoice ID? 
It should be in the format INV followed by three digits."
```

---

## Advanced Configuration

### Multi-Language Support

```yaml
languages:
  - code: "en-IN"
    name: "English (India)"
    currency: "INR"
    currency_format: "{amount} rupees"
  
  - code: "hi-IN"
    name: "Hindi"
    currency: "INR"
    currency_format: "{amount} rupये"
```

### Load Balancing

For high traffic, use multiple backend instances:

```yaml
integrations:
  http:
    - name: "check_invoice"
      method: "GET"
      base_url: "https://payment-api-1.onrender.com"
      fallback_urls:
        - "https://payment-api-2.onrender.com"
        - "https://payment-api-3.onrender.com"
```

### Caching

Add response caching to reduce API calls:

```yaml
caching:
  enabled: true
  ttl: 300  # 5 minutes
  key_format: "invoice:{invoice_id}"
```

---

## Deployment Checklist

- [ ] Django backend deployed to Render/Railway
- [ ] Backend URL is public and accessible
- [ ] CORS configured to allow Bolna domain
- [ ] Bolna HTTP integration added and tested
- [ ] System prompt created and verified
- [ ] Voice output language set correctly
- [ ] Test calls placed successfully
- [ ] Error responses configured
- [ ] Monitoring/logging enabled
- [ ] Analytics tracking enabled

---

## Production Best Practices

1. **Use API Keys:** Add authentication to prevent unauthorized access
   ```python
   @require_api_key
   def check_invoice(request):
       # Implementation
   ```

2. **Rate Limiting:** Prevent abuse
   ```python
   from django_ratelimit.decorators import ratelimit
   
   @ratelimit(key='user', rate='100/h')
   def check_invoice(request):
       # Implementation
   ```

3. **Logging:** Track all requests
   ```python
   logger.info(f"Invoice check: {invoice_id} by {user_id}")
   ```

4. **Monitoring:** Set up alerts for failures
   - Monitor API response times
   - Track error rates
   - Alert on downtime

5. **Security:** Use HTTPS only
   ```yaml
   integrations:
     http:
       - name: "check_invoice"
         base_url: "https://your-secure-url.com"  # HTTPS required
   ```

---

## Troubleshooting

### "Connection Refused" Error

**Solution:** Ensure backend is deployed and public URL is correct

### "Timeout" Error

**Solution:** Check backend response time, increase timeout in Bolna config

### Incorrect Invoice Numbers

**Solution:** Verify entity extraction pattern matches your invoice format

### Speech Output Issues

**Solution:** Check language setting, test voice output in Bolna test tool

---

## Example Conversation Flow

```
User (Voice): "Hi, can you check the status of invoice 101?"
     │
     ▼
Bolna (NLU): Extract invoice_id = "INV-101"
     │
     ▼
Bolna (HTTP): GET /check-invoice/?id=INV-101
     │
     ▼
Backend: {
  "success": true,
  "invoiceId": "INV-101",
  "status": "Paid",
  "expected": 1200,
  "received": 1200,
  "mismatch": 0
}
     │
     ▼
Bolna (Voice): "Invoice INV-101 is fully paid. 
                The expected amount was 1200 rupees,
                and we have received the complete payment."
     │
     ▼
User (Hears): ✓ Gets clear answer about invoice status
```

---

## Additional Resources

- [Bolna Documentation](https://docs.bolna.dev)
- [API Reference](API_DOCUMENTATION.md)
- [Django Backend Setup](README.md)
- [Quick Start Guide](QUICKSTART.md)

---

## Support

For issues with:
- **Bolna Setup:** Visit [Bolna Docs](https://docs.bolna.dev)
- **Django Backend:** See [README.md](README.md)
- **Integration:** Check this guide or contact support

---

**Ready to enable voice payments?** Deploy your backend and connect Bolna! 🎤
