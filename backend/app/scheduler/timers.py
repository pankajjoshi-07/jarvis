"""
Aegis AI Timer Services.
Orchestrates single-shot notifications and alarms triggers.
"""

from typing import Callable
import asyncio


class TimerService:
    """
    Sets alarms that execute target callbacks after specified delay.
    """

    def set_one_shot_timer(self, delay_seconds: float, callback: Callable[[], None]) -> None:
        """Spawns an async sleep sequence calling target callback on completion."""
        async def _timer():
            await asyncio.sleep(delay_seconds)
            callback()
        asyncio.create_task(_timer())
