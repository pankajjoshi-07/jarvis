"""
Aegis AI Screen Capture Service.
Handles screenshots triggers, multi-monitor coordinates layouts, and outputs captures paths.
"""

from typing import List, Optional


class ScreenCapture:
    """
    Manages capturing desktop monitor screens.
    """

    def capture_primary_monitor(self, dest_path: str) -> bool:
        """Takes screenshot of the main desktop layout and saves to dest_path."""
        # Stub
        return True

    def get_monitor_coordinates(self) -> List[dict]:
        """Queries desktop display coordinates lists."""
        return [{"monitor": 0, "x_min": 0, "y_min": 0, "x_max": 1920, "y_max": 1080}]
