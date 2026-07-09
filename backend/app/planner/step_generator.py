"""
Aegis AI Step Generator.
Compiles variable options parameters and contexts for discrete task execution steps.
"""

from typing import Dict, Any


class StepGenerator:
    """
    Translates task lists into structural JSON commands ready to be loaded by execution services.
    """

    def generate_step_payload(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Builds variable payload parameters incorporating runtime contexts.
        """
        # Stub generator
        return {
            "action": task.get("action"),
            "params": {"coordinate_override": [100, 200], "context_id": context.get("session_id")}
        }
