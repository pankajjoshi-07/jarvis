"""
Aegis AI Core Event Bus.
Decouples backend service models utilizing pub/sub architectures.
"""

from typing import Dict, Any, List, Callable, Coroutine

# Subscriber callback type
Subscriber = Callable[[Dict[str, Any]], Coroutine[Any, Any, None]]


class EventBus:
    """
    Manages in-process publishing of events to registered observers.
    """

    def __init__(self) -> None:
        self.subscribers: Dict[str, List[Subscriber]] = {}

    def subscribe(self, event_type: str, callback: Subscriber) -> None:
        """Subscribes a listener callback to an event channel."""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)

    async def publish(self, event_type: str, data: Dict[str, Any]) -> None:
        """Broadcasts event payload data to all channel subscribers."""
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                try:
                    await callback(data)
                except Exception:
                    # Capture exceptions without disrupting remaining subscribers loop
                    pass
