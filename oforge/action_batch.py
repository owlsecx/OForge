from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional
import threading

from .banner import show_banner
from .bloom import BloomFilter
from .colour_design_system import C, SEP2, _err, _hit, _info, _ok, _warn, color, pause
from .config import REPORT_DIR, _WRITE_BUF
from .generator_core import generate
from .input_helper import _ask, _ask_yn
from .mask_parser import _mask_valid
from .stats_helpers import _estimate, _human_count, _human_size

# ═══════════════════════════════════════════════════════════════
# ACTION 2 — BATCH (multiple masks)
# ═══════════════════════════════════════════════════════════════


def action_batch() -> None:
    show_banner()
    print(color("  ┌─ BATCH GENERATION", C.YELLOW + C.BOLD))
    print()
    _info("Run multiple masks and combine output into a single file.")
    _info("File format: one mask per line.  Lines starting with # are comments.")
    print()

    path = _ask("Masks file", "masks.txt")
    masks_path = Path(path)
    if not masks_path.exists():
        _err(f"File not found: {path}")
        pause()
        return

    try:
        raw_lines = masks_path.read_text(encoding="utf-8").splitlines()
        masks = [
            ln.strip()
            for ln in raw_lines
            if ln.strip() and not ln.strip().startswith("#")
        ]
    except Exception as exc:
        _err(f"Cannot read masks file: {exc}")
        pause()
        return

    if not masks:
        _err("No valid masks found in file.")
        pause()
        return

    _info(f"Loaded {color(str(len(masks)), C.WHITE)} mask(s).")
    print()

    # ── Deduplication mode ──────────────────────────────────────
    print(color("  ┌─ DEDUPLICATION", C.YELLOW + C.BOLD))
    print(f"    {color('[1]', C.GREEN)}  None       — fastest, may contain duplicates")
    print(f"    {color('[2]', C.GREEN)}  Bloom      — probabilistic (~0.1% false-positive), low memory")
    print(f"    {color('[3]', C.GREEN)}  Exact set  — 100% accurate, high memory")
    print()
    dedup_choice = _ask("Dedup mode", "1")
    bloom_filter:   Optional[BloomFilter] = None
    exact_seen:     Optional[set]         = None

    if dedup_choice == "2":
        bloom_filter = BloomFilter()
        _info("Bloom filter initialised.")
    elif dedup_choice == "3":
        exact_seen = set()
        _info("Exact-match dedup set initialised.")

    # ── Output path ─────────────────────────────────────────────
    REPORT_DIR.mkdir(exist_ok=True)
    stamp    = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = Path(_ask(
        "Output file",
        str(REPORT_DIR / f"oforge_batch_{stamp}.txt"),
    ))

    # ── Per-mask estimates ──────────────────────────────────────
    total_combos = 0
    total_size   = 0
    print()
    print(color("  ┌─ ESTIMATES PER MASK", C.YELLOW + C.BOLD))
    valid_masks: list[str] = []
    for mask in masks:
        ok, reason = _mask_valid(mask)
        if not ok:
            print(f"  {color('[!]', C.RED)}  {color(mask, C.DIM)} — {reason}")
            continue
        est = _estimate(mask)
        total_combos += est["combos"]
        total_size   += est["file_size"]
        valid_masks.append(mask)
        print(
            f"  {color(mask, C.MAGENTA):<32}"
            f"  {color(_human_count(est['combos']), C.YELLOW)}"
            f"  {color(_human_size(est['file_size']), C.DIM)}"
        )

    if not valid_masks:
        _err("No valid masks to process.")
        pause()
        return

    print()
    _hit("Total combinations", _human_count(total_combos), C.YELLOW)
    _hit("Total size est.",    _human_size(total_size))
    print()

    if not _ask_yn("Start batch? (y/n)", "y"):
        pause()
        return

    # ── Run all masks ────────────────────────────────────────────
    all_stats:  list[dict] = []
    stop_evt = threading.Event()

    # Ensure output file is clean before appending
    out_path.write_text("", encoding="utf-8")

    for i, mask in enumerate(valid_masks, 1):
        print()
        print(color(f"  ┌─ [{i}/{len(valid_masks)}]  {mask}", C.YELLOW + C.BOLD))
        print()

        tmp = REPORT_DIR / f"_oforge_tmp_{i}.txt"
        stop_evt.clear()

        try:
            stats = generate(mask, tmp, [], 0, stop_evt)
        except KeyboardInterrupt:
            stop_evt.set()
            _warn("Interrupted — partial batch saved.")
            break

        # Stream temp file into combined output
        written = 0
        try:
            with (
                open(tmp, "r", encoding="utf-8", errors="ignore") as tf,
                open(out_path, "a", encoding="utf-8", errors="ignore",
                     buffering=_WRITE_BUF) as of,
            ):
                buf: list[str] = []
                for line in tf:
                    word = line.rstrip("\n")
                    if not word:
                        continue

                    # Deduplication
                    if bloom_filter is not None:
                        if word in bloom_filter:
                            continue
                        bloom_filter.add(word)
                    elif exact_seen is not None:
                        if word in exact_seen:
                            continue
                        exact_seen.add(word)

                    buf.append(word)
                    if len(buf) >= 4096:
                        of.write("\n".join(buf) + "\n")
                        written += len(buf)
                        buf.clear()

                if buf:
                    of.write("\n".join(buf) + "\n")
                    written += len(buf)
        finally:
            tmp.unlink(missing_ok=True)

        stats["written"] = written
        all_stats.append(stats)
        _ok(f"{_human_count(written)} words written  ←  {mask}")

    # ── Final summary ────────────────────────────────────────────
    total_written = sum(s["written"] for s in all_stats)
    print()
    print(SEP2)
    print(color("  ┌─ BATCH COMPLETE", C.YELLOW + C.BOLD))
    _hit("Masks processed", len(all_stats),              C.MAGENTA)
    _hit("Total words",     f"{total_written:,}",        C.GREEN)
    _hit("Output",          str(out_path)[:60],          C.CYAN)
    print(SEP2)
    pause()
