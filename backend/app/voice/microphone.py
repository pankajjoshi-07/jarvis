"""
Aegis AI Microphone Streaming Module.
Provides robust 16 kHz mono PCM audio recording, rolling pre-buffer,
RMS voice activity detection, adaptive silence tracking, and device recovery.
"""

import time
import pyaudio
import numpy as np
import threading
from typing import Callable, Optional
from app.voice.logger import get_voice_logger

logger = get_voice_logger()

class MicrophoneStream:
    """
    Thread-safe microphone recorder interfacing with native PyAudio streams.
    Implements a robust voice detection recording loop.
    """

    def __init__(
        self,
        rate: int = 16000,
        channels: int = 1,
        chunk_size: int = 1024,
        rms_threshold: float = 0.02,
        silence_duration_limit: float = 0.8
    ):
        self.rate = rate
        self.channels = channels
        self.chunk_size = chunk_size
        self.rms_threshold = rms_threshold
        self.silence_duration_limit = silence_duration_limit
        self.format = pyaudio.paInt16

        self._audio: Optional[pyaudio.PyAudio] = None
        self._stream: Optional[pyaudio.Stream] = None
        self._lock = threading.Lock()
        
        self.active_recording = False
        self._running = False
        self.ambient_rms = None
        self.current_threshold = rms_threshold

    def open(self) -> bool:
        """Initializes PyAudio stream. Returns True on success, False otherwise."""
        with self._lock:
            try:
                if self._audio is None:
                    self._audio = pyaudio.PyAudio()
                if self._stream is None:
                    self._stream = self._audio.open(
                        format=self.format,
                        channels=self.channels,
                        rate=self.rate,
                        input=True,
                        frames_per_buffer=self.chunk_size
                    )
                try:
                    default_device = self._audio.get_default_input_device_info()
                    dev_index = default_device.get('index')
                    dev_name = default_device.get('name')
                    logger.info(f"Selected input device index: {dev_index}, Name: {dev_name}")
                except Exception as e:
                    logger.warning(f"Could not retrieve default input device info: {e}")
                logger.info("Microphone input stream opened successfully.")
                return True
            except Exception as e:
                logger.warning(f"Failed to access microphone hardware: {e}")
                self._cleanup_unsafe()
                return False

    def _cleanup_unsafe(self) -> None:
        """Performs teardown of handles without acquiring locks."""
        try:
            if self._stream:
                self._stream.stop_stream()
                self._stream.close()
        except Exception as e:
            logger.debug(f"Error during stream close: {e}")
        finally:
            self._stream = None

        try:
            if self._audio:
                self._audio.terminate()
        except Exception as e:
            logger.debug(f"Error during PyAudio termination: {e}")
        finally:
            self._audio = None

    def close(self) -> None:
        """Closes stream cleanly with lock safety."""
        with self._lock:
            logger.info("Closing microphone input stream...")
            self._cleanup_unsafe()

    def calculate_rms(self, frame: bytes) -> float:
        """Extracts volume amplitude bounds to track active speech."""
        if not frame:
            return 0.0
        count = len(frame) / 2
        shorts = np.frombuffer(frame, dtype=np.int16)
        sum_squares = np.sum(shorts.astype(np.float64) ** 2)
        return np.sqrt(sum_squares / count) / 32768.0

    def normalize_gain(self, audio_bytes: bytes) -> bytes:
        """Applies automatic microphone gain normalization to standard levels."""
        if not audio_bytes:
            return audio_bytes
        shorts = np.frombuffer(audio_bytes, dtype=np.int16)
        if len(shorts) == 0:
            return audio_bytes
        max_val = np.max(np.abs(shorts))
        if max_val > 0:
            # Scale max amplitude to 28000 in 16-bit space
            scale = 28000.0 / max_val
            normalized = np.clip(shorts * scale, -32768, 32767).astype(np.int16)
            return normalized.tobytes()
        return audio_bytes

    def simple_noise_reduction(self, audio_bytes: bytes) -> bytes:
        """Performs simple noise reduction by DC offset removal and 3-point moving average smoothing."""
        if not audio_bytes:
            return audio_bytes
        shorts = np.frombuffer(audio_bytes, dtype=np.int16)
        if len(shorts) == 0:
            return audio_bytes

        # DC offset removal
        shorts_clean = shorts - np.mean(shorts)

        # 3-point moving average filter using NumPy convolve
        smoothed = np.convolve(shorts_clean, np.ones(3)/3.0, mode='same')

        cleaned = np.clip(smoothed, -32768, 32767).astype(np.int16)
        return cleaned.tobytes()

    def start_recording_loop(
        self,
        on_speech_completed: Callable[[bytes], None],
        stop_trigger: Callable[[], bool]
    ) -> None:
        """
        Records complete user speech.
        Starts when voice is detected and ends only after continuous silence.
        """
        self.active_recording = False
        voice_frames = []
        silence_start_time = None
        speech_start_time = None

        # 0.5 sec audio before speech (avoids cutting first word)
        pre_buffer = []
        pre_buffer_chunks = int(0.5 * self.rate / self.chunk_size)

        self._running = True

        while self._running:
            # Bypasses stop trigger timeout if actively recording
            if stop_trigger():
                if not self.active_recording:
                    break

            if self._stream is None:
                if not self.open():
                    time.sleep(1)
                    continue

            try:
                data = self._stream.read(
                    self.chunk_size,
                    exception_on_overflow=False
                )
            except Exception as e:
                logger.error(f"Mic read failed: {e}")
                self.close()
                self.active_recording = False
                time.sleep(1)
                continue

            rms = self.calculate_rms(data)
            logger.info(f"Current RMS: {rms:.5f} | Current threshold: {self.current_threshold:.5f}")

            # Auto-tune RMS threshold based on ambient noise floor
            if not self.active_recording:
                if self.ambient_rms is None:
                    self.ambient_rms = rms
                else:
                    self.ambient_rms = self.ambient_rms * 0.98 + rms * 0.02
                
                # Dynamic threshold is 1.8x ambient RMS, clamped between 0.005 and 0.05
                self.current_threshold = np.clip(self.ambient_rms * 1.8, 0.005, 0.05)

            # Maintain rolling pre-buffer
            pre_buffer.append(data)
            if len(pre_buffer) > pre_buffer_chunks:
                pre_buffer.pop(0)

            # Speech Started
            if rms > self.current_threshold:
                if not self.active_recording:
                    logger.info("Speech detected: True")
                    logger.info(f"Speech detected (Dynamic RMS Threshold: {self.current_threshold:.5f}).")
                    self.active_recording = True
                    speech_start_time = time.time()
                    voice_frames = pre_buffer.copy()

                voice_frames.append(data)
                silence_start_time = None

            # During Silence
            else:
                if self.active_recording:
                    voice_frames.append(data)

                    if silence_start_time is None:
                        silence_start_time = time.time()
                    elif time.time() - silence_start_time >= self.silence_duration_limit:
                        logger.info("Speech ended: True")
                        duration_sec = time.time() - speech_start_time if speech_start_time else 0.0
                        logger.info(f"Recording duration: {duration_sec:.2f} seconds")
                        logger.info(f"Speech completed. Frames: {len(voice_frames)}")
                        audio_payload = b"".join(voice_frames)
                        
                        # 1. Reject if shorter than 400 ms (0.4 * 16000 * 2 = 12800 bytes)
                        if len(audio_payload) < 12800:
                            logger.warning(f"Rejected recording: too short ({len(audio_payload)/32000:.2f}s < 0.40s)")
                            audio_payload = b""
                        else:
                            # 2. Apply noise reduction
                            audio_payload = self.simple_noise_reduction(audio_payload)
                            
                            # 3. Apply gain normalization
                            audio_payload = self.normalize_gain(audio_payload)
                            
                            # 4. Check if final RMS is too low
                            shorts_payload = np.frombuffer(audio_payload, dtype=np.int16)
                            payload_rms = np.sqrt(np.mean(shorts_payload.astype(np.float64) ** 2)) / 32768.0 if len(shorts_payload) > 0 else 0.0
                            if payload_rms < 0.003:
                                logger.warning(f"Rejected recording: extremely low RMS ({payload_rms:.5f} < 0.003)")
                                audio_payload = b""

                        # Stop loop before callback to avoid duplicate packages/triggers
                        self.active_recording = False
                        self._running = False
                        on_speech_completed(audio_payload)
                        break

        self.close()
