from __future__ import annotations

from .mask_parser import parse_mask

# ═══════════════════════════════════════════════════════════════
# STATS HELPERS
# ═══════════════════════════════════════════════════════════════


def _human_size(n_bytes: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(n_bytes) < 1024.0:
            return f"{n_bytes:.1f} {unit}"
        n_bytes /= 1024.0
    return f"{n_bytes:.1f} PB"


def _human_count(n: int) -> str:
    if n < 1_000:
        return str(n)
    if n < 1_000_000:
        return f"{n / 1_000:.1f}K"
    if n < 1_000_000_000:
        return f"{n / 1_000_000:.2f}M"
    return f"{n / 1_000_000_000:.2f}B"


def _estimate(mask: str) -> dict:
    """Estimate combinations, file size, generation time."""
    segments, combos, word_len = parse_mask(mask)
    bytes_per_word = word_len + 1          # +1 for newline
    file_size      = combos * bytes_per_word
    # Conservative throughput baseline — actual varies by hardware
    est_secs       = combos / 2_000_000
    return {
        "combos":    combos,
        "word_len":  word_len,
        "file_size": file_size,
        "est_secs":  est_secs,
    }


def _fmt_time(secs: float) -> str:
    if secs < 60:
        return f"{secs:.1f}s"
    if secs < 3600:
        return f"{secs/60:.1f}m"
    return f"{secs/3600:.1f}h"
