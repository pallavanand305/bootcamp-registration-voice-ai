"""
test_agent.py — Unit tests for voice agent, conversation flow, prompts, and notifier.
"""

import pytest
from app.voice_agent.agent import VoiceAgent
from app.voice_agent.conversation_flow import ConversationFlow, Stage
from app.voice_agent.prompts import SalesScript
from app.services.notifier import Notifier

# Lead IDs ending in specific digits trigger specific outcomes (see agent._simulate)
LEAD_INTERESTED     = {"id": "L001", "name": "Arjun",  "phone": "+910000000001", "source": "offline"}
LEAD_NOT_INTERESTED = {"id": "L007", "name": "Rohan",  "phone": "+910000000007", "source": "offline"}
LEAD_CALLBACK       = {"id": "L004", "name": "Sneha",  "phone": "+910000000004", "source": "offline"}
LEAD_NO_ANSWER      = {"id": "L009", "name": "Vikram", "phone": "+910000000009", "source": "offline"}


# ── VoiceAgent — outcome paths ────────────────────────────────────────────────

def test_agent_returns_result_structure():
    result = VoiceAgent(LEAD_INTERESTED).run()
    assert "outcome" in result
    assert "transcript" in result
    assert "lead_id" in result
    assert "phone" in result
    assert isinstance(result["transcript"], list)


def test_agent_outcome_is_valid():
    result = VoiceAgent(LEAD_INTERESTED).run()
    valid = ["INTERESTED", "NOT_INTERESTED", "CALLBACK", "NO_ANSWER", "REGISTERED"]
    assert result["outcome"] in valid


def test_agent_outcome_interested():
    result = VoiceAgent(LEAD_INTERESTED).run()
    assert result["outcome"] == "INTERESTED"


def test_agent_outcome_not_interested():
    result = VoiceAgent(LEAD_NOT_INTERESTED).run()
    assert result["outcome"] == "NOT_INTERESTED"


def test_agent_outcome_callback():
    result = VoiceAgent(LEAD_CALLBACK).run()
    assert result["outcome"] == "CALLBACK"


def test_agent_outcome_no_answer():
    result = VoiceAgent(LEAD_NO_ANSWER).run()
    assert result["outcome"] == "NO_ANSWER"


def test_agent_transcript_has_entries_for_connected_call():
    result = VoiceAgent(LEAD_INTERESTED).run()
    assert len(result["transcript"]) >= 3


def test_agent_no_answer_has_no_transcript_turns_beyond_one():
    result = VoiceAgent(LEAD_NO_ANSWER).run()
    # Only one log entry for the no-answer event
    assert len(result["transcript"]) == 1


def test_agent_drop_off_stage_set_for_not_interested():
    result = VoiceAgent(LEAD_NOT_INTERESTED).run()
    assert result["drop_off_stage"] is not None


def test_agent_drop_off_stage_none_for_interested():
    result = VoiceAgent(LEAD_INTERESTED).run()
    assert result["drop_off_stage"] is None


# ── ConversationFlow ──────────────────────────────────────────────────────────

def test_faq_detected_for_free():
    flow = ConversationFlow()
    answer = flow.detect_faq("Is it free?")
    assert answer is not None
    assert "free" in answer.lower()


def test_faq_detected_for_certificate():
    flow = ConversationFlow()
    answer = flow.detect_faq("Do I get a certificate?")
    assert answer is not None


def test_faq_not_detected_for_irrelevant():
    flow = ConversationFlow()
    assert flow.detect_faq("What is the weather?") is None


def test_objection_detected_for_busy():
    flow = ConversationFlow()
    rebuttal = flow.detect_objection("I am busy on Sundays")
    assert rebuttal is not None


def test_objection_detected_for_parents():
    flow = ConversationFlow()
    rebuttal = flow.detect_objection("My parents won't allow")
    assert rebuttal is not None


def test_objection_not_detected_for_positive():
    flow = ConversationFlow()
    assert flow.detect_objection("Sounds great!") is None


def test_resolve_outcome_interested():
    flow = ConversationFlow()
    assert flow.resolve_outcome("Sure, send me the link") == "INTERESTED"


def test_resolve_outcome_callback():
    flow = ConversationFlow()
    assert flow.resolve_outcome("Call me back later") == "CALLBACK"


def test_resolve_outcome_not_interested():
    flow = ConversationFlow()
    assert flow.resolve_outcome("No, I'm not interested") == "NOT_INTERESTED"


def test_stage_advance_greeting_to_pitch():
    flow = ConversationFlow()
    assert flow.stage == Stage.GREETING
    flow.advance()
    assert flow.stage == Stage.PITCH


def test_stage_advance_pitch_to_registration():
    flow = ConversationFlow()
    flow.stage = Stage.PITCH
    flow.advance()
    assert flow.stage == Stage.REGISTRATION


# ── SalesScript ───────────────────────────────────────────────────────────────

def test_greeting_contains_name():
    script = SalesScript({"name": "Arjun"})
    assert "Arjun" in script.greeting()


def test_pitch_mentions_free():
    script = SalesScript({"name": "Arjun"})
    assert "free" in script.pitch().lower()


def test_pitch_mentions_sunday():
    script = SalesScript({"name": "Arjun"})
    assert "sunday" in script.pitch().lower()


def test_registration_push_mentions_whatsapp():
    script = SalesScript({"name": "Arjun"})
    assert "whatsapp" in script.registration_push().lower()


# ── Notifier ──────────────────────────────────────────────────────────────────

def test_notifier_send_registration_link_simulation(capsys):
    notifier = Notifier()
    lead = {"id": "T001", "name": "Test User", "phone": "+910000000000"}
    notifier.send_registration_link(lead)
    captured = capsys.readouterr()
    assert "niatindia.com" in captured.out
    assert "+910000000000" in captured.out


def test_notifier_send_callback_reminder_simulation(capsys):
    notifier = Notifier()
    lead = {"id": "T002", "name": "Test User 2", "phone": "+910000000001"}
    notifier.send_callback_reminder(lead)
    captured = capsys.readouterr()
    assert "+910000000001" in captured.out
