<div align="center">

# dupegone

**Find duplicate files and the biggest space hogs on your disk — read-only, offline, zero dependencies.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](#)
[![Status](https://img.shields.io/badge/status-MVP-orange.svg)](#roadmap)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

## Why

Backups pile up, downloads get duplicated, and the same video / archive / virtual machine
ends up in five folders. Generic cleaners don't compare file contents, and most dedup tools
either need a heavy engine, upload your files somewhere, or force you to eyeball a huge list.

**dupegone** walks your folders, groups identical files by size first, confirms matches with a
fast prefix hash and a full SHA-256 digest, then tells you exactly how much space each duplicate
group could reclaim. It never deletes anything on its own.

## What you get

```text
$ dupegone scan ~/Downloads ~/Documents --min-size 10MB

Scanned 1,284 files (41.2 GB).
  duplicate waste : 12.4 GB (3,912 copies in 1,204 groups)
  read errors     : 0

Duplicate groups
Reclaimable  Copies  Size     One copy path
-----------  ------  -------  ------------------------------
6.0 GB       4       2.0 GB   ~/Downloads/backup-2024.tar
3.1 GB       3       1.5 GB   ~/Movies/holiday-clip.mov
...
```

- **Content-aware dedup** — size grouping, prefix hash, then full SHA-256 confirmation.
- **Largest files first** — a ranked list of your biggest space hogs.
- **Read-only & safe** — it reports and suggests; deletion stays a human decision.
- **Offline & private** — everything runs locally, files never leave your disk.
- **Zero hard dependencies** — Python standard library only, installs in seconds.
- **Reports & CI-friendly** — Markdown / JSON output, optional exit code on waste threshold.

## Quick start

> Requires Python 3.11+ on Windows.

### From source

```bash
git clone https://github.com/XiaoLiu-Builder/dupegone.git
cd dupegone
pip install -e .
```

### Run without installing

```bash
set PYTHONPATH=src
python -m dupegone scan C:\Users\you\Downloads
```

## Commands

| Command | What it does |
|---|---|
| `dupegone scan <paths...>` | Scan for duplicates and large files. |
| `dupegone duplicates <paths...>` | Only report duplicate groups. |
| `dupegone big <paths...> --top 20` | Only report the largest files. |
| `dupegone report <paths...> --format md --out report.md` | Write a Markdown report. |
| `dupegone report <paths...> --format json --out report.json` | Write a JSON report. |

### Options

| Option | Meaning |
|---|---|
| `--min-size 10MB` | Ignore files smaller than this (`512KB`, `2MB`, `1GB`…). Default: `1MB`. |
| `--top 20` | How many largest files to list. Default: `20`. |
| `--no-ignore` | Also scan common dependency / cache directories. |
| `--json` | Emit JSON instead of a table. |
| `--fail-on-waste 100MB` | Exit `1` if duplicate waste exceeds this size (CI gate). |

## How it works

1. **Walk** the given paths, skip ignored directories (`.git`, `node_modules`, `.venv`,
   `__pycache__`, `dist`, `build`, …).
2. **Group by size** — only equal-size files are hash candidates (cheap first filter).
3. **Prefix hash** the first 64 KB to bucket likely matches.
4. **Full SHA-256** confirms the bucket, so a group is reported only when contents match exactly.
5. **Rank** duplicates by reclaimable space and list the largest files separately.

## What it scans

- **Duplicate files** — exact-content matches across folders you point it at.
- **Large files** — top-N biggest files, wherever they live.
- **Ignored by default** — VCS, dependency, virtualenv and build/cache directories.

> dupegone is a read-only helper. It does not remove files; review the report and keep the copy
> you want. Similar-but-not-identical files (e.g. re-encoded videos) are not matched yet.

## Roadmap

- [ ] Fuzzy / near-duplicate detection (same image re-encoded, near-identical text)
- [ ] Hard-link suggestion for identical files on the same volume
- [ ] Interactive TUI with keep/delete choices
- [ ] Config file for ignore paths and extra size thresholds
- [ ] Progress bar and faster multi-threaded hashing
- [ ] Rich colored terminal output

## Contributing

Issues and PRs are welcome. Read the roadmap above, pick an item, and open an issue first if you
want to discuss a change. Keep the standard-library-first principle: a new hard dependency
needs a good reason.

## License

[MIT](./LICENSE)
