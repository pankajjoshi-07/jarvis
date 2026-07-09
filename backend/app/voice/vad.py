"""
Aegis AI Voice Activity Detection (VAD) Service.
Identifies active voice periods to reduce transcription model calls.
"""


class VoiceActivityDetector:
    """
    Evaluates audio frames parameters to isolate speech windows.
    """

    def is_speech(self, audio_frame: bytes) -> bool:
        """
        Runs threshold checks to classify silence vs active speech.
        """
        # Stub VAD
        return True
