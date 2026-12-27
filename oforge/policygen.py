from __future__ import annotations

import itertools
from datetime import datetime
from typing import Optional

from .banner import show_banner
from .colour_design_system import C, _err, _hit, _ok, _warn, color
from .config import REPORT_DIR
from .input_helper import _ask, _ask_yn
from .mask_parser import parse_mask
from .stats_helpers import _human_count

# ═══════════════════════════════════════════════════════════════
#  POLICYGEN  —  masks that satisfy a complexity policy (v2.0)
# ═══════════════════════════════════════════════════════════════

# The four character classes a password policy constrains, in mask-token form.
_PG_CLASSES = ("?l", "?u", "?d", "?s")
_PG_NAMES = ("lower", "upper", "digit", "special")


def _mask_keyspace(mask: str) -> int:
    """Total combinations for a mask built only from class tokens."""
    try:
        _, combos, _ = parse_mask(mask)
    except ValueError:
        return 0
    return combos


def policygen(minlen: int, maxlen: int, mins: dict,
              maxs: Optional[dict] = None,
              max_masks: int = 100_000) -> tuple[list[str], bool]:
    """
    Enumerate every mask over ?l ?u ?d ?s whose character-class counts satisfy a
    password policy, like hashcat's policygen.  Returns (masks_sorted_by_keyspace,
    truncated_flag).  Masks are ordered cheapest-keyspace-first so the most likely
    passwords are tried soonest.
    """
    maxs = maxs or {}
    results: list[str] = []
    truncated = False
    minlen = max(1, minlen)
    maxlen = max(minlen, maxlen)
    # Guard against pathological enumeration (4**maxlen class-combinations).
    if maxlen > 12:
        raise ValueError(
            f"policygen max length {maxlen} is too large to enumerate "
            f"(limit 12); narrow the policy or lower --pg-maxlen."
        )

    for length in range(minlen, maxlen + 1):
        for combo in itertools.product(range(4), repeat=length):
            counts = [0, 0, 0, 0]
            for idx in combo:
                counts[idx] += 1
            ok = True
            for i, name in enumerate(_PG_NAMES):
                if counts[i] < mins.get(name, 0):
                    ok = False
                    break
                if name in maxs and counts[i] > maxs[name]:
                    ok = False
                    break
            if not ok:
                continue
            results.append("".join(_PG_CLASSES[idx] for idx in combo))
            if len(results) >= max_masks:
                truncated = True
                break
        if truncated:
            break

    results.sort(key=_mask_keyspace)
    return results, truncated


def action_policygen() -> None:
    """Interactive: generate masks that satisfy a complexity policy."""
    show_banner()
    print(color("  ┌─ POLICYGEN — masks for a complexity policy", C.YELLOW + C.BOLD))
    print()
    try:
        minlen = int(_ask("Min length", "8") or "8")
        maxlen = int(_ask("Max length", str(minlen)) or str(minlen))
        mins = {
            "lower":   int(_ask("Min lowercase", "1") or "0"),
            "upper":   int(_ask("Min uppercase", "1") or "0"),
            "digit":   int(_ask("Min digits",    "1") or "0"),
            "special": int(_ask("Min special",   "0") or "0"),
        }
    except ValueError:
        _err("Lengths and counts must be integers.")
        return
    if minlen < 1 or maxlen < minlen:
        _err("Need 1 <= min <= max length.")
        return
    if sum(mins.values()) > maxlen:
        _err(f"Policy needs at least {sum(mins.values())} chars but max length is {maxlen}.")
        return

    try:
        masks, truncated = policygen(minlen, maxlen, mins)
    except ValueError as exc:
        _err(str(exc))
        return
    if not masks:
        _warn("No masks satisfy that policy.")
        return

    total_ks = sum(_mask_keyspace(m) for m in masks)
    print()
    _hit("Masks produced", f"{len(masks):,}", C.GREEN)
    _hit("Total keyspace", _human_count(total_ks), C.YELLOW)
    if truncated:
        _warn("Output truncated at the mask cap — tighten the policy.")
    print()
    print(color("  ┌─ CHEAPEST MASKS FIRST", C.CYAN + C.BOLD))
    for m in masks[:15]:
        print(f"    {color(m, C.WHITE):<28} {color(_human_count(_mask_keyspace(m)), C.DIM)}")
    if len(masks) > 15:
        print(color(f"    … {len(masks) - 15:,} more", C.DIM))

    if _ask_yn("Save mask list to a file?", "n"):
        REPORT_DIR.mkdir(exist_ok=True, parents=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out = REPORT_DIR / f"oforge_policygen_{stamp}.masks"
        out.write_text("\n".join(masks) + "\n", encoding="utf-8")
        _ok(f"Saved → {out}")
