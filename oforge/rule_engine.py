from __future__ import annotations

from .logging_setup import log

# ═══════════════════════════════════════════════════════════════
# RULE ENGINE
# ═══════════════════════════════════════════════════════════════


LEET_MAP: dict[str, str] = {
    "a": "4", "e": "3", "i": "1",
    "o": "0", "s": "5", "t": "7",
    "A": "4", "E": "3", "I": "1",
    "O": "0", "S": "5", "T": "7",
}

RULE_DESCRIPTIONS: dict[str, str] = {
    "upper":           "ALL UPPERCASE",
    "lower":           "all lowercase",
    "capitalize":      "First letter uppercase",
    "title":           "Title Case Every Word",
    "reverse":         "esreveR the word",
    "leet":            "l33t substitution  a→4 e→3 i→1 o→0 s→5 t→7",
    "double":          "wordword  — duplicate the word",
    "reflect":         "worddrow  — word + reverse",
    "strip_non_ascii": "Remove non-ASCII characters",
    "append:TEXT":     "Append literal suffix  (e.g. append:123)",
    "prepend:TEXT":    "Prepend literal prefix  (e.g. prepend:@)",
    "append_year":     "Append years 1990-2030",
    "append_num":      "Append 00-99",
    "append_sym":      "Append common symbols  ! @ # $ %",
    "toggle":          "Toggle each character case individually",
}

_APPEND_SYMS = ("!", "@", "#", "$", "%", "&", "*")
_APPEND_YEARS = tuple(str(y) for y in range(1990, 2031))
_APPEND_NUMS  = tuple(str(n).zfill(2) for n in range(100))


def _apply_rules(word: str, rules: list[str]) -> list[str]:
    """
    Apply transformation rules to *word*.

    Rules are applied in sequence; each rule may expand the current
    working set.  Returns a sorted, deduplicated list of all variants
    (including the original word).
    """
    results: set[str] = {word}

    for rule in rules:
        new_set: set[str] = set()

        for w in results:
            if rule == "upper":
                new_set.add(w.upper())

            elif rule == "lower":
                new_set.add(w.lower())

            elif rule == "capitalize":
                new_set.add(w.capitalize())

            elif rule == "title":
                new_set.add(w.title())

            elif rule == "reverse":
                new_set.add(w[::-1])

            elif rule == "leet":
                new_set.add("".join(LEET_MAP.get(c, c) for c in w))

            elif rule == "double":
                new_set.add(w + w)

            elif rule == "reflect":
                new_set.add(w + w[::-1])

            elif rule == "strip_non_ascii":
                cleaned = "".join(c for c in w if ord(c) < 128)
                if cleaned:
                    new_set.add(cleaned)

            elif rule.startswith("append:"):
                new_set.add(w + rule[7:])

            elif rule.startswith("prepend:"):
                new_set.add(rule[8:] + w)

            elif rule == "append_year":
                new_set.update(w + yr for yr in _APPEND_YEARS)

            elif rule == "append_num":
                new_set.update(w + n for n in _APPEND_NUMS)

            elif rule == "append_sym":
                new_set.update(w + s for s in _APPEND_SYMS)

            elif rule == "toggle":
                for idx in range(len(w)):
                    chars    = list(w)
                    chars[idx] = chars[idx].swapcase()
                    new_set.add("".join(chars))

            else:
                log.warning("Unknown rule ignored: %r", rule)

        results.update(new_set)

    return sorted(results)
