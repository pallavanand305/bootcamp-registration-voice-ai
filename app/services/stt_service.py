"""
stt_service.py — Speech-to-Text integration (Deepgram / Google STT).
Converts lead's audio stream to text during a live call.
"""

import os
from app.utils.logger import get_logger

logger = get_logger(__name__)

DEEPGRAM_API_KEY = os.getenv("DEEPGRAM_API_KEY", "")


class STTService:
    """Transcribes audio bytes to text using Deepgram Nova-2."""

    def transcribe(self, audio_bytes: bytes, language: str = "hi-en") -> str:
        """
        Transcribes audio bytes to text.
        Supports Hindi-English code-switching (language='hi-en').
        Returns mock text if no API key is configured.
        """
        if not DEEPGRAM_API_KEY:
            logger.info("[STTService] No API key — returning mock transcript.")
            return "Yes, please send me the registration link."

        try:
            from deepgram import DeepgramClient, PrerecordedOptions  # type: ignore  # noqa: PLC0415
            client = DeepgramClient(DEEPGRAM_API_KEY)
            options = PrerecordedOptions(model="nova-2", language=language)
            response = client.listen.prerecorded.v("1").transcribe_file(
                {"buffer": audio_bytes}, options
            )
            transcript = response["results"]["channels"][0]["alternatives"][0]["transcript"]
            logger.info("[STTService] Transcript: %s", transcript)
            return transcript
        except Exception as exc:  # noqa: BLE001
            logger.error("[STTService] Error: %s", exc)
            return ""
