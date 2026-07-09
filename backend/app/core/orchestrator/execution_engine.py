"""
Aegis AI Task Execution Engine.
Low-level core manager controlling thread execution, locks, and timeouts.
"""

from typing import Dict, Any, Callable, Coroutine
import asyncio


class ExecutionEngine:
    """
    Orchestrates concurrency parameters and async execution of subtasks.
    """

    async def execute_task_with_timeout(
        self,
        task_func: Callable[..., Coroutine[Any, Any, Dict[str, Any]]],
        timeout_seconds: float,
        *args,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Executes a callable async task inside a protective timeout wrapper.
        """
        try:
            return await asyncio.wait_for(task_func(*args, **kwargs), timeout=timeout_seconds)
        except asyncio.TimeoutError:
            return {"success": False, "error": "Task execution timed out."}
