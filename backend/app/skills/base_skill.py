"""
Aegis AI Base Skill Interface.
Defines abstract parameters that any dynamic operating skill must inherit.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseSkill(ABC):
    """
    Abstract blueprint defining execution schemas for modular system skills.
    """

    def __init__(self, context: Dict[str, Any]) -> None:
        self.context = context

    @property
    @abstractmethod
    def skill_id(self) -> str:
        """Returns unique skill identifier."""
        pass

    @abstractmethod
    async def run(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes action logic and returns result coordinates or messages.
        """
        pass
