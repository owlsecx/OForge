from __future__ import annotations

import sys
import time

from .action_analyse import action_analyse
from .action_batch import action_batch
from .action_charsets import action_charsets
from .action_generate import action_generate
from .action_rules import action_rules
from .banner import show_banner
from .charsets import CUSTOM
from .colour_design_system import C, SEP, _warn, clear, color
from .config import DEV, SITE
from .help_policy import action_policy_check, show_help
from .policygen import action_policygen

# ═══════════════════════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════════════════════


def main_menu() -> None:
    while True:
        show_banner()

        cs_active = sum(1 for v in CUSTOM.values() if v)
        cs_label = (
            color(f"✔ {cs_active} custom slot(s) active", C.MAGENTA)
            if cs_active
            else color("○ no custom slots set", C.DIM)
        )
        print(f"  {cs_label}")
        print()

        items = [
            ("1", "Generate",      "single mask → wordlist"),
            ("2", "Batch",         "multiple masks from a file"),
            ("3", "Custom Chars",  "define ?1 ?2 ?3 ?4 slots"),
            ("4", "Rule Preview",  "test rules on a base word"),
            ("5", "Analyse Mask",  "entropy & complexity breakdown"),
            ("6", "Policy Check",  "defensive password-policy coverage report"),
            ("7", "Policygen",     "masks that satisfy a complexity policy"),
        ]
        for key, name, desc in items:
            print(
                f"  {color(f'[{key}]', C.MAGENTA)}"
                f"  {color(name, C.WHITE):<24}"
                f"  {color(f'─ {desc}', C.DIM)}"
            )

        print()
        print(
            f"  {color('[H]', C.YELLOW)}  {color('Help', C.YELLOW)}"
            f"                        "
            f"{color('[X]', C.RED)}  {color('Exit', C.RED)}"
        )
        print()
        print(SEP)

        try:
            choice = input(color("[»] Select: ", C.CYAN)).strip().upper()
        except (EOFError, KeyboardInterrupt):
            choice = "X"

        if   choice == "1": action_generate()
        elif choice == "2": action_batch()
        elif choice == "3": action_charsets()
        elif choice == "4": action_rules()
        elif choice == "5": action_analyse()
        elif choice == "6": action_policy_check()
        elif choice == "7": action_policygen()
        elif choice == "H": show_help()
        elif choice in ("X", "Q", "0"):
            clear()
            print(color(f"\n  [✔] OForge closed.  {DEV}  ·  {SITE}\n", C.CYAN))
            sys.exit(0)
        else:
            _warn("Invalid choice.")
            time.sleep(0.5)
