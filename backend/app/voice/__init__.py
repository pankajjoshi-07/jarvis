"""
Aegis AI Voice Core Package.
Provides offline speech recognition, synthesis, wake word, and mic stream processing capabilities.
"""

from app.voice.logger import get_voice_logger
from app.voice.microphone import MicrophoneStream
from app.voice.wakeword import WakeWordService
from app.voice.conversation_manager import ConversationManager
from app.voice.tts import TTSService

__all__ = ["get_voice_logger", "MicrophoneStream", "WakeWordService", "ConversationManager", "TTSService"]
