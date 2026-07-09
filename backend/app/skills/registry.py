"""
Aegis AI Skill Registry.
Discovers and catalogues system actions and modules skills.
"""

from typing import Dict, Any, Type
from app.skills.base_skill import BaseSkill


class SkillRegistry:
    """
    Registry management storing system and module-defined skills.
    """

    def __init__(self) -> None:
        self.skills: Dict[str, Type[BaseSkill]] = {}

    def register(self, skill_id: str, skill_class: Type[BaseSkill]) -> None:
        """Indexes skill classes in the global registry."""
        self.skills[skill_id] = skill_class

    def get_skill(self, skill_id: str) -> Type[BaseSkill]:
        """Queries class type for standard skill execution."""
        if skill_id not in self.skills:
            raise KeyError(f"Skill {skill_id} is not registered.")
        return self.skills[skill_id]
