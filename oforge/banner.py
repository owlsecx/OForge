from __future__ import annotations

from .colour_design_system import C, SEP, clear, color
from .config import DEV, SITE, VERSION

# ═══════════════════════════════════════════════════════════════
# BANNER
# ═══════════════════════════════════════════════════════════════


BANNER_ART = r"""
  ██████╗ ███████╗ ██████╗ ██████╗  ██████╗ ███████╗
 ██╔═══██╗██╔════╝██╔═══██╗██╔══██╗██╔════╝ ██╔════╝
 ██║   ██║█████╗  ██║   ██║██████╔╝██║  ███╗█████╗
 ██║   ██║██╔══╝  ██║   ██║██╔══██╗██║   ██║██╔══╝
 ╚██████╔╝██║     ╚██████╔╝██║  ██║╚██████╔╝███████╗
  ╚═════╝ ╚═╝      ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝"""


def show_banner() -> None:
    clear()
    print(color(BANNER_ART, C.MAGENTA))
    print(
        color("  OForge", C.MAGENTA + C.BOLD)
        + color(f"  —  Mask Wordlist & Policy Checker  {VERSION}", C.WHITE)
    )
    print(color(f"  {DEV}", C.CYAN) + color(f"  ·  {SITE}", C.CYAN))
    print(SEP)
