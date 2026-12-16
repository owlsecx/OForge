from __future__ import annotations

from .colour_design_system import C, color

# ═══════════════════════════════════════════════════════════════
# INPUT HELPER
# ═══════════════════════════════════════════════════════════════


def _ask(prompt: str, default: str = "") -> str:
    suffix = color(f" [{default}]", C.DIM) if default else ""
    try:
        raw = input(
            color(f"[»] {prompt}", C.CYAN) + suffix + color(": ", C.CYAN)
        ).strip()
    except (EOFError, KeyboardInterrupt):
        raise KeyboardInterrupt
    return raw if raw else default


def _ask_yn(prompt: str, default: str = "n") -> bool:
    return _ask(prompt, default).lower() == "y"
