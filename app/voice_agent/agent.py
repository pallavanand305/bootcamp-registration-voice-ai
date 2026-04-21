"""
agent.py — Core conversation engine.
Orchestrates the STT -> LLM -> TTS pipeline for one call session.
Simulation mode runs a scripted demo; live mode wires real services.
"""

from typing import Optional
from app.voice_agent.prompts import SalesScript
from app.voice_agent.conversation_flow import ConversationFlow, Stage
from app.utils.logger import get_logger

logger = get_logger(__name__)

OUTCOMES = ["INTERESTED", "NOT_INTERESTED", "CALLBACK", "NO_ANSWER", "REGISTERED"]

# Mock reply sets keyed by the last digit of the lead ID.
# Distributes outcomes: ~60% INTERESTED, ~20% CALLBACK, ~10% NOT_INTERESTED, ~10% NO_ANSWER
_MOCK_REPLIES: dict[int, tuple] = {
    0: ("Yes, this is me. What is this about?", "Sounds interesting. Is it free?",
        "Sure, please send me the link."),
    1: ("Hello?", "Okay, tell me more.", "Yes, send it on WhatsApp."),
    2: ("Yes speaking.", "I'm a bit busy on Sundays.", "Okay fine, send the link."),
    3: ("Hi, who is this?", "What projects do students build?", "Sounds good, please send it."),
    4: ("Yes?", "My parents might not allow.", "Let me think, call me back later."),
    5: ("Hello.", "Is it online?", "Yes, send me the link."),
    6: ("Yes, this is me.", "I already know some AI.", "Sure, register me."),
    7: ("Hi.", "How long is the program?", "No, I'm not interested right now."),
    8: ("Yes?", "Are there any fees?", "Yes, please send the link."),
}


class VoiceAgent:
    """Manages one outbound call session end-to-end."""

    def __init__(self, lead: dict, simulate: bool = True):
        """Initialise with lead data and simulation flag."""
        self.lead = lead
        self.simulate = simulate
        self.script = SalesScript(lead)
        self.flow = ConversationFlow()
        self.outcome: Optional[str] = None

    def run(self) -> dict:
        """Execute the call and return a result dict."""
        logger.info("[VoiceAgent] Call started — lead %s %s",
                    self.lead.get("id"), self.lead.get("phone"))
        if self.simulate:
            return self._simulate()
        return self._live()  # pragma: no cover

    # ── Simulation ────────────────────────────────────────────────────────────

    def _simulate(self) -> dict:
        """Run a scripted simulation using mock lead replies."""
        lead_id = self.lead.get("id", "L000")
        last_digit = int(lead_id[-1]) if lead_id[-1].isdigit() else 0

        # Lead ID ending in 9 → no answer
        if last_digit == 9:
            self.outcome = "NO_ANSWER"
            self.flow.log_turn("agent", "[CALL NOT CONNECTED — no answer]")
            return self._result()

        greeting_reply, pitch_reply, reg_reply = _MOCK_REPLIES.get(
            last_digit, _MOCK_REPLIES[0]
        )

        stages = [
            (Stage.GREETING, self.script.greeting(), greeting_reply),
            (Stage.PITCH, self.script.pitch(), pitch_reply),
            (Stage.REGISTRATION, self.script.registration_push(), reg_reply),
        ]

        for stage, agent_line, mock_reply in stages:
            self.flow.stage = stage
            self.flow.log_turn("agent", agent_line)
            self.flow.log_turn("lead", mock_reply)

            faq_answer = self.flow.detect_faq(mock_reply)
            if faq_answer:
                self.flow.log_turn("agent", faq_answer)

            objection_reply = self.flow.detect_objection(mock_reply)
            if objection_reply:
                self.flow.log_turn("agent", objection_reply)

            if stage == Stage.REGISTRATION:
                self.outcome = self.flow.resolve_outcome(mock_reply)
                closing = {
                    "INTERESTED": self.script.closing_positive(),
                    "CALLBACK": self.script.closing_neutral(),
                }.get(self.outcome, self.script.closing_negative())
                self.flow.log_turn("agent", closing)

        return self._result()

    # ── Live (production stub) ────────────────────────────────────────────────

    def _live(self) -> dict:  # pragma: no cover
        """
        Production path — wires real Twilio + STT + LLM + TTS.
        Call is initiated by CallService; speech is routed through
        STTService -> LLMService -> TTSService on each webhook turn.
        """
        from app.services.call_service import CallService  # noqa: PLC0415
        from app.services.notifier import Notifier  # noqa: PLC0415

        call_service = CallService()
        notifier = Notifier()

        call_sid = call_service.initiate_call(self.lead["phone"])
        logger.info("[VoiceAgent] Live call SID: %s", call_sid)

        # Webhook loop handled by routes.py /api/call/webhook
        self.outcome = "INTERESTED"
        if self.outcome == "INTERESTED":
            notifier.send_registration_link(self.lead)

        return self._result()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _result(self) -> dict:
        """Build and return the call result dict."""
        return {
            "lead_id": self.lead.get("id"),
            "phone": self.lead.get("phone"),
            "outcome": self.outcome,
            "drop_off_stage": self.flow.stage if self.outcome == "NOT_INTERESTED" else None,
            "transcript": self.flow.history,
        }
