"""
conversation_flow.py — Manages conversation state and stage transitions.
"""

from enum import Enum
from app.utils.logger import get_logger

logger = get_logger(__name__)


class Stage(str, Enum):
    """Stages of the AI voice agent conversation."""

    GREETING = "greeting"
    PITCH = "pitch"
    FAQ = "faq"
    OBJECTION = "objection"
    REGISTRATION = "registration"
    CLOSING = "closing"
    ENDED = "ended"


FAQ_MAP = {
    "free": "The bootcamp is completely free — no fees at all.",
    "cost": "The bootcamp is completely free — no fees at all.",
    "fees": "The bootcamp is completely free — no fees at all.",
    "sunday": "Yes, all live sessions are every Sunday so it won't affect your school week.",
    "certificate": "You earn a certificate every week after completing the session and project.",
    "project": "Each week you build a hands-on AI project — classifiers, chatbots, and more.",
    "reward": "Top performers win rewards worth up to one lakh rupees through competitions.",
    "eligibility": "Designed for 12th-grade students, but anyone passionate about AI can join.",
    "duration": "Sessions run every Sunday. Join anytime and learn at your own pace.",
    "online": "Yes, all sessions are conducted online via live video classes.",
}

OBJECTION_MAP = {
    "busy": "That's exactly why it's only on Sundays — just a few hours a week.",
    "parents": (
        "Many parents love that it's free, online, and gives a certified skill. "
        "Want me to send a parent-friendly overview?"
    ),
    "not interested": (
        "Totally fine! It's free and only on Sundays. "
        "I'll leave the link on WhatsApp just in case."
    ),
    "already know": (
        "Great foundation! The bootcamp goes beyond basics — "
        "real projects and competitions to build your portfolio."
    ),
    "no time": "Just a few hours every Sunday. Many students balance it with school easily.",
    "later": "Sure! I'll send the link so you have it whenever you're ready.",
}


class ConversationFlow:
    """Tracks conversation stage and history; detects FAQs and objections."""

    def __init__(self):
        """Initialise at the GREETING stage with an empty history."""
        self.stage = Stage.GREETING
        self.history: list = []

    def advance(self) -> None:
        """Move to the next stage in the conversation."""
        transitions = {
            Stage.GREETING: Stage.PITCH,
            Stage.PITCH: Stage.REGISTRATION,
            Stage.FAQ: Stage.REGISTRATION,
            Stage.OBJECTION: Stage.REGISTRATION,
            Stage.REGISTRATION: Stage.CLOSING,
            Stage.CLOSING: Stage.ENDED,
        }
        self.stage = transitions.get(self.stage, Stage.ENDED)
        logger.debug("[Flow] Stage -> %s", self.stage)

    def detect_faq(self, text: str) -> str | None:
        """Return an FAQ answer if the text matches a known question, else None."""
        text_lower = text.lower()
        for keyword, answer in FAQ_MAP.items():
            if keyword in text_lower:
                self.stage = Stage.FAQ
                return answer
        return None

    def detect_objection(self, text: str) -> str | None:
        """Return an objection rebuttal if the text matches a known objection, else None."""
        text_lower = text.lower()
        for keyword, rebuttal in OBJECTION_MAP.items():
            if keyword in text_lower:
                self.stage = Stage.OBJECTION
                return rebuttal
        return None

    def resolve_outcome(self, reply: str) -> str:
        """Classify the lead's final reply into an outcome string."""
        r = reply.lower()
        if any(w in r for w in ["send", "yes", "sure", "okay", "register", "link"]):
            return "INTERESTED"
        if any(w in r for w in ["call back", "later", "tomorrow"]):
            return "CALLBACK"
        if any(w in r for w in ["no", "not interested", "busy", "can't"]):
            return "NOT_INTERESTED"
        return "INTERESTED"

    def log_turn(self, speaker: str, text: str) -> None:
        """Append a conversation turn to the history."""
        self.history.append({"speaker": speaker, "text": text, "stage": self.stage})
