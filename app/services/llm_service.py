"""
llm_service.py — OpenAI / LLM integration.
Generates dynamic agent responses based on conversation history.
"""

import os
from app.voice_agent.prompts import SYSTEM_PROMPT
from app.utils.logger import get_logger

logger = get_logger(__name__)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o")


class LLMService:
    """Generates conversational responses using an LLM (OpenAI GPT-4o)."""

    def generate_response(self, conversation_history: list) -> str:
        """
        Sends conversation history to the LLM and returns the next agent reply.
        Falls back to a canned response if no API key is configured.
        """
        if not OPENAI_API_KEY:
            logger.info("[LLMService] No API key — returning simulated response.")
            return self._fallback_response()

        try:
            from openai import OpenAI  # type: ignore  # noqa: PLC0415
            client = OpenAI(api_key=OPENAI_API_KEY)

            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            for turn in conversation_history:
                role = "assistant" if turn["speaker"] == "agent" else "user"
                messages.append({"role": role, "content": turn["text"]})

            response = client.chat.completions.create(
                model=LLM_MODEL,
                messages=messages,
                max_tokens=200,
                temperature=0.7,
            )
            reply = response.choices[0].message.content.strip()
            logger.info("[LLMService] Response: %s...", reply[:80])
            return reply

        except Exception as exc:  # noqa: BLE001
            logger.error("[LLMService] Error: %s", exc)
            return self._fallback_response()

    def _fallback_response(self) -> str:
        """Returns a safe default response when LLM is unavailable."""
        return (
            "That's a great point! The NIAT AI Bootcamp is free, runs every Sunday, "
            "and has helped 4,500+ students. Shall I send you the registration link on WhatsApp?"
        )
