"""
Aegis AI Plugin Events Interfaces.
Declares event classes that third-party integrations can publish or subscribe to.
"""

from typing import Dict, Any


class PluginEvent:
    """
    Standard event schema representing third-party hooks.
    """

    def __init__(self, name: str, source: str, payload: Dict[str, Any]) -> None:
        self.name = name
        self.source = source
        self.payload = payload
