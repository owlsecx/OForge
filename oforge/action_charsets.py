from __future__ import annotations

from .banner import show_banner
from .charsets import CUSTOM
from .colour_design_system import C, _hit, _info, _ok, _warn, color, pause
from .config_persist import save_config
from .input_helper import _ask

# ═══════════════════════════════════════════════════════════════
# ACTION 3 — CUSTOM CHARSETS
# ═══════════════════════════════════════════════════════════════


_PRESETS: dict[str, tuple[str, str]] = {
    "1": ("Vowels",          "aeiouAEIOU"),
    "2": ("Consonants",      "bcdfghjklmnpqrstvwxyz"),
    "3": ("Common symbols",  "@#$%!"),
    "4": ("Years 2020-2030", "".join(str(y) for y in range(2020, 2031))),
    "5": ("PIN digits",      "0123456789"),
    "6": ("Hex digits",      "0123456789abcdefABCDEF"),
    "7": ("Arabic numerals", "٠١٢٣٤٥٦٧٨٩"),
}


def action_charsets() -> None:
    show_banner()
    print(color("  ┌─ CUSTOM CHARACTER SETS", C.YELLOW + C.BOLD))
    print()
    _info("Define ?1 / ?2 / ?3 / ?4 charsets.")
    _info("These are saved to config and persist across sessions.")
    print()

    # Show current state
    print(color("  ┌─ CURRENT CUSTOM SLOTS", C.YELLOW + C.BOLD))
    for slot, chars in CUSTOM.items():
        val = (
            color(f'"{chars[:50]}"', C.WHITE)
            if chars
            else color("(empty)", C.DIM)
        )
        _hit(slot, val, "")
    print()

    slots = {"1": "?1", "2": "?2", "3": "?3", "4": "?4"}
    sc    = _ask("Edit slot (1-4)", "1")
    slot  = slots.get(sc, "?1")

    print()
    print(f"  {color('[1]', C.GREEN)}  Enter characters manually")
    print(f"  {color('[2]', C.GREEN)}  Use preset")
    print(f"  {color('[3]', C.GREEN)}  Clear slot")
    print()
    mode = _ask("Mode", "1")

    if mode == "2":
        print()
        for k, (name, chars) in _PRESETS.items():
            print(
                f"  {color(k, C.GREEN)}"
                f"  {color(name, C.WHITE):<24}"
                f"  {color(chars[:40], C.DIM)}"
            )
        print()
        pc = _ask("Preset", "1")
        if pc in _PRESETS:
            CUSTOM[slot] = _PRESETS[pc][1]
            _ok(f'{slot} set to "{CUSTOM[slot][:50]}"')
        else:
            _warn("Unknown preset — no change.")

    elif mode == "3":
        CUSTOM[slot] = ""
        _ok(f"{slot} cleared.")

    else:
        chars = _ask(f"Characters for {slot}", "aeiou")
        # Deduplicate while preserving order
        seen_chars: set[str] = set()
        deduped = []
        for ch in chars:
            if ch not in seen_chars:
                seen_chars.add(ch)
                deduped.append(ch)
        CUSTOM[slot] = "".join(deduped)
        _ok(f'{slot} = "{CUSTOM[slot][:50]}"')

    save_config()
    pause()
