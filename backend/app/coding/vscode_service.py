"""
Aegis AI Visual Studio Code Service.
Queries editor layouts, open projects paths, and active files metadata.
"""

from typing import List, Dict, Any


class VSCodeService:
    """
    Checks workspace setups, edits configurations, and lists editor components.
    """

    def get_open_workspace_folders(self) -> List[str]:
        """
        Parses VS Code storage database keys to retrieve folder locations.
        """
        # Stub
        return ["c:/Users/Joshi/OneDrive/Desktop/agent"]
