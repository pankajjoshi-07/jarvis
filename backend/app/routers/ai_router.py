"""
Aegis AI Chat Intent Router.
Routes chat inquiries to AI conversational language models via Ollama.
"""

import os
import time
import re
import httpx
from app.voice.logger import get_voice_logger
from app.memory.memory_manager import get_recent_history

logger = get_voice_logger()

# 1. Env-based Configuration & sensible fallbacks
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_DEFAULT_MODEL", "gemma3:4b")
BACKUP_MODEL = os.getenv("OLLAMA_BACKUP_MODEL", "qwen2.5:3b")

SYSTEM_PROMPT = (
    "You are Jarvis, a helpful offline AI desktop assistant. "
    "Provide very concise, brief, and voice-friendly answers. "
    "Do not use markdown formatting (like asterisks or bullet points) in your speech responses."
)

# 2. Client Reuse (initialize global HTTP client)
http_client = httpx.Client(timeout=15.0)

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

def _send_request_with_retry(payload: dict) -> httpx.Response:
    """Sends post request to Ollama with a single retry on network/timeout errors."""
    url = f"{OLLAMA_HOST}/api/chat"
    try:
        return http_client.post(url, json=payload)
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        logger.warning(f"Ollama transient request failure: {e}. Retrying once...")
        return http_client.post(url, json=payload)

def chat(text: str, history: list = None) -> str:
    """
    Sends the user transcription and conversational history to local Ollama API.
    Returns clean spoken response text. Handles model fallbacks, retries, and errors.
    """
    logger.info(f"AI Router: processing query '{text}'")

    # 3. Build messages structure for /api/chat support
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    resolved_history = history if history is not None else get_recent_history(limit=10)
    if resolved_history:
        messages.extend(resolved_history)
    messages.append({"role": "user", "content": text})

    payload = {
        "model": DEFAULT_MODEL,
        "messages": messages,
        "stream": False
    }

    start_time = time.time()
    try:
        logger.info(f"Querying default model '{DEFAULT_MODEL}'...")
        response = _send_request_with_retry(payload)
        
        # 4. Fallback to BACKUP_MODEL on 404
        if response.status_code == 404:
            logger.warning(f"Default model '{DEFAULT_MODEL}' not found. Trying backup model '{BACKUP_MODEL}'...")
            payload["model"] = BACKUP_MODEL
            response = _send_request_with_retry(payload)

        # 5. Handle HTTP status code overrides
        if response.status_code == 500:
            return "Local AI model failed to generate a response."

        response.raise_for_status()
        data = response.json()
        
        # Support extracting reply from both /api/chat and /api/generate formats
        reply = ""
        if "message" in data:
            reply = data["message"].get("content", "").strip()
        elif "response" in data:
            reply = data.get("response", "").strip()

        if not reply:
            return "I received an empty response from my local brain."

        # 6. Log metrics and clean response
        duration = time.time() - start_time
        logger.info(f"Ollama response received in {duration:.2f}s using model '{payload['model']}'")
        
        return clean_response(reply)

    except httpx.ConnectError:
        logger.error("Could not connect to local Ollama runtime.")
        return "Ollama is not running."
    except httpx.TimeoutException:
        logger.error("Ollama query timed out.")
        return "The AI model took too long to respond."
    except Exception as e:
        logger.error(f"Error querying Ollama: {e}")
        return "I encountered an issue communicating with my local brain."
