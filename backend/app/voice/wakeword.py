"""
Aegis AI Wake Word Service using openWakeWord.
Provides offline keyword spot detection and offline speech transcription using faster-whisper.
"""

import numpy as np
import threading
import time
from typing import Callable, Optional
from faster_whisper import WhisperModel
from app.voice.microphone import MicrophoneStream
from app.voice.logger import get_voice_logger

logger = get_voice_logger()

class WakeWordService:
    """
    Background worker that listens to mic streams and fires a callback
    when the "Hey Jarvis" phrase is spotted.
    """

    def __init__(
        self,
        model_size: str = "small.en",
        rms_threshold: float = 0.015,
        silence_duration_limit: float = 0.8,
        wake_threshold: float = 0.5
    ):
        self.model_size = model_size
        self.rms_threshold = rms_threshold
        self.silence_duration_limit = silence_duration_limit
        self.wake_threshold = wake_threshold

        self.mic: Optional[MicrophoneStream] = None
        self._model: Optional[WhisperModel] = None
        self._oww_model = None
        self._vad_model = None
        
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._model_lock = threading.Lock()
        self._callback_lock = threading.Lock()
        
        self._wake_triggered = False

    def _lazy_init_model(self) -> None:
        """Asynchronously loads the Whisper engine on demand."""
        with self._model_lock:
            if self._model is None:
                logger.info(f"Loading speech transcriber model '{self.model_size}' offline...")
                self._model = WhisperModel(self.model_size, device="cpu", compute_type="int8")
                logger.info("Speech transcriber model loaded successfully.")

    def _lazy_init_oww(self) -> None:
        """Asynchronously loads the openWakeWord ONNX engines on demand."""
        with self._model_lock:
            if self._oww_model is None:
                logger.info("Loading openWakeWord model ('hey_jarvis') offline...")
                from openwakeword.model import Model
                
                self._oww_model = Model(
                    wakeword_models=["hey_jarvis"],
                    inference_framework="onnx"
                )
                
                if not hasattr(self._oww_model, "models") or not self._oww_model.models:
                    raise RuntimeError("openWakeWord model failed to load.")

    def _lazy_init_vad(self) -> None:
        """Asynchronously loads the Silero VAD engine on demand."""
        with self._model_lock:
            if self._vad_model is None:
                logger.info("Loading Silero VAD model offline...")
                from silero_vad import load_silero_vad
                self._vad_model = load_silero_vad()
                logger.info("Silero VAD model loaded successfully.")

    def start_listening(self, on_wake_word_callback: Callable[[], None]) -> None:
        """Spawns microphone listener loops in background threads using openWakeWord."""
        with self._callback_lock:
            if self._running:
                logger.warning("Wake word listener is already running.")
                return

            self._lazy_init_oww()
            
            # Reset prediction and audio feature buffers to prevent immediate retriggering
            if self._oww_model is not None:
                self._oww_model.reset()

            self._wake_triggered = False

            self.mic = MicrophoneStream(
                rate=16000,
                channels=1,
                chunk_size=1280,
                rms_threshold=self.rms_threshold,
                silence_duration_limit=self.silence_duration_limit
            )

            if not self.mic.open():
                logger.error("Failed to open microphone.")
                return

            self._running = True
            self._thread = threading.Thread(
                target=self._run_loop,
                args=(on_wake_word_callback,),
                daemon=True
            )
            self._thread.start()
            logger.info("WakeWordService started listening.")

    def _run_loop(self, callback: Callable[[], None]) -> None:
        """Continuous streaming feed for openWakeWord triggers check."""
        while self._running:
            if self.mic._stream is None:
                if not self.mic.open():
                    time.sleep(1)
                    continue

            try:
                data = self.mic._stream.read(1280, exception_on_overflow=False)
                shorts = np.frombuffer(data, dtype=np.int16)
            except Exception as e:
                logger.error(f"Mic read failed in wake loop: {e}")
                self.mic.close()
                time.sleep(1)
                continue

            predictions = self._oww_model.predict(shorts)
            if not predictions or not isinstance(predictions, dict):
                continue

            for name, score in predictions.items():
                if "hey_jarvis" in name.lower() and score > self.wake_threshold:
                    with self._callback_lock:
                        if self._wake_triggered:
                            continue

                        logger.info("Wake detected")
                        self._wake_triggered = True
                        self._running = False
                        
                        # Stop microphone immediately
                        if self.mic:
                            self.mic.close()
                        
                        # Execute callback in a separate thread to avoid blocking loop/deadlocks
                        threading.Thread(target=callback, daemon=True).start()
                        break

    def stop_listening(self) -> None:
        """Cleanly terminates the listening thread and releases hardware resource handles."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
            self._thread = None
        if self.mic:
            self.mic.close()
        logger.info("WakeWordService stopped listening.")

    def transcribe(self, audio_bytes: bytes) -> str:
        """
        Transcribes PCM 16-bit audio bytes to a string text output.
        Uses Silero VAD to protect CPU load and filter out static noise blocks.
        """
        if not audio_bytes:
            return ""

        self._lazy_init_vad()
        self._lazy_init_model()

        shorts = np.frombuffer(audio_bytes, dtype=np.int16)
        audio_np = shorts.astype(np.float32) / 32768.0

        # Log recording metrics
        rms = np.sqrt(np.mean(shorts.astype(np.float64) ** 2)) / 32768.0 if len(shorts) > 0 else 0.0
        duration = len(shorts) / 16000.0
        logger.info(f"RMS level: {rms:.5f}")
        logger.info(f"Recording duration: {duration:.2f} seconds")
        logger.info(f"Number of recorded samples: {len(shorts)}")

        # Run Silero VAD evaluation to verify speech blocks exist
        try:
            import torch
            from silero_vad import get_speech_timestamps
            audio_tensor = torch.FloatTensor(audio_np)
            speech_timestamps = get_speech_timestamps(audio_tensor, self._vad_model, sampling_rate=16000)
            
            if not speech_timestamps:
                logger.info("Silero VAD: No active speech detected in audio. Skipping transcription.")
                return ""
        except Exception as e:
            logger.error(f"Silero VAD evaluation failed: {e}. Falling back to default transcription...")

        logger.info("Transcribing")
        try:
            segments, _ = self._model.transcribe(
                audio_np,
                beam_size=5,
                best_of=5,
                temperature=0,
                condition_on_previous_text=False,
                language="en",
                vad_filter=True
            )
            segment_list = list(segments)
            text = " ".join([seg.text for seg in segment_list]).strip()
            
            if segment_list:
                avg_conf = np.mean([np.exp(seg.avg_logprob) for seg in segment_list])
                logger.info(f"Whisper Confidence: {avg_conf:.4f}")
            else:
                logger.info("Whisper Confidence: 0.0000")

            return text
        except Exception as e:
            logger.error(f"Transcription failed: {e}")
            return ""
