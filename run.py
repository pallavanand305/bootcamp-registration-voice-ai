"""
run.py — Standalone simulation runner.
Runs the full AI calling pipeline without needing the FastAPI server.
Demonstrates: AI voice outreach, lead engagement, conversation handling,
registration-driving logic, outcome tracking, and analytics.
"""

import csv
import logging

from analytics.metrics import MetricsTracker
from app.services.notifier import Notifier
from app.voice_agent.agent import VoiceAgent

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
)

MAX_ATTEMPTS = 3
notifier = Notifier()


def load_leads(path: str = "data/sample_leads.csv") -> list:
    """Load leads from a CSV file and return as a list of dicts."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


_DIVIDER = "     " + "-" * 55


def print_transcript(transcript: list) -> None:
    """Print a formatted conversation transcript."""
    print(_DIVIDER)
    for turn in transcript:
        speaker = "[Agent]" if turn["speaker"] == "agent" else "[Lead] "
        print(f"     |  {speaker}: {turn['text']}")
    print(_DIVIDER)


def main() -> None:
    """Run the full simulation pipeline and print analytics."""
    print("\n" + "=" * 60)
    print("  NIAT AI Bootcamp -- Voice Calling System")
    print("  bootcamp-registration-voice-ai")
    print("  github.com/pallavanand305/bootcamp-registration-voice-ai")
    print("=" * 60 + "\n")

    tracker = MetricsTracker()
    leads = load_leads()

    for lead in leads:
        lead["attempt_count"] = int(lead.get("attempt_count", 0))
        if lead["status"] not in ("PENDING", "CALLBACK"):
            continue
        if lead["attempt_count"] >= MAX_ATTEMPTS:
            print(f"  [SKIP]  {lead['name']} — max attempts reached")
            continue

        print(f"\n  [CALL]  {lead['name']} ({lead['phone']}) — source: {lead['source']}")

        agent = VoiceAgent(lead, simulate=True)
        result = agent.run()
        tracker.log(result)

        outcome = result["outcome"]

        if outcome == "INTERESTED":
            print("  [OK]    INTERESTED — sending WhatsApp registration link")
            notifier.send_registration_link(lead)
            print_transcript(result["transcript"])

        elif outcome == "CALLBACK":
            print("  [CB]    CALLBACK — follow-up scheduled")
            notifier.send_callback_reminder(lead)
            print_transcript(result["transcript"])

        elif outcome == "NOT_INTERESTED":
            print("  [NO]    NOT INTERESTED — lead suppressed")
            print_transcript(result["transcript"])

        elif outcome == "NO_ANSWER":
            attempt = lead["attempt_count"] + 1
            print(f"  [NA]    NO ANSWER — retry queue (attempt {attempt}/{MAX_ATTEMPTS})")

    tracker.print_report()


if __name__ == "__main__":
    main()
