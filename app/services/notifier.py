"""
notifier.py — Sends registration links via WhatsApp / SMS after a successful call.
Set WHATSAPP_API_URL + WHATSAPP_TOKEN in .env for production use.
"""

import os
from app.utils.logger import get_logger

logger = get_logger(__name__)

REGISTRATION_URL = "https://www.niatindia.com/ai-bootcamp"
WHATSAPP_API_URL = os.getenv("WHATSAPP_API_URL", "")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "")


class Notifier:
    """Delivers registration links and reminders via WhatsApp / SMS."""

    def send_registration_link(self, lead: dict) -> None:
        """
        Sends the registration link to the lead via WhatsApp.
        Falls back to console log if no API credentials are set.
        """
        phone = lead.get("phone")
        name = lead.get("name", "there")
        lead_id = lead.get("id", "")

        message = (
            f"Hi {name}! As promised, here's your NIAT AI Bootcamp registration link: "
            f"{REGISTRATION_URL}?ref={lead_id} — "
            "It only takes 2 minutes. See you on Sunday! \U0001f680"
        )

        if not WHATSAPP_API_URL:
            logger.info("[Notifier] SIMULATION — WhatsApp to %s: %s", phone, message)
            print(f"  \U0001f4f2  WhatsApp \u2192 {phone}: {message}")
            return

        try:
            import requests  # type: ignore  # noqa: PLC0415
            headers = {
                "Authorization": f"Bearer {WHATSAPP_TOKEN}",
                "Content-Type": "application/json",
            }
            payload = {
                "messaging_product": "whatsapp",
                "to": phone,
                "type": "text",
                "text": {"body": message},
            }
            resp = requests.post(WHATSAPP_API_URL, json=payload, headers=headers, timeout=10)
            resp.raise_for_status()
            logger.info("[Notifier] WhatsApp sent to %s — status %s", phone, resp.status_code)
        except Exception as exc:  # noqa: BLE001
            logger.error("[Notifier] Failed to send WhatsApp to %s: %s", phone, exc)

    def send_callback_reminder(self, lead: dict) -> None:
        """Sends a follow-up reminder for leads who requested a callback."""
        phone = lead.get("phone")
        message = (
            "Hi! We tried reaching you about the free NIAT AI Bootcamp. "
            f"Register here: {REGISTRATION_URL} — it's completely free!"
        )
        logger.info("[Notifier] Callback reminder \u2192 %s: %s", phone, message)
        print(f"  \U0001f4f2  Reminder \u2192 {phone}: {message}")
