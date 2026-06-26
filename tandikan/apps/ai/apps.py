"""
AI Context Endpoints — Structured JSON for Mynah orchestrator.
These endpoints provide pre-computed, AI-friendly data that Mynah's
Tool Router can consume directly.
"""

from django.apps import AppConfig


class AiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.ai'
    verbose_name = 'AI Context Endpoints'
