"""
URL configuration for the core app.
Maps URL patterns to views.
"""

from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.index, name="index"),
    path("check-invoice", views.check_invoice, name="check_invoice"),
    path("check-invoice/", views.check_invoice),
    path("bolna-webhook", views.bolna_webhook, name="bolna_webhook"),
    path("bolna-webhook/", views.bolna_webhook),
]
