from __future__ import annotations

import math

from .banner import show_banner
from .colour_design_system import C, _err, _hit, color, pause
from .input_helper import _ask
from .mask_parser import _all_charsets, _mask_valid, parse_mask
from .stats_helpers import _estimate, _fmt_time, _human_count, _human_size

# ═══════════════════════════════════════════════════════════════
# ACTION 5 — ANALYSE MASK
# ═══════════════════════════════════════════════════════════════


def action_analyse() -> None:
    """Deep analysis of a mask — complexity, entropy, charset breakdown."""
    show_banner()
    print(color("  ┌─ MASK ANALYSER", C.YELLOW + C.BOLD))
    print()

    mask = _ask("Mask to analyse", "?u?l?l?l?d?d?s")
    ok, reason = _mask_valid(mask)
    if not ok:
        _err(f"Invalid mask — {reason}")
        pause()
        return

    segments, combos, word_len = parse_mask(mask)
    est = _estimate(mask)
    entropy_bits = math.log2(combos) if combos > 1 else 0.0

    # Per-position breakdown
    cs = _all_charsets()
    print()
    print(color("  ┌─ POSITION BREAKDOWN", C.YELLOW + C.BOLD))
    print(
        f"  {color('Pos', C.DIM):<6}"
        f"  {color('Charset size', C.DIM):<16}"
        f"  {color('Preview', C.DIM)}"
    )
    for idx, seg in enumerate(segments):
        preview = seg[:12] + ("…" if len(seg) > 12 else "")
        print(
            f"  {color(str(idx + 1), C.MAGENTA):<6}"
            f"  {color(str(len(seg)), C.WHITE):<16}"
            f"  {color(preview, C.DIM)}"
        )

    print()
    print(color("  ┌─ STATISTICS", C.YELLOW + C.BOLD))
    _hit("Total combinations",  _human_count(combos),         C.YELLOW)
    _hit("Entropy",             f"{entropy_bits:.1f} bits",   C.GREEN)
    _hit("Word length",         word_len)
    _hit("Estimated file size", _human_size(est["file_size"]))
    _hit("Est. generation time",_fmt_time(est["est_secs"]))

    # Complexity label
    if entropy_bits < 30:
        strength, col = "WEAK",   C.RED
    elif entropy_bits < 50:
        strength, col = "MEDIUM", C.ORANGE
    elif entropy_bits < 70:
        strength, col = "STRONG", C.YELLOW
    else:
        strength, col = "VERY STRONG", C.GREEN

    print()
    _hit("Complexity", color(strength, col + C.BOLD), col)
    print()
    pause()
