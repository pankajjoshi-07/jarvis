"""
Aegis AI Speech Processing Endpoint Handlers.
Wraps Whisper transcription uploads and Edge TTS synthesis requests.
"""

from fastapi import APIRouter, Depends, UploadFile, File
from app.core.di import inject
from app.schemas.voice import TTSRequest, TTSResponse, VoiceTranscriptionResponse
from app.services.speech.whisper_service import WhisperService
from app.services.speech.tts_service import TTSService

router = APIRouter()


@router.post("/transcribe", response_model=VoiceTranscriptionResponse)
async def upload_and_transcribe_audio(
    file: UploadFile = File(...),
    whisper_srv: WhisperService = Depends(inject(WhisperService))
):
    """
    Accepts mic audio chunks, saves locally, and outputs transcriped content string.
    """
    # Stub: writes the uploaded stream to a temporary location, then passes to whisper
    result = await whisper_srv.transcribe_audio("temp_mic_file.wav")
    return VoiceTranscriptionResponse(
        text=result["text"],
        language=result["language"],
        duration=result["duration"]
    )


@router.post("/synthesize", response_model=TTSResponse)
async def generate_speech_audio(
    req: TTSRequest,
    tts_srv: TTSService = Depends(inject(TTSService))
):
    """
    Synthesizes incoming text payloads and outputs the generated audio path on disk.
    """
    result = await tts_srv.generate_speech(req.text, "temp_output.wav", voice=req.voice)
    return TTSResponse(
        audio_file_path=result["audio_file_path"],
        duration_sec=result["duration_sec"]
    )
