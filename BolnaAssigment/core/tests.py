from django.test import TestCase
from django.urls import reverse


class CheckInvoiceApiTests(TestCase):
    def test_paid_invoice_response(self):
        response = self.client.get(reverse("core:check_invoice"), {"id": "INV-101"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "invoiceId": "INV-101",
                "status": "paid",
                "expected": 1200,
                "received": 1200,
                "mismatch": 0,
            },
        )

    def test_invalid_invoice_response(self):
        response = self.client.get(reverse("core:check_invoice"), {"id": "INV-999"})

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"], "Invoice not found")

    def test_bolna_webhook_extracts_invoice_from_transcript(self):
        response = self.client.post(
            reverse("core:bolna_webhook"),
            data={"transcript": "Can you check payment for invoice INV-103?"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["invoice"]["status"], "pending")
        self.assertEqual(
            response.json()["reply"],
            "Status: pending. Expected amount is 500, received amount is 300, mismatch is 200.",
        )

    def test_bolna_webhook_accepts_invoice_number_without_prefix(self):
        response = self.client.post(
            reverse("core:bolna_webhook"),
            data={"transcript": "Can you check invoice 103?"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["invoice"]["invoiceId"], "INV-103")

    def test_bolna_webhook_accepts_invoice_id_field(self):
        response = self.client.post(
            reverse("core:bolna_webhook"),
            data={"transcript": "please check this", "invoiceId": "INV-102"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["invoice"]["invoiceId"], "INV-102")

    def test_bolna_webhook_unknown_invoice_reply_is_exact(self):
        response = self.client.post(
            reverse("core:bolna_webhook"),
            data={"transcript": "Can you check payment for invoice INV-999?"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["reply"], "Invoice not found")
