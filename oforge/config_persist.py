from __future__ import annotations

import json

from .charsets import CUSTOM
from .config import CONFIG_FILE, REPORT_DIR
from .logging_setup import log

# ═══════════════════════════════════════════════════════════════
# CONFIG PERSISTENCE
# ═══════════════════════════════════════════════════════════════


def load_config() -> None:
    """Load saved custom charsets from JSON config."""
    if not CONFIG_FILE.exists():
        return
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        for k in ("?1", "?2", "?3", "?4"):
            if k in data.get("custom", {}):
                CUSTOM[k] = data["custom"][k]
        log.debug("Config loaded from %s", CONFIG_FILE)
    except Exception as exc:
        log.warning("Config load failed: %s", exc)


def save_config() -> None:
    """Persist custom charsets to JSON config."""
    try:
        REPORT_DIR.mkdir(exist_ok=True, parents=True)
        CONFIG_FILE.write_text(
            json.dumps({"custom": CUSTOM}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        log.debug("Config saved to %s", CONFIG_FILE)
    except Exception as exc:
        log.warning("Config save failed: %s", exc)
