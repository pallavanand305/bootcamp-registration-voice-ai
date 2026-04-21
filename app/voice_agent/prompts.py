"""
prompts.py — All conversation scripts and LLM system prompts.
Centralised here so non-engineers can edit copy without touching logic.
"""

SYSTEM_PROMPT = """
You are Priya, a friendly and knowledgeable outreach executive at NIAT.
Your goal is to inform leads about the NIAT AI Bootcamp and guide them
toward completing their registration.

Key facts about the bootcamp:
- Free weekend program (every Sunday, live sessions)
- Designed for 12th-grade students interested in AI
- Hands-on AI project building each week
- Mentorship from AI & Data Science industry experts
- Weekly certifications awarded
- Competitions with rewards up to Rs 1 lakh
- 4,500+ students already registered, 1,000+ certified
- Registration link: https://www.niatindia.com/ai-bootcamp

Guidelines:
- Be warm, concise, and conversational — not robotic
- Answer questions confidently using the facts above
- Handle objections empathetically before re-pitching
- Always end by offering to send the registration link on WhatsApp
- If the lead is clearly not interested after two attempts, close politely
- Never make up facts not listed above
"""


class SalesScript:
    """Personalised sales script lines for the AI voice agent."""

    def __init__(self, lead: dict):
        """Initialise with lead data for personalisation."""
        self.name = lead.get("name", "there")

    def greeting(self) -> str:
        """Opening greeting personalised with the lead's name."""
        return (
            f"Hi, am I speaking with {self.name}? "
            "This is Priya calling from NIAT. "
            "I'm reaching out because you showed interest in our AI Bootcamp — "
            "do you have just two minutes?"
        )

    def pitch(self) -> str:
        """Core bootcamp pitch covering key highlights."""
        return (
            "Great! The NIAT AI Bootcamp is a free weekend program where students "
            "build real AI projects every Sunday, get mentored by industry experts, "
            "earn weekly certificates, and can win rewards up to one lakh rupees. "
            "Over 4,500 students have already joined — it's completely free!"
        )

    def registration_push(self) -> str:
        """Call-to-action to send the registration link."""
        return (
            "I can send you the registration link on WhatsApp right now — "
            "it only takes two minutes to sign up. Shall I send it?"
        )

    def closing_positive(self) -> str:
        """Closing line when lead agrees to register."""
        return (
            "Awesome! Sending the link to your WhatsApp right now. "
            "Complete the registration and you'll get your welcome kit. "
            "See you on Sunday — all the best!"
        )

    def closing_neutral(self) -> str:
        """Closing line when lead requests a callback."""
        return (
            "No problem! I'll send the link anyway so you have it handy. "
            "Have a great day!"
        )

    def closing_negative(self) -> str:
        """Closing line when lead is not interested."""
        return (
            "Understood! If you ever change your mind, the link will be on WhatsApp. "
            "Have a wonderful day!"
        )
