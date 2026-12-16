from __future__ import annotations

import sys

from .cli_mode import _build_argparser, _cli_main
from .colour_design_system import C, clear, color
from .config import DEV, SITE
from .config_persist import load_config
from .help_policy import action_policy_check
from .main_menu import main_menu

# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════


def main() -> None:
    # Load persisted custom charsets
    load_config()

    # If arguments were passed → CLI mode
    if len(sys.argv) > 1:
        parser = _build_argparser()
        args = parser.parse_args()
        if getattr(args, "policy", False):
            action_policy_check()
            return
        sys.exit(_cli_main(args))

    # Interactive TUI
    try:
        main_menu()
    except KeyboardInterrupt:
        clear()
        print(color(f"\n  [!] OForge interrupted.  {DEV}  ·  {SITE}\n", C.YELLOW))
        sys.exit(0)
