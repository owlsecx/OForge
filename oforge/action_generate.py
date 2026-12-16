from __future__ import annotations

from datetime import datetime
from pathlib import Path
import threading

from .banner import show_banner
from .charsets import CHARSET_NAMES
from .colour_design_system import C, SEP, SEP2, _err, _hit, _info, _warn, color, pause
from .config import REPORT_DIR, SAFE_COMBO_HARD, SAFE_COMBO_WARN, SAFE_DEFAULT_LIMIT
from .generator_core import generate
from .input_helper import _ask, _ask_yn
from .mask_parser import _all_charsets, _mask_valid
from .rule_engine import RULE_DESCRIPTIONS
from .stats_helpers import _estimate, _fmt_time, _human_count, _human_size

# ═══════════════════════════════════════════════════════════════
# ACTION 1 — GENERATE (single mask)
# ═══════════════════════════════════════════════════════════════


def action_generate() -> None:
    show_banner()
    print(color("  ┌─ GENERATE WORDLIST", C.YELLOW + C.BOLD))
    print()

    # Charset reference
    cs = _all_charsets()
    print(color("  ┌─ CHARSET TOKENS", C.YELLOW + C.BOLD))
    for token, name in CHARSET_NAMES.items():
        avail = len(cs.get(token, ""))
        if token.startswith("?") and token[1].isdigit() and not cs.get(token, ""):
            print(
                f"    {color(token, C.DIM):<10}"
                f"  {color(name, C.DIM)}"
                f"  {color('(not set)', C.DIM)}"
            )
        else:
            print(
                f"    {color(token, C.MAGENTA):<10}"
                f"  {color(name, C.DIM)}"
                f"  {color(f'({avail} chars)', C.DIM)}"
            )
    print()
    _info("Literal chars can be used directly in mask.")
    _info("Example: ?u?l?l?l19?d?d   →   'Bob19' … 'Zzz99'")
    print()

    # ── Mask input ──────────────────────────────────────────────
    mask = _ask("Mask pattern", "?u?l?l?l?d?d")
    valid, reason = _mask_valid(mask)
    if not valid:
        _err(f"Invalid mask — {reason}")
        pause()
        return

    # ── Estimate ────────────────────────────────────────────────
    est = _estimate(mask)
    print()
    print(color("  ┌─ ESTIMATE", C.YELLOW + C.BOLD))
    _hit("Combinations",
         _human_count(est["combos"]),
         C.YELLOW if est["combos"] > 1_000_000 else C.GREEN)
    _hit("Word length",  est["word_len"])
    _hit("File size",
         _human_size(est["file_size"]),
         C.RED if est["file_size"] > 1_000_000_000 else C.WHITE)
    _hit("Est. time",
         _fmt_time(est["est_secs"]),
         C.ORANGE if est["est_secs"] > 60 else C.DIM)
    print()

    if est["combos"] > 1_000_000_000:
        _warn("Over 1 billion combinations — consider a shorter mask or limit.")
        if not _ask_yn("Continue anyway? (y/n)", "n"):
            pause()
            return

    # ── Rule engine ─────────────────────────────────────────────
    print(color("  ┌─ RULE ENGINE  (optional)", C.YELLOW + C.BOLD))
    for r, d in RULE_DESCRIPTIONS.items():
        print(f"    {color(r, C.CYAN):<26}  {color(d, C.DIM)}")
    print()
    rules_raw = _ask("Rules (comma-sep, Enter=none)", "")
    rules = [r.strip() for r in rules_raw.split(",") if r.strip()] if rules_raw else []

    if rules:
        _info(f"Rules active: {color(', '.join(rules), C.CYAN)}")
    print()

    # ── Limit (safe default) ────────────────────────────────────
    try:
        limit = int(_ask("Max words to write (0 = unlimited)",
                         str(SAFE_DEFAULT_LIMIT)))
    except ValueError:
        limit = SAFE_DEFAULT_LIMIT
    if limit < 0:
        limit = SAFE_DEFAULT_LIMIT

    # ── Output path ─────────────────────────────────────────────
    REPORT_DIR.mkdir(exist_ok=True)
    stamp       = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_out = str(REPORT_DIR / f"oforge_{stamp}.txt")
    out_path    = Path(_ask("Output file", default_out))

    # ── Confirm ─────────────────────────────────────────────────
    print()
    print(SEP)
    _hit("Mask",    mask,  C.MAGENTA)
    _hit("Combos",  _human_count(est["combos"]), C.YELLOW)
    _hit("Rules",   ", ".join(rules) or "none",  C.CYAN)
    _hit("Limit",   f"{limit:,}" if limit else "unlimited")
    _hit("Output",  str(out_path)[:60])
    print(SEP)
    print()

    combos = est.get("combos", 0)
    effective = limit if limit else combos
    if combos >= SAFE_COMBO_HARD and (not limit or limit > SAFE_COMBO_HARD):
        _err(f"Estimated {combos:,} combos exceeds hard safety cap "
             f"({SAFE_COMBO_HARD:,}). Set a lower Max words / --limit.")
        pause()
        return
    if effective >= SAFE_COMBO_WARN:
        _warn(f"Large expansion (~{effective:,} words). Confirm carefully.")
        if not _ask_yn("Proceed with large generation? (y/n)", "n"):
            pause()
            return

    if not _ask_yn("Start generation? (y/n)", "y"):
        pause()
        return

    # ── Run ─────────────────────────────────────────────────────
    print()
    print(color("  ┌─ GENERATING …", C.YELLOW + C.BOLD))
    print()
    stop_evt = threading.Event()

    try:
        stats = generate(mask, out_path, rules, limit, stop_evt)
    except KeyboardInterrupt:
        stop_evt.set()
        print()
        _warn("Interrupted by user.")
        pause()
        return

    # ── Summary ─────────────────────────────────────────────────
    print()
    print(SEP2)
    print(color("  ┌─ COMPLETE", C.YELLOW + C.BOLD))
    print()
    _hit("Mask",          stats["mask"],                    C.MAGENTA)
    _hit("Words written", f"{stats['written']:,}",          C.GREEN)
    _hit("File size",     _human_size(stats["size"]),       C.WHITE)
    _hit("Elapsed",       _fmt_time(stats["elapsed"]))
    _hit("Speed",
         f"{stats['generated'] / stats['elapsed'] / 1000:.0f}K words/s"
         if stats["elapsed"] > 0 else "—",
         C.DIM)
    _hit("Output",        stats["out"][:60],                C.CYAN)
    print(SEP2)
    pause()
