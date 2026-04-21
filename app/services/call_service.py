"""
call_service.py — Twilio integration for outbound calling.
Set TWILIO_ACCOUNT_SID in .env to switch from simulation to live mode.
"""

import os
from app.utils.logger import get_logger

logger = get_logger(__name__)

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://your-server.com/api/call/webhook")


class CallService:
    """Handles outbound call initiation and Twilio webhook processing."""

    def initiate_call(self, to_number: str) -> str:
        """
        Initiates an outbound call via Twilio.
        Returns the Twilio call SID, or a mock SID in simulation mode.
        """
        if not TWILIO_ACCOUNT_SID:
            logger.info("[CallService] SIMULATION — would call %s", to_number)
            return "SIM_CALL_SID_001"

        try:
            from twilio.rest import Client  # type: ignore  # noqa: PLC0415
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            call = client.calls.create(
                to=to_number,
                from_=TWILIO_FROM_NUMBER,
                url=WEBHOOK_URL,
            )
            logger.info("[CallService] Call initiated — SID: %s", call.sid)
            return call.sid
        except Exception as exc:  # noqa: BLE001
            logger.error("[CallService] Failed to initiate call: %s", exc)
            raise

    def handle_webhook(self, payload: dict) -> str:
        """
        Handles incoming Twilio webhook events during a live call.
        Returns a TwiML string instructing Twilio what to say/do next.
        """
        speech_result = payload.get("SpeechResult", "")
        logger.info("[CallService] Webhook received — speech: '%s'", speech_result)

        twiml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            "<Response>"
            '<Say voice="Polly.Aditi" language="hi-IN">'
            "Thank you for your response. Let me connect you with more details."
            "</Say>"
            '<Gather input="speech" action="/api/call/webhook" timeout="5"/>'
            "</Response>"
        )
        return twiml
