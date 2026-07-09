"""
Abstract base class interface defining LLM service capability.
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator, Dict, Any, List, Optional


class AIServiceBase(ABC):
    """
    Abstract Interface for AI Service.
    Guarantees standard interfaces for both OpenAI (online) and Ollama (offline) models.
    """

    @abstractmethod
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Sends dialogue history to the LLM and returns the complete text response.
        """
        pass

    @abstractmethod
    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """
        Sends dialogue history to the LLM and yields chunks of the response text as they arrive.
        """
        yield ""
