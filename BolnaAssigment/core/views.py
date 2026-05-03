"""Views for the payment reconciliation dashboard and invoice API."""

import json
import re

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
from django.views.decorators.http import require_POST


INVOICES = {
    "INV-101": {"expected": 1200, "received": 1200},
    "INV-102": {"expected": 800, "received": 0},
    "INV-103": {"expected": 500, "received": 300},
}


def index(request):
    """Render the frontend dashboard."""
    return render(request, "index.html")


def get_invoice_status(invoice_id):
    """Return invoice status data or None when the invoice is unknown."""
    invoice = INVOICES.get(invoice_id)
    if invoice is None:
        return None

    expected = invoice["expected"]
    received = invoice["received"]
    mismatch = expected - received
    status = "paid" if received >= expected else "pending"

    return {
        "invoiceId": invoice_id,
        "status": status,
        "expected": expected,
        "received": received,
        "mismatch": mismatch,
    }


def extract_invoice_id(text):
    """Extract invoice IDs like INV-101 from natural language text."""
    normalized_text = text.upper()
    match = re.search(r"\bINV[-\s]?\d{3,}\b", normalized_text)
    if match:
        return match.group(0).replace(" ", "-")

    number_match = re.search(r"\b\d{3,}\b", normalized_text)
    if number_match:
        return f"INV-{number_match.group(0)}"

    return ""


def voice_reply(invoice_data):
    """Format a concise response suitable for a voice AI agent."""
    return (
        f"Status: {invoice_data['status']}. "
        f"Expected amount is {invoice_data['expected']}, received amount is "
        f"{invoice_data['received']}, mismatch is {invoice_data['mismatch']}."
    )


@require_GET
def check_invoice(request):
    """Return payment reconciliation status for an invoice ID."""
    invoice_id = request.GET.get("id", "").strip().upper()

    if not invoice_id:
        return JsonResponse(
            {
                "error": "Invoice ID is required",
                "message": "Provide an invoice ID with /check-invoice?id=INV-101.",
            },
            status=400,
        )

    invoice_data = get_invoice_status(invoice_id)
    if invoice_data is None:
        return JsonResponse(
            {
                "error": "Invoice not found",
                "message": f"No invoice exists for ID {invoice_id}.",
            },
            status=404,
        )

    return JsonResponse(invoice_data)


@csrf_exempt
@require_POST
def bolna_webhook(request):
    """Webhook-style endpoint for Bolna or the local voice demo."""
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse(
            {
                "error": "Invalid JSON",
                "reply": "I could not read that request. Please try again.",
            },
            status=400,
        )

    transcript = (
        payload.get("transcript")
        or payload.get("query")
        or payload.get("message")
        or payload.get("user_input")
        or ""
    )
    invoice_id = (payload.get("invoiceId") or extract_invoice_id(transcript)).strip().upper()

    if not invoice_id:
        return JsonResponse(
            {
                "error": "Invoice ID is required",
                "reply": "Please provide an invoice ID, for example INV-101.",
            },
            status=400,
        )

    invoice_data = get_invoice_status(invoice_id)
    if invoice_data is None:
        return JsonResponse(
            {
                "error": "Invoice not found",
                "invoiceId": invoice_id,
                "reply": "Invoice not found",
            },
            status=404,
        )

    return JsonResponse(
        {
            "reply": voice_reply(invoice_data),
            "invoice": invoice_data,
            "workflow": {
                "input": transcript,
                "agentAction": "Extract invoice ID and call reconciliation API",
                "backendLogic": "Compare received amount with expected amount",
                "outcomeMetric": "Average invoice status lookup time under 10 seconds",
            },
        }
    )
