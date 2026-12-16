from __future__ import annotations

import os
import sys

from .logging_setup import log

# ═══════════════════════════════════════════════════════════════
# OLog DESIGN SYSTEM
# ═══════════════════════════════════════════════════════════════


class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"


def _supports_color() -> bool:
    """Return True when the terminal supports ANSI colour codes."""
    if os.environ.get("NO_COLOR"):
        return False
    if not hasattr(sys.stdout, "isatty"):
        return False
    return sys.stdout.isatty()


_USE_COLOR = _supports_color()


def color(text: str, clr: str) -> str:
    if _USE_COLOR:
        return clr + str(text) + C.RESET
    return str(text)


def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause() -> None:
    try:
        input(color("\n[↩] Press Enter to return to main menu…", C.YELLOW))
    except EOFError:
        pass


SEP  = color("─" * 64, C.CYAN)
SEP2 = color("═" * 64, C.MAGENTA)


def _ok(msg: str)   -> None: print(f"  {color('[✔]', C.GREEN)}   {msg}")
def _warn(msg: str) -> None: print(f"  {color('[!]', C.ORANGE)}   {msg}")
def _err(msg: str)  -> None: print(f"  {color('[✘]', C.RED)}   {msg}"); log.error(msg)
def _info(msg: str) -> None: print(f"  {color('[*]', C.CYAN)}   {msg}")


def _hit(label: str, value, col: str = C.WHITE) -> None:
    print(color(f"  {label:<26}", C.DIM) + color(str(value), col))
