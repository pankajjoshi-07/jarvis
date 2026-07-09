"""
Aegis AI Dynamic Modules Loader.
Scans the modules directory, validates base extensions, imports packages, and initializes routers.
Supports dynamic scaling for more than 100 modules.
"""

import importlib
import inspect
import logging
from pathlib import Path
from typing import Dict, Any, List, Type, Optional
from app.modules.base import BaseModule

logger = logging.getLogger(__name__)


class ModuleLoader:
    """
    Dynamic imports engine.
    Scans directory folders to dynamically load subclasses of BaseModule.
    """

    def __init__(self, modules_dir: Optional[Path] = None) -> None:
        """Configures the scanner directory paths."""
        self.modules_dir = modules_dir or Path(__file__).parent
        self.loaded_modules: Dict[str, BaseModule] = {}

    def scan_and_load(self, enabled_configs: Dict[str, Dict[str, Any]]) -> Dict[str, BaseModule]:
        """
        Scans folders for valid packages, validates structures, and instantiates class configurations.
        """
        for item in self.modules_dir.iterdir():
            if item.is_dir() and not item.name.startswith("__"):
                module_name = item.name
                if module_name not in enabled_configs:
                    continue

                try:
                    # Dynamically import module package file
                    module_package = importlib.import_module(f"app.modules.{module_name}.module")
                    for name, obj in inspect.getmembers(module_package):
                        if inspect.isclass(obj) and issubclass(obj, BaseModule) and obj is not BaseModule:
                            # Instantiate with registered config values
                            instance = obj(config=enabled_configs[module_name])
                            self.loaded_modules[instance.module_id] = instance
                            logger.info("Successfully loaded module: %s [%s]", instance.name, instance.version)
                except Exception as e:
                    logger.error("Failed to load module %s: %s", module_name, str(e), exc_info=True)

        return self.loaded_modules
