"""
Aegis AI Ollama Service.
Concrete implementation of the AIServiceBase interface utilizing the local Ollama instance.
"""

from typing import AsyncGenerator, Dict, Any, List, Optional
from app.services.ai.base import AIServiceBase
from app.core.config import settings


class OllamaService(AIServiceBase):
    """
    Ollama API communications service.
    Implements standard and streaming completions using a local network client.
    """

    def __init__(self, base_url: Optional[str] = None):
        """Initializes client endpoints for local Ollama containers."""
        self.base_url = base_url or settings.ai.ollama.base_url
        self.model = settings.ai.ollama.model

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Queries Ollama local model and returns the absolute text content string.
        """
        # Stub implementation
        return f"Stub response from local Ollama ({self.model}) at {self.base_url}."

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """
        Queries Ollama local model and streams string chunks.
        """
        # Stub implementation
        yield "Stub "
        yield "local "
        yield "Ollama "
        yield "stream."
