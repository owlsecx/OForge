from __future__ import annotations

from .charsets import CHARSETS, CUSTOM

# ═══════════════════════════════════════════════════════════════
# MASK PARSER
# ═══════════════════════════════════════════════════════════════


def _all_charsets() -> dict[str, str]:
    """Merge built-in and active custom charsets."""
    merged = dict(CHARSETS)
    for k, v in CUSTOM.items():
        if v:
            merged[k] = v
    return merged


def parse_mask(mask: str) -> tuple[list[str], int, int]:
    """
    Parse a mask string into a list of character-set strings.

    Returns
    -------
    segments  : list[str]  — each element is a charset string or a single literal char
    combos    : int        — total combinations
    word_len  : int        — fixed output word length
    """
    if not mask:
        return [], 0, 0

    cs       = _all_charsets()
    segments: list[str] = []
    combos   = 1
    i        = 0

    while i < len(mask):
        if mask[i] == "?" and i + 1 < len(mask):
            code = mask[i : i + 2]
            if code in cs:
                charset = cs[code]
                if not charset:
                    raise ValueError(
                        f"Charset token {code!r} is defined but empty."
                    )
                segments.append(charset)
                combos *= len(charset)
                i += 2
                continue
        # Literal character — wrap in a one-element string so itertools.product works
        segments.append(mask[i])
        i += 1

    return segments, combos, len(segments)


def _mask_valid(mask: str) -> tuple[bool, str]:
    """Return (is_valid, reason_string)."""
    if not mask or not mask.strip():
        return False, "Empty mask."
    try:
        segs, combos, length = parse_mask(mask)
    except ValueError as exc:
        return False, str(exc)
    if length == 0:
        return False, "Mask produced zero segments."
    if combos == 0:
        return False, "Mask produced zero combinations."
    return True, "ok"
