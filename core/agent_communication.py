"""NovaOps Compatibility Wrapper

This module exists to preserve the original import path ``core.agent_communication``
while the fully-featured implementation lives in ``core.agent_communication_fixed``.
All public symbols are re-exported so that existing code continues to work.
Once the migration is complete, the fixed file can be renamed and this shim removed.
"""

from importlib import import_module

# Import the real implementation
_fixed = import_module('.agent_communication_fixed', __package__)

# Re-export everything from the fixed module
globals().update({k: v for k, v in _fixed.__dict__.items() if not k.startswith('_')})

# Maintain a clean __all__
__all__ = [k for k in globals().keys() if not k.startswith('_')]
