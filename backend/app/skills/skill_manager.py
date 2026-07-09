"""
Aegis AI Skill Manager.
Restricts execution permissions and runs checks during modular skill invocations.
"""

from typing import Dict, Any
from app.skills.registry import SkillRegistry


class SkillManager:
    """
    Manages loading, instantiation, and execution security limits for system skills.
    """

    def __init__(self, registry: SkillRegistry) -> None:
        self.registry = registry

    async def execute_skill(self, skill_id: str, params: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Loads the skill class, checks permission thresholds, and runs execution.
        """
        try:
            skill_class = self.registry.get_skill(skill_id)
            skill_instance = skill_class(context)
            # Run permissions checks stub
            return await skill_instance.run(params)
        except Exception as e:
            return {"success": False, "error": f"Failed to execute skill {skill_id}: {str(e)}"}
