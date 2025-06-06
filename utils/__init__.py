from importlib import import_module, reload as _reload
import sys as _sys

# Re-export logger module from discord_bot.utils
_logger_mod = import_module('discord_bot.utils.logger')

# Expose names at package level for `from utils.logger import x`
_sys.modules['utils.logger'] = _logger_mod

# Wildcard export of logger's public symbols
__all__ = [name for name in dir(_logger_mod) if not name.startswith('_')]
for _name in __all__:
    globals()[_name] = getattr(_logger_mod, _name)

from . import auth
from . import logger
from . import audio_utils
from . import ai_connector
from . import transcriber

__all__ = ['auth', 'logger', 'audio_utils', 'ai_connector', 'transcriber'] 