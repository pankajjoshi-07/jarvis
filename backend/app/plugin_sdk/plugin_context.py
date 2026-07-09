"""
Aegis AI Plugin Context parameters.
Enforces process sandboxing by wrapping active paths, storage limits, and variables.
"""

from typing import Dict, Any


class PluginContext:
    """
    Houses storage variables mapping active sandbox boundaries.
    """

    def __init__(self, plugin_id: str, storage_path: str) -> None:
        self.plugin_id = plugin_id
        self.storage_path = storage_path
        self.variables: Dict[str, Any] = {}
