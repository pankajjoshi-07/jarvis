"""
Aegis AI Conversation Flow Manager.
Orchestrates the sequence between wake-word triggers, speech synthesis replies,
active command recording sessions, and Speech-to-Text evaluations.
Implements a strict finite state machine (FSM).
"""

import time
import threading
from enum import Enum, auto
from typing import Callable, Optional
from app.voice.logger import get_voice_logger
from app.voice.wakeword import WakeWordService
from app.voice.microphone import MicrophoneStream
from app.voice.tts import TTSService
from app.voice.intent_router import classify_intent_result, Intent
from app.routers.dispatcher import dispatch
from app.routers import browser_router
from app.memory.memory_manager import add_conversation

logger = get_voice_logger()

class VoiceState(Enum):
    """Voice Core FSM states."""
    IDLE = auto()
    WAKE_DETECTED = auto()
    SPEAKING = auto()
    LISTENING = auto()
    PROCESSING = auto()
    CONVERSATION_ACTIVE = auto()

class ConversationManager:
    """
    FSM orchestrator for Voice Core loops.
    """

    def __init__(
        self,
        model_size: str = "small.en",
        rms_threshold: float = 0.015,
        silence_duration_limit: float = 0.8,
        command_timeout_sec: float = 8.0
    ):
        self.model_size = model_size
        self.rms_threshold = rms_threshold
        self.silence_duration_limit = silence_duration_limit
        self.command_timeout_sec = command_timeout_sec

        # Initialize services
        self.wakeword_service = WakeWordService(
            model_size=model_size,
            rms_threshold=rms_threshold,
            silence_duration_limit=silence_duration_limit
        )
        self.tts_service = TTSService()

        self._active_mic: Optional[MicrophoneStream] = None
        self._state_lock = threading.Lock()
        self._state = VoiceState.IDLE
        
        self._running = False
        self._cancel_trigger = False

    def _transition_to(self, new_state: VoiceState) -> None:
        """Transitions to a new state and logs the transaction."""
        with self._state_lock:
            old_state_name = self._state.name
            self._state = new_state
            logger.info(f"[VoiceState] Transition: {old_state_name} -> {new_state.name}")

    @property
    def state(self) -> VoiceState:
        """Returns the current state."""
        with self._state_lock:
            return self._state

    def start(self, on_command_received: Callable[[str], None]) -> None:
        """Starts the main conversation manager loop, enabling wake word checks."""
        with self._state_lock:
            if self._running:
                logger.warning("ConversationManager is already active.")
                return
            self._running = True
            self._cancel_trigger = False
            self._state = VoiceState.IDLE
            
        logger.info("Initializing ConversationManager models...")
        self.wakeword_service._lazy_init_model()
        self.tts_service._lazy_load_voice()
        
        logger.info("ConversationManager ready. Starting wake word detection...")
        self._start_wakeword_loop(on_command_received)

    def _start_wakeword_loop(self, on_command_callback: Callable[[str], None]) -> None:
        """Helper to start wake word listening."""
        if not self._running:
            return

        def on_wake():
            with self._state_lock:
                if self._state != VoiceState.IDLE:
                    return
                self._state = VoiceState.WAKE_DETECTED
                logger.info(f"[VoiceState] Transition: IDLE -> WAKE_DETECTED")

            # Execute the synchronous loop transition sequence
            self._handle_wake_trigger(on_command_callback)

        self._transition_to(VoiceState.IDLE)
        self.wakeword_service.start_listening(on_wake)

    def _handle_wake_trigger(self, on_command_callback: Callable[[str], None]) -> None:
        """Transition from wake-state to listening session."""
        # Stop wake-word recording immediately
        self.wakeword_service.stop_listening()

        self._transition_to(VoiceState.SPEAKING)
        logger.info("Playing TTS")
        self.tts_service.speak("Yes?", block=True)

        # Wait 300 ms before opening microphone
        time.sleep(0.3)

        self._transition_to(VoiceState.CONVERSATION_ACTIVE)
        logger.info("Conversation started")
        exit_phrases = ["goodbye", "bye", "sleep", "stop listening"]

        while self._running:
            try:
                self._transition_to(VoiceState.LISTENING)
                logger.info("Recording started")
                command_audio = self._record_user_command(timeout_sec=10.0)
                
                if not command_audio:
                    logger.info("Silence timeout (10 seconds) or cancellation requested. Exiting conversation mode.")
                    break

                self._transition_to(VoiceState.PROCESSING)
                transcription = self.wakeword_service.transcribe(command_audio)
                if transcription:
                    logger.info(f"Recognized: {transcription}")
                    
                    # Check for exit commands
                    cleaned_trans = transcription.lower().strip()
                    if any(phrase in cleaned_trans for phrase in exit_phrases):
                        logger.info(f"Exit phrase matched: '{cleaned_trans}'. Exiting conversation mode.")
                        self._transition_to(VoiceState.SPEAKING)
                        self.tts_service.speak("Goodbye.", block=True)
                        break

                    # Log user turn in short-term memory
                    add_conversation("user", transcription)
                    
                    # 1. Intent classification
                    result = classify_intent_result(transcription)

                    # 3. Log details
                    logger.info(f"Transcription: {transcription}")
                    logger.info(f"Intent: {result.intent.value}")
                    logger.info(f"Match score: {result.match_score:.2f}")
                    logger.info(f"Reason: {result.reason}")

                    # 2. Route based on intent via central dispatcher
                    self._transition_to(VoiceState.SPEAKING)
                    if result.intent == Intent.UNKNOWN:
                        reply = "Sorry, I didn't understand that."
                        add_conversation("assistant", reply)
                        self.tts_service.speak(reply, block=True)
                    elif result.intent == Intent.BROWSER_AUTOMATION:
                        logger.info("Detected Browser Automation Intent")
                        logger.info("Executing Browser Router")
                        dispatch_res = browser_router.search(transcription)
                        if not dispatch_res:
                            reply = "Sorry, I didn't understand that."
                            add_conversation("assistant", reply)
                            self.tts_service.speak(reply, block=True)
                    else:
                        dispatch_res = dispatch(result.intent, transcription)
                        if result.intent in (Intent.AI_CHAT, Intent.VISION):
                            # For AI chat and Vision queries, dispatch_res is the reply string from local LLM
                            reply = dispatch_res
                            add_conversation("assistant", reply)
                            self.tts_service.speak(reply, block=True)
                        else:
                            # Command routers return boolean indicating execution success status
                            if not dispatch_res:
                                reply = "Sorry, I didn't understand that."
                                add_conversation("assistant", reply)
                                self.tts_service.speak(reply, block=True)

                    on_command_callback(transcription)
                else:
                    logger.info("Unknown command or empty transcription.")
                logger.info("Waiting for next command...")
            except Exception as loop_err:
                logger.error(f"Error in conversation loop turn: {loop_err}")

            # Transition back to CONVERSATION_ACTIVE before next iteration
            self._transition_to(VoiceState.CONVERSATION_ACTIVE)

        logger.info("Conversation ended")
        logger.info("Returning to wake-word mode")
        # Reconnect back to wake word listening loop
        self._start_wakeword_loop(on_command_callback)

    def _record_user_command(self, timeout_sec: Optional[float] = None) -> Optional[bytes]:
        """
        Records microphone input until silence is detected,
        incorporating timeout parameters.
        """
        self._active_mic = MicrophoneStream(
            rms_threshold=self.rms_threshold,
            silence_duration_limit=self.silence_duration_limit
        )

        if not self._active_mic.open():
            logger.error("Failed to open microphone for command recording.")
            return None

        recorded_payload = None
        command_event = threading.Event()
        start_time = time.time()
        active_timeout = timeout_sec or self.command_timeout_sec

        def on_speech_complete(audio_bytes: bytes) -> None:
            nonlocal recorded_payload
            recorded_payload = audio_bytes
            command_event.set()

        def stop_trigger() -> bool:
            if self._cancel_trigger:
                logger.info("Cancellation requested during listening.")
                return True
            if time.time() - start_time > active_timeout:
                if self._active_mic and self._active_mic.active_recording:
                    return False
                logger.warning("Listening timeout: No speech finished within time limits.")
                return True
            return command_event.is_set()

        try:
            self._active_mic.start_recording_loop(on_speech_complete, stop_trigger)
        except Exception as e:
            logger.error(f"Error in command recording loop: {e}")
        finally:
            self._active_mic.close()
            self._active_mic = None

        return recorded_payload

    def cancel_active_session(self) -> None:
        """Interrupts and cancels any active command listening immediately."""
        logger.info("Interrupting active conversation session...")
        self._cancel_trigger = True

    def stop(self) -> None:
        """Gracefully halts the manager, releasing all thread loops."""
        logger.info("Stopping ConversationManager...")
        with self._state_lock:
            self._running = False
        self.wakeword_service.stop_listening()
        self.cancel_active_session()
        logger.info("ConversationManager stopped.")
