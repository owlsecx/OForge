from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional
import argparse
import math
import signal
import sys
import threading

from .bloom import BloomFilter
from .charsets import CUSTOM
from .config import REPORT_DIR, SAFE_COMBO_HARD, _WRITE_BUF
from .generator_core import generate
from .mask_parser import _mask_valid, parse_mask
from .policygen import _mask_keyspace, policygen
from .stats_helpers import _estimate, _fmt_time, _human_count, _human_size

# ═══════════════════════════════════════════════════════════════
# CLI MODE
# ═══════════════════════════════════════════════════════════════


def _build_argparser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="oforge",
        description="OForge — Mask Wordlist & Policy Checker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  oforge --mask '?u?l?l?l?d?d' --output out.txt
  oforge --mask '?d?d?d?d'     --rules leet,append_num --limit 10000
  oforge --batch masks.txt     --output combined.txt --dedup bloom
  oforge --analyse '?u?l?l?d?d?s'
""",
    )
    grp = p.add_mutually_exclusive_group()
    grp.add_argument("--mask",    metavar="MASK",    help="single mask pattern")
    grp.add_argument("--batch",   metavar="FILE",    help="file of masks (one per line)")
    grp.add_argument("--analyse", metavar="MASK",    help="analyse mask and exit")
    grp.add_argument("--policygen", action="store_true",
                     help="generate masks that satisfy a password-complexity policy")

    # policygen policy (used only with --policygen)
    p.add_argument("--pg-minlen",      metavar="N", type=int, default=8, help="min password length (policygen)")
    p.add_argument("--pg-maxlen",      metavar="N", type=int, default=8, help="max password length (policygen)")
    p.add_argument("--pg-min-lower",   metavar="N", type=int, default=0, help="min lowercase chars")
    p.add_argument("--pg-min-upper",   metavar="N", type=int, default=0, help="min uppercase chars")
    p.add_argument("--pg-min-digit",   metavar="N", type=int, default=0, help="min digits")
    p.add_argument("--pg-min-special", metavar="N", type=int, default=0, help="min special chars")
    p.add_argument("--pg-max-masks",   metavar="N", type=int, default=100000, help="cap number of masks emitted")

    p.add_argument("--output",  metavar="FILE",   default="",
                   help="output file (default: auto-named in oforge_output/)")
    p.add_argument("--rules",   metavar="RULES",  default="",
                   help="comma-separated rules to apply")
    p.add_argument("--limit",   metavar="N",      type=int, default=100000,
                   help="max words to write (0=unlimited)")
    p.add_argument("--dedup",   metavar="MODE",   choices=["none","bloom","exact"],
                   default="none", help="deduplication mode for batch")
    p.add_argument("--custom1", metavar="CHARS",  default="", help="custom charset ?1")
    p.add_argument("--custom2", metavar="CHARS",  default="", help="custom charset ?2")
    p.add_argument("--custom3", metavar="CHARS",  default="", help="custom charset ?3")
    p.add_argument("--custom4", metavar="CHARS",  default="", help="custom charset ?4")
    p.add_argument("-V", "--version", action="version", version="OForge 2.0.0")
    p.add_argument("--policy", action="store_true", help="run password-policy coverage report")
    return p


def _cli_main(args: argparse.Namespace) -> int:
    """Non-interactive CLI execution. Returns exit code."""
    # Apply custom charsets from CLI
    for slot, val in [
        ("?1", args.custom1), ("?2", args.custom2),
        ("?3", args.custom3), ("?4", args.custom4),
    ]:
        if val:
            CUSTOM[slot] = val

    rules = [r.strip() for r in args.rules.split(",") if r.strip()] if args.rules else []
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    REPORT_DIR.mkdir(exist_ok=True, parents=True)

    # ── Analyse ─────────────────────────────────────────────────
    if args.analyse:
        mask = args.analyse
        ok, reason = _mask_valid(mask)
        if not ok:
            print(f"[✘] Invalid mask: {reason}", file=sys.stderr)
            return 1
        segments, combos, word_len = parse_mask(mask)
        est          = _estimate(mask)
        entropy_bits = math.log2(combos) if combos > 1 else 0.0
        print(f"mask        : {mask}")
        print(f"combinations: {_human_count(combos)}")
        print(f"word_length : {word_len}")
        print(f"file_size   : {_human_size(est['file_size'])}")
        print(f"entropy     : {entropy_bits:.1f} bits")
        print(f"est_time    : {_fmt_time(est['est_secs'])}")
        return 0

    # ── Policygen ────────────────────────────────────────────────
    if args.policygen:
        mins = {
            "lower":   args.pg_min_lower,
            "upper":   args.pg_min_upper,
            "digit":   args.pg_min_digit,
            "special": args.pg_min_special,
        }
        if args.pg_minlen < 1 or args.pg_maxlen < args.pg_minlen:
            print("[✘] Need 1 <= --pg-minlen <= --pg-maxlen.", file=sys.stderr)
            return 1
        req = sum(mins.values())
        if req > args.pg_maxlen:
            print(f"[✘] Policy needs at least {req} chars but --pg-maxlen is {args.pg_maxlen}.",
                  file=sys.stderr)
            return 1
        try:
            masks, truncated = policygen(args.pg_minlen, args.pg_maxlen, mins,
                                         max_masks=args.pg_max_masks)
        except ValueError as exc:
            print(f"[✘] {exc}", file=sys.stderr)
            return 1
        if not masks:
            print("[✘] No masks satisfy that policy.", file=sys.stderr)
            return 1
        total_ks = sum(_mask_keyspace(m) for m in masks)
        if args.output:
            Path(args.output).parent.mkdir(exist_ok=True, parents=True)
            Path(args.output).write_text("\n".join(masks) + "\n", encoding="utf-8")
            print(f"[✔] {len(masks):,} policy mask(s) → {args.output}")
        else:
            print("\n".join(masks))
        print(f"[*] masks={len(masks):,}  total_keyspace={_human_count(total_ks)}"
              + ("  (truncated)" if truncated else ""), file=sys.stderr)
        return 0

    # ── Single mask ──────────────────────────────────────────────
    if args.mask:
        mask = args.mask
        ok, reason = _mask_valid(mask)
        if not ok:
            print(f"[✘] Invalid mask: {reason}", file=sys.stderr)
            return 1
        out_path = Path(args.output) if args.output else REPORT_DIR / f"oforge_{stamp}.txt"
        est = _estimate(mask)
        lim = args.limit or 0
        if est["combos"] >= SAFE_COMBO_HARD and (not lim or lim > SAFE_COMBO_HARD):
            print(f"[✘] Combos {est['combos']:,} exceed safety cap {SAFE_COMBO_HARD:,}. "
                  f"Pass a lower --limit.", file=sys.stderr)
            return 1
        stop_evt = threading.Event()
        _register_signal(stop_evt)
        stats = generate(mask, out_path, rules, args.limit, stop_evt)
        print(
            f"[✔] {_human_count(stats['written'])} words → {out_path}"
            f"  ({_fmt_time(stats['elapsed'])})"
        )
        return 0

    # ── Batch ────────────────────────────────────────────────────
    if args.batch:
        masks_path = Path(args.batch)
        if not masks_path.exists():
            print(f"[✘] File not found: {args.batch}", file=sys.stderr)
            return 1
        masks = [
            ln.strip()
            for ln in masks_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        if not masks:
            print("[✘] No masks in file.", file=sys.stderr)
            return 1

        out_path = Path(args.output) if args.output else REPORT_DIR / f"oforge_batch_{stamp}.txt"
        out_path.write_text("", encoding="utf-8")

        bloom_filter: Optional[BloomFilter] = None
        exact_seen:   Optional[set]         = None
        if args.dedup == "bloom":
            bloom_filter = BloomFilter()
        elif args.dedup == "exact":
            exact_seen = set()

        stop_evt = threading.Event()
        _register_signal(stop_evt)
        total_written = 0

        for mask in masks:
            ok, reason = _mask_valid(mask)
            if not ok:
                print(f"[!] Skipping invalid mask {mask!r}: {reason}", file=sys.stderr)
                continue
            tmp = REPORT_DIR / f"_oforge_cli_tmp.txt"
            stop_evt.clear()
            stats = generate(mask, tmp, rules, args.limit, stop_evt)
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
                        if bloom_filter and word in bloom_filter:
                            continue
                        if bloom_filter:
                            bloom_filter.add(word)
                        if exact_seen is not None and word in exact_seen:
                            continue
                        if exact_seen is not None:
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
            total_written += written
            print(f"[✔] {_human_count(written)} words ← {mask}")

        print(f"[✔] Total: {_human_count(total_written)} words → {out_path}")
        return 0

    # No action specified
    print("[!] No action specified.  Use --mask, --batch, or --analyse.", file=sys.stderr)
    return 1


def _register_signal(stop_evt: threading.Event) -> None:
    """Register SIGINT / SIGTERM handlers to set stop_evt gracefully."""
    def _handler(sig, frame):
        stop_evt.set()
        print("\n[!] Signal received — stopping gracefully…", file=sys.stderr)

    signal.signal(signal.SIGINT,  _handler)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handler)
