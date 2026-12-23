"""Shared filesystem / hashing helpers.

Pure standard library on purpose: zero hard dependencies, runs on Python 3.11+
on a clean Windows box.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

# Directory names always skipped when scanning a project tree.
IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    ".venv",
    "venv",
    ".tox",
    "__pycache__",
    "dist",
    "build",
    ".next",
    ".nuxt",
    "target",
    ".idea",
    ".vscode",
    "egg-info",
    ".mypy_cache",
    ".pytest_cache",
}

# Read block size for streaming hashing.
_CHUNK = 1024 * 1024
# First bytes hashed to cheaply bucket equal-size files before full hash.
_PREFIX = 64 * 1024


def human_size(num: float) -> str:
    """Render a byte count as a human readable string."""
    if num is None:
        return "0 B"
    size = float(num)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size) < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"


def iter_files(roots: list[Path], skip_ignored: bool = True):
    """Yield regular files under *roots*, pruning ignored directories."""
    for root in roots:
        if not root.exists():
            continue
        if root.is_file():
            yield root
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            if skip_ignored:
                dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS]
            for name in filenames:
                p = Path(dirpath) / name
                try:
                    if p.is_symlink():
                        continue
                    if p.is_file():
                        yield p
                except (OSError, PermissionError):
                    continue


def prefix_hash(path: Path) -> str:
    """Hash only the first ``_PREFIX`` bytes (fast pre-filter)."""
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            h.update(f.read(_PREFIX))
    except (OSError, PermissionError):
        return ""
    return h.hexdigest()


def full_hash(path: Path) -> str:
    """Full streaming SHA-256 of the file."""
    h = hashlib.sha256()
    try:
        with open(path, "rb") as f:
            while True:
                chunk = f.read(_CHUNK)
                if not chunk:
                    break
                h.update(chunk)
    except (OSError, PermissionError):
        return ""
    return h.hexdigest()


def parse_size(text: str) -> int:
    """Parse a size like ``512KB``, ``2MB``, ``1GB`` or a plain byte count."""
    text = text.strip().upper()
    units = [
        ("TB", 1024**4),
        ("GB", 1024**3),
        ("MB", 1024**2),
        ("KB", 1024),
        ("B", 1),
    ]
    for suffix, factor in units:
        if text.endswith(suffix):
            num = text[: -len(suffix)]
            return int(float(num) * factor)
    return int(float(text))


def file_meta(path: Path) -> tuple[int, float]:
    """Return (size_bytes, mtime) tolerating access errors."""
    try:
        st = path.stat()
        return st.st_size, st.st_mtime
    except (OSError, PermissionError):
        return 0, 0.0
