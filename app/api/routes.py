"""
routes.py — API routes.
Exposes endpoints for triggering calls, webhooks, and analytics.
"""

from fastapi import APIRouter

from analytics.metrics import MetricsTracker
from app.models.lead import Lead
from app.services.llm_service import LLMService
from app.services.notifier import Notifier
from app.utils.logger import get_logger
from app.voice_agent.agent import VoiceAgent

logger = get_logger(__name__)
router = APIRouter()
metrics = MetricsTracker()


@router.post("/call/trigger", summary="Trigger an outbound AI call for a lead")
def trigger_call(lead: Lead):
    """
    Accept a lead payload and initiate an outbound AI call.
    Runs in simulation mode by default (no Twilio credentials needed).
    Set TWILIO_ACCOUNT_SID in .env to switch to live mode.
    """
    logger.info("Triggering call for lead %s — %s", lead.id, lead.phone)
    agent = VoiceAgent(lead.model_dump())
    result = agent.run()
    metrics.log(result)

    if result.get("outcome") == "INTERESTED":
        Notifier().send_registration_link(lead.model_dump())

    return {"message": "Call completed", "result": result}


@router.post("/call/webhook", summary="Twilio webhook — receives live call speech events")
def call_webhook(payload: dict):
    """
    Receive real-time speech events from Twilio during a live call.
    Pass the lead's speech through LLMService and return a TwiML response.
    """
    speech_result = payload.get("SpeechResult", "")
    call_sid = payload.get("CallSid", "unknown")
    logger.info("[Webhook] CallSid=%s  speech='%s'", call_sid, speech_result)

    history = [{"speaker": "lead", "text": speech_result}]
    llm_reply = LLMService().generate_response(history)

    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f'<Say voice="Polly.Aditi" language="hi-IN">{llm_reply}</Say>'
        '<Gather input="speech" action="/api/call/webhook" timeout="5" speechTimeout="auto"/>'
        "</Response>"
    )
    return {"twiml": twiml}


@router.get("/analytics/funnel", summary="Get conversion funnel metrics")
def get_funnel():
    """Return the full call -> interest -> registration funnel with percentages."""
    return metrics.get_funnel()


@router.get("/analytics/logs", summary="Get all call logs with transcripts")
def get_logs():
    """Return raw call logs including full conversation transcripts."""
    return {"logs": metrics.get_logs()}
