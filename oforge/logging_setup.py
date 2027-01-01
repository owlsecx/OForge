from __future__ import annotations

from pathlib import Path
import logging

# ═══════════════════════════════════════════════════════════════
# LOGGING
# ═══════════════════════════════════════════════════════════════


LOG_FILE = Path("oforge_output") / "oforge.log"
_handlers: list[logging.Handler] = []
try:
    LOG_FILE.parent.mkdir(exist_ok=True, parents=True)
    _handlers.append(logging.FileHandler(LOG_FILE, encoding="utf-8"))
except OSError:
    _handlers.append(logging.NullHandler())

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=_handlers,
)
log = logging.getLogger("oforge")
