"""
Aegis AI Whisper Audio Transcription Service.
Uses Faster Whisper to perform local speech-to-text decoding.
"""

from typing import Dict, Any, Optional
from app.core.config import settings


class WhisperService:
    """
    Local speech transcription service.
    Translates user audio inputs to string text structures.
    """

    def __init__(self) -> None:
        """Initializes model settings."""
        self.model_size = settings.speech.whisper.model_size
        self.device = settings.speech.whisper.device
        self.compute_type = settings.speech.whisper.compute_type
        # Boilerplate: self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)

    async def transcribe_audio(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Parses the audio file and returns text transcription contents.
        """
        # Stub implementation
        return {
            "text": "This is a stub audio transcription message.",
            "language": "en",
            "duration": 2.5
        }
