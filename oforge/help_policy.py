from __future__ import annotations

from datetime import datetime
from pathlib import Path
import json
import tempfile
import threading

from .banner import show_banner
from .colour_design_system import C, SEP, _err, _hit, _info, _ok, color, pause
from .config import REPORT_DIR, TOOL, VERSION
from .generator_core import generate
from .input_helper import _ask
from .mask_parser import _mask_valid
from .stats_helpers import _estimate, _human_count

# ═══════════════════════════════════════════════════════════════
# HELP & POLICY CHECK
# ═══════════════════════════════════════════════════════════════


def analyse_policy_sample(words: list) -> dict:
    total = len(words) or 1
    rules = [
        ("min_length_8",   lambda w: len(w) >= 8,  "At least 8 characters"),
        ("min_length_12",  lambda w: len(w) >= 12, "At least 12 characters"),
        ("has_lower",      lambda w: any(c.islower() for c in w), "Contains lowercase"),
        ("has_upper",      lambda w: any(c.isupper() for c in w), "Contains uppercase"),
        ("has_digit",      lambda w: any(c.isdigit() for c in w), "Contains digit"),
        ("has_special",    lambda w: any(not c.isalnum() for c in w), "Contains special"),
    ]
    out = {}
    for name, fn, desc in rules:
        hits = sum(1 for w in words if fn(w))
        out[name] = {"description": desc, "pass_count": hits,
                     "pass_pct": round(100.0 * hits / total, 2)}
    baseline = sum(
        1 for w in words
        if len(w) >= 8 and any(c.islower() for c in w)
        and any(c.isupper() for c in w) and any(c.isdigit() for c in w)
    )
    out["corporate_baseline"] = {
        "description": "len>=8 + lower + upper + digit",
        "pass_count": baseline,
        "pass_pct": round(100.0 * baseline / total, 2),
    }
    return out


def action_policy_check() -> None:
    show_banner()
    print(color("  ┌─ PASSWORD POLICY COVERAGE", C.YELLOW + C.BOLD))
    print()
    _info("Defensive report: candidates vs common password-policy rules.")
    mode = _ask("Source: [1] mask sample  [2] existing wordlist file", "1")
    sample = []
    if mode == "2":
        path = Path(_ask("Wordlist path"))
        if not path.exists():
            _err(f"Not found: {path}"); pause(); return
        with path.open("r", encoding="utf-8", errors="ignore") as fh:
            for i, line in enumerate(fh):
                w = line.rstrip("\n\r")
                if w:
                    sample.append(w)
                if i >= 50000:
                    break
        _ok(f"Loaded {len(sample):,} words (cap 50k)")
    else:
        mask = _ask("Mask (e.g. ?u?l?l?l?d?d?d?d)", "?u?l?l?l?d?d?d?d")
        ok, msg = _mask_valid(mask)
        if not ok:
            _err(msg); pause(); return
        est = _estimate(mask)
        _hit("Estimated combos", _human_count(est["combos"]), C.YELLOW)
        try:
            limit = min(int(_ask("Sample size", "5000") or "5000"), 50000)
        except ValueError:
            limit = 5000
        import tempfile
        fd, tmp_name = tempfile.mkstemp(prefix="oforge_pol_", suffix=".txt")
        import os as _os
        _os.close(fd)
        tmp = Path(tmp_name)
        stop = threading.Event()
        try:
            generate(mask, tmp, rules=[], limit=limit, stop_evt=stop)
            sample = tmp.read_text(encoding="utf-8", errors="ignore").splitlines()
            _ok(f"Sampled {len(sample):,} candidates")
        finally:
            try:
                tmp.unlink()
            except OSError:
                pass
    if not sample:
        _err("No words to analyse"); pause(); return
    report = analyse_policy_sample(sample)
    print(); print(SEP)
    print(color("  ┌─ POLICY RESULTS", C.YELLOW + C.BOLD)); print()
    for _n, data in report.items():
        col = (C.GREEN if data["pass_pct"] >= 50
               else C.ORANGE if data["pass_pct"] >= 20 else C.RED)
        _hit(data["description"][:40],
             f"{data['pass_count']:,}  ({data['pass_pct']}%)", col)
    print(SEP)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = REPORT_DIR / f"oforge_policy_{ts}.json"
    out.write_text(json.dumps({
        "tool": TOOL, "version": VERSION, "sample_size": len(sample),
        "generated": datetime.now().isoformat(), "policy": report,
        "advisory": "Password-policy awareness / authorised recovery testing only.",
    }, indent=2), encoding="utf-8")
    _ok(f"Policy report → {out}")
    pause()



def show_help() -> None:
    show_banner()
    print(color("""
  ╔══════════════════════════════════════════════════════════════╗
  ║                     OForge — HELP                           ║
  ╠══════════════════════════════════════════════════════════════╣
  ║                                                             ║
  ║  ┌─ MODULES                                                 ║
  ║  │  1  Generate      — single mask → wordlist               ║
  ║  │  2  Batch         — multiple masks from a file           ║
  ║  │  3  Custom Chars  — define ?1 ?2 ?3 ?4 slots             ║
  ║  │  4  Rule Preview  — test rules on a base word            ║
  ║  │  5  Analyse Mask  — entropy & complexity breakdown       ║
  ║                                                             ║
  ║  ┌─ CHARSET TOKENS                                          ║
  ║  │  ?l  a-z lowercase       ?u  A-Z uppercase               ║
  ║  │  ?d  0-9 digits          ?s  special chars               ║
  ║  │  ?h  hex 0-9a-f          ?H  hex 0-9A-F                  ║
  ║  │  ?a  all printable       ?1-4  custom slots              ║
  ║                                                             ║
  ║  ┌─ MASK EXAMPLES                                           ║
  ║  │  ?u?l?l?l?d?d        Bob19, Sam20, …                    ║
  ║  │  ?d?d?d?d             0000-9999 (PINs)                   ║
  ║  │  ?l?l?l?l?l?l?l?l    all 8-char lowercase                ║
  ║  │  Pass?d?d?d           Pass000-Pass999                    ║
  ║  │  ?u?l?l@?d?d?d        Abc@123 pattern                    ║
  ║                                                             ║
  ║  ┌─ RULE ENGINE                                             ║
  ║  │  upper / lower / capitalize / title / reverse            ║
  ║  │  double           wordword                               ║
  ║  │  reflect          worddrow                               ║
  ║  │  leet             a→4 e→3 i→1 o→0 s→5 t→7               ║
  ║  │  strip_non_ascii  remove non-ASCII chars                 ║
  ║  │  append:TEXT      add literal suffix                     ║
  ║  │  prepend:TEXT     add literal prefix                     ║
  ║  │  append_year      add years 1990-2030                    ║
  ║  │  append_num       add 00-99                              ║
  ║  │  append_sym       add ! @ # $ % & *                      ║
  ║  │  toggle           toggle each char case individually     ║
  ║                                                             ║
  ║  ┌─ CLI USAGE                                               ║
  ║  │  oforge --mask '?u?l?l?d?d' --output out.txt            ║
  ║  │  oforge --mask '?d?d?d?d' --rules leet,append_num       ║
  ║  │  oforge --batch masks.txt --output combined.txt          ║
  ║  │  oforge --analyse '?u?l?l?l?d?d'                        ║
  ║                                                             ║
  ║  ┌─ OUTPUT  →  oforge_output/                               ║
  ║  │  Logs    →  oforge_output/oforge.log                     ║
  ║  │  Config  →  oforge_output/oforge_config.json             ║
  ╚══════════════════════════════════════════════════════════════╝
""", C.CYAN))
    pause()
