"""Shared configuration for InvestLab E2E tests."""
import os

APP_URL = os.getenv("APP_URL", "http://localhost:5173")
API_URL = os.getenv("API_URL", "http://localhost:8000")
HEADLESS = os.getenv("HEADLESS", "true").lower() != "false"
