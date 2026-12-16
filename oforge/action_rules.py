from __future__ import annotations

from datetime import datetime

from .banner import show_banner
from .colour_design_system import C, _hit, _info, _ok, color, pause
from .config import REPORT_DIR
from .input_helper import _ask, _ask_yn
from .rule_engine import RULE_DESCRIPTIONS, _apply_rules

# ═══════════════════════════════════════════════════════════════
# ACTION 4 — RULE BUILDER & PREVIEW
# ═══════════════════════════════════════════════════════════════


def action_rules() -> None:
    show_banner()
    print(color("  ┌─ RULE ENGINE PREVIEW", C.YELLOW + C.BOLD))
    print()
    _info("Test a word + rules and preview output.")
    print()

    word = _ask("Base word", "Password")
    print()
    print(color("  ┌─ AVAILABLE RULES", C.YELLOW + C.BOLD))
    for r, d in RULE_DESCRIPTIONS.items():
        print(f"    {color(r, C.CYAN):<26}  {color(d, C.DIM)}")
    print()

    rules_raw = _ask("Rules to apply (comma-sep)", "upper,leet,append_num")
    rules     = [r.strip() for r in rules_raw.split(",") if r.strip()]

    variants = _apply_rules(word, rules)

    print()
    print(color("  ┌─ PREVIEW", C.YELLOW + C.BOLD))
    print()
    _hit("Base word", word)
    _hit("Rules",     ", ".join(rules) or "none")
    _hit("Variants",  len(variants), C.MAGENTA)
    print()

    shown = variants[:40]
    for v in shown:
        print(f"  {color('◆', C.MAGENTA)}  {color(v, C.WHITE)}")
    if len(variants) > 40:
        print()
        _info(f"… +{len(variants) - 40} more variants not shown")

    print()
    if variants and _ask_yn("Export to file? (y/n)", "n"):
        REPORT_DIR.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out   = REPORT_DIR / f"oforge_rules_{stamp}.txt"
        out.write_text("\n".join(variants), encoding="utf-8")
        _ok(f"Saved → {out}")

    pause()
