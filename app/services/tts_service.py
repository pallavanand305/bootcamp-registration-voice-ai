"""
tts_service.py — Text-to-Speech integration (ElevenLabs / Azure TTS).
Converts agent text responses to natural-sounding audio.
"""

import os
from app.utils.logger import get_logger

logger = get_logger(__name__)

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")


class TTSService:
    """Synthesises speech audio from text using ElevenLabs Multilingual v2."""

    def synthesize(self, text: str) -> bytes:
        """
        Converts text to speech audio bytes.
        Returns empty bytes if no API key is configured
        (Twilio <Say> handles TTS in that case).
        """
        if not ELEVENLABS_API_KEY:
            logger.info("[TTSService] No API key — Twilio <Say> will handle TTS.")
            return b""

        try:
            from elevenlabs import ElevenLabs  # type: ignore  # noqa: PLC0415
            client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
            audio = client.text_to_speech.convert(
                voice_id=ELEVENLABS_VOICE_ID,
                text=text,
                model_id="eleven_multilingual_v2",
            )
            logger.info("[TTSService] Synthesised %d chars of speech.", len(text))
            return audio
        except Exception as exc:  # noqa: BLE001
            logger.error("[TTSService] Error: %s", exc)
            return b""
