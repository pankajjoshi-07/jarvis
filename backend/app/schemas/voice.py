"""
Pydantic Schemas for Aegis AI voice commands and text-to-speech audio streams.
"""

from typing import Optional
from pydantic import BaseModel, Field


class VoiceTranscriptionRequest(BaseModel):
    """Pydantic payload containing path to local microphone audio chunks."""
    audio_file_path: str = Field(..., description="Absolute path to the audio file on local disk.")


class VoiceTranscriptionResponse(BaseModel):
    """Pydantic return containing transcribing results."""
    text: str
    language: str
    duration: float


class TTSRequest(BaseModel):
    """Pydantic request detailing text content to synthesize."""
    text: str = Field(..., min_length=1)
    voice: Optional[str] = None
    rate: Optional[str] = None
    volume: Optional[str] = None


class TTSResponse(BaseModel):
    """Pydantic return containing local file path of generated audio."""
    audio_file_path: str
    duration_sec: float
