"""
Aegis AI OpenAI Service.
Concrete implementation of the AIServiceBase interface utilizing the OpenAI client.
"""

from typing import AsyncGenerator, Dict, Any, List, Optional
from app.services.ai.base import AIServiceBase
from app.core.config import settings


class OpenAIService(AIServiceBase):
    """
    OpenAI API communications service.
    Implements standard and streaming completions using OpenAI SDK.
    """

    def __init__(self, api_key: Optional[str] = None):
        """Initializes the OpenAI async client."""
        self.api_key = api_key or settings.ai.openai.api_key
        # Boilerplate: self.client = AsyncOpenAI(api_key=self.api_key)

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Queries GPT API and returns the absolute text content string.
        """
        # Stub implementation
        return "Stub response from OpenAI Service. (Key configured: " + self.api_key[:8] + "...)"

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """
        Queries GPT API and streams string chunks to client.
        """
        # Stub implementation
        yield "Stub "
        yield "streaming "
        yield "response "
        yield "from "
        yield "OpenAI."
