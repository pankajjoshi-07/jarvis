"""
Aegis AI Plugin SDK API interface.
Exposes standard operations (e.g. log, capture, select) to external third-party plug-ins.
"""

from typing import Dict, Any


class PluginAPI:
    """
    Exposes sandboxed operating methods to third-party scripts.
    """

    def __init__(self, core_api: Any) -> None:
        self.core = core_api

    def log_message(self, plugin_id: str, message: str) -> None:
        """Appends message to application logger outputs."""
        print(f"[{plugin_id}] {message}")

    async def fetch_memory(self, query: str) -> Dict[str, Any]:
        """Queries relational context memory indexes."""
        # Stub
        return {}
