"""
Aegis AI System Tasks and Telemetry Service.
Leverages psutil to trace process memory, CPU utilization, program starts, and terminations.
"""

from typing import List, Dict, Any, Optional
import psutil


class ProcessService:
    """
    OS System process management service.
    Queries process arrays, stats, and manages starting new windows applications.
    """

    def get_running_processes(self) -> List[Dict[str, Any]]:
        """
        Lists active system tasks displaying PID, title, memory, and CPU percentages.
        """
        # Stub implementation
        processes = []
        for proc in list(psutil.process_iter(['pid', 'name', 'username']))[:5]:
            processes.append(proc.info)
        return processes

    def terminate_process_by_pid(self, pid: int, force: bool = False) -> bool:
        """
        Signals process termination for the requested process ID.
        """
        # Stub implementation
        try:
            process = psutil.Process(pid)
            if force:
                process.kill()
            else:
                process.terminate()
            return True
        except Exception:
            return False

    def start_application(self, filepath: str, arguments: Optional[str] = None) -> int:
        """
        Launches an application target path returning process ID.
        """
        # Stub implementation
        return 10101

    def get_system_telemetry(self) -> Dict[str, Any]:
        """
        Returns general metrics concerning system CPU and virtual memory usage.
        """
        # Stub implementation
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent
        }
