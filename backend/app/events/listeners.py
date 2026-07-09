"""
Aegis AI Event Listeners.
Subscribes process event hooks to standard execution systems.
"""

from typing import Dict, Any


class EventListeners:
    """
    Observer catalog mapping background task handlers to trigger pipelines.
    """

    async def on_process_killed(self, event_data: Dict[str, Any]) -> None:
        """Executed when process termination events are captured."""
        pass

    async def on_screenshot_taken(self, event_data: Dict[str, Any]) -> None:
        """Executed on screen capture events."""
        pass
