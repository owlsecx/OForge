<h1 align="center">🦉 OForge</h1>

<p align="center"><b>Mask Wordlist &amp; Policy Checker</b><br/>
Hashcat-style masks · custom charsets · rule engine · keyspace estimate · bloom dedup · batch · policygen</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OPass-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OPass"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OForge/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Generate wordlists only for engagements you are permitted to run. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · pure Python standard library · no runtime dependencies.

OForge generates targeted wordlists from Hashcat-style mask patterns (`?l ?u ?d
?s ?a` plus custom charsets `?1`–`?4`), applies a rule engine (leetspeak, case
toggles, appended numbers / years / symbols, …), and previews the keyspace size
and an estimated generation time before writing. It streams output with buffered
I/O, de-duplicates with a memory-efficient bloom filter, supports multi-mask
batch generation, analyses a mask without generating, and includes a
password-policy coverage checker. Large expansions require confirmation and a
default safety limit applies.

## 💭 Why I built this

Mask generators are either part of a cracking suite or one-off scripts that
happily try to write a petabyte. I wanted a focused, dependency-free generator
that tells me the keyspace and ETA *first*, lets me layer rules and custom
charsets, dedups as it streams so I don't blow up memory, and can double as a
quick policy-coverage check — with guardrails so an accidental `?a?a?a?a?a` asks
before it runs.

## ✨ Features

- **Masks** — `?l ?u ?d ?s ?a` + custom charsets `?1`–`?4`
- **Rule engine** — leet, case toggles, append numbers / years / symbols, …
- **Keyspace & time estimate** before generating
- **Safety** — large-expansion confirmation, default limit
- **Bloom-filter dedup** (memory-efficient), buffered streaming output
- **Batch** generation from a file of masks
- **Analyse** a mask (keyspace / charset breakdown) without generating
- **Policygen** — generate only the masks that satisfy a complexity policy (`--policygen` with `--pg-minlen` / `--pg-maxlen` / `--pg-min-lower` / `--pg-min-upper` / `--pg-min-digit` / `--pg-min-special`)
- **Password-policy** coverage report
- Config persistence, signal handling
- Interactive menu-driven TUI and a full non-interactive CLI

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Dependencies:** Python standard library only (no external pip packages required)

## 📥 Install

```bash
git clone https://github.com/owlsecx/OForge.git
cd OForge
pip install .          # installs the `OForge` command
# or: python3 -m oforge
```

## 🚀 Usage

```bash
OForge                                               # interactive menu
OForge --mask '?u?l?l?l?d?d' --output out.txt         # generate a wordlist
OForge --mask '?d?d?d?d' --rules leet,append_num --limit 10000
OForge --custom1 'abc' --mask '?1?1?d' --output out.txt
OForge --batch masks.txt --dedup bloom
OForge --analyse '?u?l?l?l?d?d?s'                     # keyspace only
OForge --policygen --pg-minlen 8 --pg-maxlen 10 --pg-min-digit 1 --pg-min-special 1
OForge --policy                                       # policy coverage report
```

## 🗂️ Project layout

A Python package (`oforge/`): `logging_setup`, `colour_design_system`, `config`,
`bloom`, `charsets`, `config_persist`, `banner`, `input_helper`, `mask_parser`,
`stats_helpers`, `rule_engine`, `generator_core`, the action modules
(`action_generate`, `action_batch`, `action_charsets`, `action_rules`,
`action_analyse`), `help_policy`, `cli_mode`, `main_menu` and `entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OForge/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
