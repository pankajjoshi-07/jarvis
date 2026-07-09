"""
Aegis AI Extension Module Base Interface.
All future plugins (supporting 100+) must extend this class to ensure API standardizations.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from fastapi import APIRouter


class BaseModule(ABC):
    """
    Abstract module baseline.
    Specifies methods to handle module setup, custom routers registration, settings, and teardowns.
    """

    def __init__(self, config: Dict[str, Any]) -> None:
        """Initializes configuration settings."""
        self.config = config

    @property
    @abstractmethod
    def module_id(self) -> str:
        """Returns unique registration module identifier."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Returns clear human-readable module title."""
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        """Returns semver version tag."""
        pass

    @abstractmethod
    async def initialize(self) -> None:
        """
        Executes startup registration, dependency loads, or database setup hooks.
        """
        pass

    @abstractmethod
    async def shutdown(self) -> None:
        """
        Aborts active threads, saves files, or closes local connections.
        """
        pass

    def get_router(self) -> Optional[APIRouter]:
        """
        Provides custom APIRouter paths to register with the main FastAPI application.
        Defaults to returning None if no API routes are required.
        """
        return None

    def get_actions(self) -> Dict[str, Any]:
        """
        Exposes execution methods to the PlannerService command engine.
        Example mapping: {"action_key": self.execute_action_method}
        """
        return {}
