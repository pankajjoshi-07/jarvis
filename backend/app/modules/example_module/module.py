"""
Aegis AI Example Module Implementation.
Inherits from BaseModule to demonstrate dynamic routes, settings, and automation hooks.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter
from app.modules.base import BaseModule

# Initialize the modular endpoint router
router = APIRouter(prefix="/example", tags=["Example Module"])


@router.get("/status")
async def get_example_status():
    """Custom module endpoint example."""
    return {"module": "example_module", "status": "active", "code": 200}


class ExampleModule(BaseModule):
    """
    Demo module demonstrating BaseModule implementation guidelines.
    """

    @property
    def module_id(self) -> str:
        return "example_module"

    @property
    def name(self) -> str:
        return "System Analytics Module"

    @property
    def version(self) -> str:
        return "1.0.0"

    async def initialize(self) -> None:
        """
        Executes initialization tasks.
        """
        # Register module setup logic (e.g. database schemas setup)
        pass

    async def shutdown(self) -> None:
        """
        Runs shutdown routine tasks.
        """
        # Clean up database resources or terminate active subprocesses
        pass

    def get_router(self) -> Optional[APIRouter]:
        """Exposes router endpoints to the main FastAPI app."""
        return router

    def get_actions(self) -> Dict[str, Any]:
        """Exposes planner capabilities."""
        return {
            "example.analyze_system": self.action_analyze_system
        }

    async def action_analyze_system(self, details: Dict[str, Any]) -> Dict[str, Any]:
        """
        Modular execution step triggered by the planner service.
        """
        return {"success": True, "details": "Analyzed system parameters successfully."}
