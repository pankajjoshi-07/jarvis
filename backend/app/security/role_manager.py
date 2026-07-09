"""
Aegis AI User Roles Configurer.
Maps user identification IDs to access tiers (Admin, Developer, Guest).
"""

from typing import Dict, List


class RoleManager:
    """
    Registers and caches user access configurations.
    """

    def __init__(self) -> None:
        self.roles: Dict[str, str] = {"root_user": "admin"}

    def get_user_role(self, user_id: str) -> str:
        """Queries database mappings to return authorization rank."""
        return self.roles.get(user_id, "guest")
