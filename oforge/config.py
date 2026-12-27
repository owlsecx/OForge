from __future__ import annotations

from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# IDENTITY
# ═══════════════════════════════════════════════════════════════


TOOL       = "OForge"
VERSION    = "v2.0.0"
DEV        = "khaled.s.haddad"
SITE       = "owlsec.org"
YEAR       = "2026"
CONFIG_FILE = Path("oforge_output") / "oforge_config.json"
REPORT_DIR  = Path("oforge_output")

# Write buffer size — 64 KiB per flush keeps syscall overhead low
_WRITE_BUF = 65_536

# Safety caps for authorised lab use
SAFE_COMBO_WARN    = 1_000_000
SAFE_COMBO_HARD    = 50_000_000
SAFE_DEFAULT_LIMIT = 100_000
