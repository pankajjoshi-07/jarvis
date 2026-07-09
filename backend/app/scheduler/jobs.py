"""
Aegis AI Scheduled Jobs Definitions.
Defines maintenance, caching cleaning, and metrics aggregation jobs parameters.
"""

from typing import Dict, Any


class ScheduledJobs:
    """
    Houses definitions for standard scheduler background routines.
    """

    def get_maintenance_job(self) -> Dict[str, Any]:
        """Returns standard SQLite/FAISS file alignment details."""
        return {"name": "db_maintenance", "cron": "0 0 * * *"}
