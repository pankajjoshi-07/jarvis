"""
Aegis AI Vision Router.
Captures the desktop screen, queries local Ollama Vision models, and returns a natural language description.
"""

import os
import time
import re
import io
import base64
import httpx
import mss
import mss.tools
from PIL import Image
from app.voice.logger import get_voice_logger
from app.core.config import settings

logger = get_voice_logger()

# Resolve Ollama configuration
OLLAMA_HOST = settings.ai.ollama.base_url

SYSTEM_PROMPT = (
    "You are Jarvis, a helpful offline AI desktop assistant. "
    "Analyze the provided screenshot of the user's screen and answer their question. "
    "Provide very concise, brief, and voice-friendly answers. "
    "Do not use markdown formatting (like asterisks or bullet points) in your speech responses."
)

# Global HTTP client with 120s timeout
http_client = httpx.Client(timeout=120.0)

def clean_response(text: str) -> str:
    """Removes markdown formatting characters to prepare clean spoken text."""
    # Remove asterisks
    text = text.replace("*", "")
    # Remove hashes (headers)
    text = re.sub(r'#+\s*', '', text)
    # Remove inline code backticks
    text = text.replace("`", "")
    # Remove underscores
    text = text.replace("_", "")
    # Normalize spaces and newlines
    text = re.sub(r'\n+', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

def capture_screen_base64() -> str:
    """
    Captures primary desktop screen using mss, converts to PIL Image,
    resizes preserving aspect ratio to a max width of 1024px,
    saves as JPEG with quality=85, and returns the base64 encoded string.
    """
    start_capture = time.time()
    with mss.mss() as sct:
        # Use primary monitor (monitor index 1 is typical, fallback to monitor 0 if not available)
        monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
        sct_img = sct.grab(monitor)
    capture_time = time.time() - start_capture
    logger.info(f"Screenshot capture time: {capture_time:.4f}s")

    start_resize = time.time()
    img = Image.frombytes("RGB", sct_img.size, sct_img.rgb)
    width, height = img.size
    if width > 1024:
        ratio = 1024 / width
        new_width = 1024
        new_height = int(height * ratio)
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    resize_time = time.time() - start_resize
    logger.info(f"Resize time: {resize_time:.4f}s")

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    jpeg_bytes = buffer.getvalue()
    final_size_kb = len(jpeg_bytes) / 1024.0
    logger.info(f"Final image size: {final_size_kb:.2f} KB")

    return base64.b64encode(jpeg_bytes).decode("utf-8")

def resolve_vision_model() -> str:
    """
    Queries Ollama's available models and returns the first matching supported vision model ('qwen2.5-vl', 'qwen2.5vl', or 'llava').
    Defaults to 'qwen2.5vl'.
    """
    url = f"{OLLAMA_HOST}/api/tags"
    supported_prefixes = ["qwen2.5-vl", "qwen2.5vl", "llava"]
    try:
        response = http_client.get(url, timeout=5.0)
        if response.status_code == 200:
            data = response.json()
            models = data.get("models", [])
            for m in models:
                name = m.get("name", "").lower()
                for prefix in supported_prefixes:
                    if name.startswith(prefix):
                        return m.get("name", name)  # Return full name with tag
    except Exception as e:
        logger.warning(f"Failed to fetch models from Ollama API: {e}")
    
    # Fallback default
    return "qwen2.5vl"

def describe_screen(text: str) -> str:
    """
    Captures screen and sends query to local Ollama Vision model.
    Returns clean natural language description.
    """
    logger.info(f"Vision Router: starting screen analysis for query: '{text}'")
    try:
        base64_image = capture_screen_base64()
    except Exception as e:
        logger.error(f"Failed to capture screen: {e}")
        return "I was unable to capture a screenshot of your screen."

    model = resolve_vision_model()
    logger.info(f"Vision Router: resolved model: {model}")

    # Build prompt/messages structure
    user_prompt = text if text else "What is on my screen?"
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt, "images": [base64_image]}
    ]

    payload = {
        "model": model,
        "messages": messages,
        "stream": False
    }

    logger.info("Ollama request start")
    start_ollama = time.time()
    try:
        url = f"{OLLAMA_HOST}/api/chat"
        response = http_client.post(url, json=payload)
        
        # Fallback to secondary model if first returns 404
        if response.status_code == 404:
            alt_model = "llava" if "qwen" in model else "qwen2.5vl"
            logger.warning(f"Model '{model}' not found. Trying fallback model '{alt_model}'...")
            payload["model"] = alt_model
            response = http_client.post(url, json=payload)

        if response.status_code == 500:
            return "Local AI model failed to analyze the screen."

        response.raise_for_status()
        data = response.json()

        response_time = time.time() - start_ollama
        logger.info(f"Ollama response time: {response_time:.4f}s")

        reply = ""
        if "message" in data:
            reply = data["message"].get("content", "").strip()
        elif "response" in data:
            reply = data.get("response", "").strip()

        if not reply:
            return "I received an empty description of your screen."

        return clean_response(reply)

    except httpx.ConnectError:
        logger.error("Could not connect to local Ollama runtime.")
        return "Ollama is not running."
    except httpx.TimeoutException:
        logger.error("Ollama query timed out.")
        return "The vision model took too long to analyze the screen."
    except Exception as e:
        logger.error(f"Error querying Ollama Vision: {e}")
        return "I encountered an issue communicating with my local vision brain."
