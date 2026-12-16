from __future__ import annotations

from pathlib import Path
from typing import Iterator, Optional
import itertools
import threading
import time

from .bloom import BloomFilter
from .colour_design_system import C, color
from .config import _WRITE_BUF
from .logging_setup import log
from .mask_parser import parse_mask
from .rule_engine import _apply_rules
from .stats_helpers import _fmt_time, _human_count

# ═══════════════════════════════════════════════════════════════
# GENERATOR CORE
# ═══════════════════════════════════════════════════════════════


class _Progress:
    """Thread-safe progress bar rendered inline."""

    def __init__(self, total: int, bar_width: int = 48):
        self._total     = max(total, 1)
        self._bar_w     = bar_width
        self._generated = 0
        self._lock      = threading.Lock()
        self._start     = time.monotonic()
        self._stop_evt  = threading.Event()
        self._thread    = threading.Thread(
            target=self._loop, daemon=True, name="oforge-progress"
        )

    # ── public API ──────────────────────────────────────────────

    def increment(self, n: int = 1) -> None:
        with self._lock:
            self._generated += n

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop_evt.set()
        self._thread.join(timeout=1.5)
        # Erase progress line
        print("\r" + " " * 120 + "\r", end="", flush=True)

    # ── internal ────────────────────────────────────────────────

    def _render(self) -> None:
        with self._lock:
            gen = self._generated
        elapsed = time.monotonic() - self._start
        pct     = gen / self._total * 100
        filled  = int(pct / 100 * self._bar_w)
        bar     = (
            color("█" * filled, C.MAGENTA)
            + color("░" * (self._bar_w - filled), C.DIM)
        )
        rate = gen / elapsed if elapsed > 0 else 0
        eta  = (self._total - gen) / rate if rate > 0 else 0
        print(
            f"\r  [{bar}]"
            f" {color(f'{pct:5.1f}%', C.YELLOW)}"
            f"  {color(_human_count(gen), C.WHITE)}"
            f"  {color(f'{rate/1000:.0f}K/s', C.DIM)}"
            f"  ETA {color(_fmt_time(eta), C.DIM)}"
            f"   ",
            end="",
            flush=True,
        )

    def _loop(self) -> None:
        while not self._stop_evt.is_set():
            self._render()
            time.sleep(0.25)


def _word_stream(
    segments: list[str],
    rules: list[str],
    limit: int,
    stop_evt: threading.Event,
) -> Iterator[tuple[str, int]]:
    """
    Yield (word, variant_count) tuples.
    Applies rules if provided; respects limit and stop_evt.
    """
    written = 0
    for combo in itertools.product(*segments):
        if stop_evt.is_set():
            break
        word = "".join(combo)

        if rules:
            variants = _apply_rules(word, rules)
            for v in variants:
                yield v, 1
                written += 1
                if limit and written >= limit:
                    stop_evt.set()
                    return
        else:
            yield word, 1
            written += 1
            if limit and written >= limit:
                stop_evt.set()
                return

        if stop_evt.is_set():
            break


def generate(
    mask:      str,
    out_path:  Path,
    rules:     list[str],
    limit:     int,
    stop_evt:  threading.Event,
    dedup_filter: Optional[BloomFilter] = None,
    append_mode:  bool = False,
) -> dict:
    """
    Generate wordlist from *mask* + *rules* and write to *out_path*.

    Parameters
    ----------
    mask          : hashcat-style mask string
    out_path      : destination file
    rules         : list of rule names to apply per word
    limit         : max words to write (0 = unlimited)
    stop_evt      : threading.Event — set externally to abort
    dedup_filter  : optional BloomFilter for cross-mask deduplication
    append_mode   : open file in append mode (for batch streaming)

    Returns
    -------
    dict with keys: mask, generated, written, elapsed, out, size
    """
    segments, combos, word_len = parse_mask(mask)
    if not segments:
        log.error("parse_mask returned empty segments for mask %r", mask)
        return {"mask": mask, "generated": 0, "written": 0,
                "elapsed": 0.0, "out": str(out_path), "size": 0}

    total    = combos
    progress = _Progress(total)
    t_start  = time.monotonic()

    out_path.parent.mkdir(exist_ok=True, parents=True)
    open_mode = "a" if append_mode else "w"

    generated = 0
    written   = 0

    progress.start()
    try:
        with open(out_path, open_mode, encoding="utf-8",
                  errors="ignore", buffering=_WRITE_BUF) as fh:
            buf: list[str] = []
            BUF_THRESHOLD  = 4096   # flush every N words

            for word, _ in _word_stream(segments, rules, limit, stop_evt):
                generated += 1
                progress.increment()

                if dedup_filter is not None:
                    if word in dedup_filter:
                        continue
                    dedup_filter.add(word)

                buf.append(word)
                if len(buf) >= BUF_THRESHOLD:
                    fh.write("\n".join(buf) + "\n")
                    written += len(buf)
                    buf.clear()

            # Flush remainder
            if buf:
                fh.write("\n".join(buf) + "\n")
                written += len(buf)

    finally:
        progress.stop()

    elapsed = time.monotonic() - t_start
    size    = out_path.stat().st_size if out_path.exists() else 0

    log.info(
        "generate: mask=%r written=%d elapsed=%.2fs path=%s",
        mask, written, elapsed, out_path,
    )
    return {
        "mask":      mask,
        "generated": generated,
        "written":   written,
        "elapsed":   elapsed,
        "out":       str(out_path),
        "size":      size,
    }
