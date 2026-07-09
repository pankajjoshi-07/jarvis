"""
Aegis AI Dependency Injection (DI) Container.
Exposes FastAPI dependencies to inject mockable service implementations.
"""

from typing import Dict, Type, Any
from app.core.config import settings

# In-memory dependency registry
_registry: Dict[Type, Any] = {}


def register_dependency(interface: Type, implementation_instance: Any) -> None:
    """Registers a singleton instance of an interface/service."""
    _registry[interface] = implementation_instance


def get_service(interface: Type) -> Any:
    """
    Returns the registered singleton instance for the requested interface.
    Raises ValueError if no implementation has been registered.
    """
    instance = _registry.get(interface)
    if not instance:
        raise ValueError(f"No dependency registered for interface: {interface.__name__}")
    return instance


def inject(interface: Type) -> Any:
    """
    FastAPI dependency injection wrapper to supply service implementations.
    Usage: service = Depends(inject(AIServiceBase))
    """
    def _dependency() -> Any:
        return get_service(interface)
    return _dependency
