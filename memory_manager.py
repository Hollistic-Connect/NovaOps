from core.memory import _memory as _mem

# Back-compat synchronous wrapper expected by dashboard.py

def get_memory_manager():
    """Return global Memory instance (sync wrapper)."""
    return _mem

__all__ = ["get_memory_manager"] 