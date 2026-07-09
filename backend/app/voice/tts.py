"""
Aegis AI Offline Text-to-Speech Service using Piper TTS.
Retrieves and loads local Piper voice ONNX models, and plays speech audio via PyAudio.
"""

import os
import urllib.request
import threading
import pyaudio
from typing import Optional
from app.voice.logger import get_voice_logger

logger = get_voice_logger()

# Pre-defined Hugging Face paths for lightweight high-quality voices
MODEL_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx"
CONFIG_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/amy/low/en_US-amy-low.onnx.json"

class TTSService:
    """
    Offline Text-to-Speech service using Piper TTS.
    Downloads the model files on demand on first instantiation,
    and supports synchronous/asynchronous real-time streaming audio playback.
    """

    def __init__(self, model_name: str = "en_US-amy-low"):
        self.model_name = model_name
        self._voice = None
        self._voice_lock = threading.Lock()
        self._speak_lock = threading.Lock()

        # Define local directory paths
        self._models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "models"))
        os.makedirs(self._models_dir, exist_ok=True)

        self.model_path = os.path.join(self._models_dir, f"{model_name}.onnx")
        self.config_path = os.path.join(self._models_dir, f"{model_name}.onnx.json")

    def _ensure_model_downloaded(self) -> None:
        """Verifies local model files presence, downloading if missing."""
        if not os.path.exists(self.model_path) or not os.path.exists(self.config_path):
            logger.info(f"Local Piper voice model files not found. Initiating download for '{self.model_name}'...")
            try:
                # Download config JSON first
                logger.info(f"Downloading config: {CONFIG_URL}")
                urllib.request.urlretrieve(CONFIG_URL, self.config_path)

                # Download ONNX binary file
                logger.info(f"Downloading model binary (approx. 15MB): {MODEL_URL}")
                urllib.request.urlretrieve(MODEL_URL, self.model_path)

                logger.info("Piper voice model files downloaded successfully.")
            except Exception as e:
                logger.error(f"Failed to download Piper voice model files: {e}")
                raise RuntimeError(f"Piper model missing and download failed: {e}")

    def _lazy_load_voice(self) -> None:
        """Loads the Piper voice into memory on demand."""
        with self._voice_lock:
            if self._voice is None:
                self._ensure_model_downloaded()
                logger.info(f"Loading Piper voice '{self.model_name}' in ONNX Runtime...")
                from piper import PiperVoice
                self._voice = PiperVoice.load(self.model_path, self.config_path)
                logger.info("Piper voice model initialized successfully.")

    def speak(self, text: str, block: bool = True) -> None:
        """
        Synthesizes and plays the input text.
        Synchronous by default. Runs in a daemon thread if block=False.
        """
        if not text:
            return

        self._lazy_load_voice()

        if block:
            self._synthesize_and_play(text)
        else:
            threading.Thread(
                target=self._synthesize_and_play,
                args=(text,),
                daemon=True
            ).start()

    def _synthesize_and_play(self, text: str) -> None:
        """Runs the Piper synthesizer stream and outputs audio to PyAudio."""
        with self._speak_lock:
            logger.info(f"[TTS] Synthesizing offline speech: '{text}'")
            
            p = pyaudio.PyAudio()
            stream: Optional[pyaudio.Stream] = None

            try:
                # Start streaming synthesis from Piper
                chunks = self._voice.synthesize(text)
                
                for chunk in chunks:
                    if stream is None:
                        # Open PyAudio output stream matching model configuration dynamically
                        stream = p.open(
                            format=pyaudio.paInt16,
                            channels=chunk.sample_channels,
                            rate=chunk.sample_rate,
                            output=True
                        )
                    
                    # Write raw int16 PCM bytes to speakers
                    stream.write(chunk.audio_int16_bytes)
                    
            except Exception as e:
                logger.error(f"[TTS] Failed to play synthesized speech: {e}")
            finally:
                if stream:
                    stream.stop_stream()
                    stream.close()
                p.terminate()
                logger.info("[TTS] Playback completed.")
