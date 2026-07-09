"""
Aegis AI Intent Router.
Determines if an incoming command should be directed to conversational chat, planning queue, or a specific automation skill.
"""

from typing import Dict, Any, Tuple


class IntentRouter:
    """
    Parses prompts using classification rules to route queries to appropriate endpoints.
    """

    async def route_intent(self, prompt: str) -> Tuple[str, Dict[str, Any]]:
        """
        Analyzes the user instruction string and returns the target module key and payload parameters.
        Returns:
            Tuple[str, Dict[str, Any]]: (target_route, extracted_params)
        """
        # Stub router routing: default to conversation
        return "chat", {"original_prompt": prompt}
