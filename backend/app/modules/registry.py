"""
Aegis AI Extensions Registry Database Manager.
Caches and updates activation states for modules.
"""

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.module import ModuleModel


class ModuleRegistry:
    """
    Registry management service.
    Exposes APIs to list available modules, toggle activation states, and query parameters.
    """

    def __init__(self, db: Session) -> None:
        """Initializes database session."""
        self.db = db

    def register_new_module(
        self,
        module_id: str,
        name: str,
        version: str,
        entry_point: str,
        description: Optional[str] = None
    ) -> ModuleModel:
        """
        Creates or updates a module registration record in the SQLite database.
        """
        module = self.db.query(ModuleModel).filter(ModuleModel.id == module_id).first()
        if not module:
            module = ModuleModel(
                id=module_id,
                name=name,
                version=version,
                description=description,
                entry_point=entry_point,
                enabled=True,
                config={}
            )
            self.db.add(module)
            self.db.commit()
            self.db.refresh(module)
        return module

    def toggle_module_state(self, module_id: str, enabled: bool) -> bool:
        """
        Toggles active flag of a registered module.
        """
        module = self.db.query(ModuleModel).filter(ModuleModel.id == module_id).first()
        if module:
            module.enabled = enabled
            self.db.commit()
            return True
        return False

    def get_active_configs(self) -> Dict[str, Dict[str, Any]]:
        """
        Fetches configurations dict of all enabled modules.
        Used by ModuleLoader during startup.
        """
        active_modules = self.db.query(ModuleModel).filter(ModuleModel.enabled == True).all()
        return {m.id: m.config for m in active_modules}
