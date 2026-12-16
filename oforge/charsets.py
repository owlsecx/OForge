from __future__ import annotations

# ═══════════════════════════════════════════════════════════════
# CHARACTER SETS
# ═══════════════════════════════════════════════════════════════


CHARSETS: dict[str, str] = {
    "?l": "abcdefghijklmnopqrstuvwxyz",
    "?u": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "?d": "0123456789",
    "?s": r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~""",
    "?h": "0123456789abcdef",
    "?H": "0123456789ABCDEF",
    "?b": "".join(chr(i) for i in range(256)),
}
CHARSETS["?a"] = CHARSETS["?l"] + CHARSETS["?u"] + CHARSETS["?d"] + CHARSETS["?s"]

# Custom charsets — user-defined slots ?1-?4
CUSTOM: dict[str, str] = {"?1": "", "?2": "", "?3": "", "?4": ""}

CHARSET_NAMES: dict[str, str] = {
    "?l": "lowercase a-z",
    "?u": "uppercase A-Z",
    "?d": "digits 0-9",
    "?s": "special chars",
    "?h": "hex lowercase",
    "?H": "hex uppercase",
    "?a": "all printable",
    "?1": "custom slot 1",
    "?2": "custom slot 2",
    "?3": "custom slot 3",
    "?4": "custom slot 4",
}
