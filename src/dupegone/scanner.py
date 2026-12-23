"""Duplicate / large-file scanner.

Strategy
--------
1. Walk roots, collect regular files above ``min_size``.
2. Group by size: only equal-size files are hash candidates (cheap filter).
3. Bucket equal-size files by a fast prefix hash; confirm matches with a full
   SHA-256 digest before declaring a duplicate group.
4. Rank the largest files separately.

The scanner is read-only: it never modifies or deletes anything.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from .utils import file_meta, full_hash, iter_files, prefix_hash


@dataclass
class FileEntry:
    path: str
    size: int
    mtime: float
    digest: str = ""


@dataclass
class DuplicateGroup:
    digest: str
    size: int
    files: List[FileEntry] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.files)

    @property
    def recoverable(self) -> int:
        """Bytes that could be reclaimed if all but one copy were removed."""
        return (self.count - 1) * self.size


@dataclass
class ScanResult:
    duplicates: List[DuplicateGroup] = field(default_factory=list)
    big_files: List[FileEntry] = field(default_factory=list)
    scanned_count: int = 0
    scanned_bytes: int = 0
    errors: int = 0

    def duplicate_waste(self) -> int:
        return sum(g.recoverable for g in self.duplicates)

    def duplicate_file_count(self) -> int:
        return sum(g.count for g in self.duplicates)


def scan(
    roots: list[Path],
    min_size: int = 1024 * 1024,
    big_top: int = 20,
    skip_ignored: bool = True,
) -> ScanResult:
    result = ScanResult()
    entries: List[FileEntry] = []

    for path in iter_files(roots, skip_ignored=skip_ignored):
        size, mtime = file_meta(path)
        if size <= 0:
            continue
        if size < min_size:
            continue
        entries.append(FileEntry(path=str(path), size=size, mtime=mtime))
        result.scanned_count += 1
        result.scanned_bytes += size

    # Group by size first.
    by_size: dict[int, List[FileEntry]] = {}
    for e in entries:
        by_size.setdefault(e.size, []).append(e)

    candidates = [group for group in by_size.values() if len(group) > 1]

    duplicate_digests: dict[str, List[FileEntry]] = {}
    for group in candidates:
        # Prefix bucket to avoid full-hashing every file in a big size group.
        by_prefix: dict[str, List[FileEntry]] = {}
        for e in group:
            prefix = prefix_hash(Path(e.path))
            if not prefix:
                result.errors += 1
                continue
            by_prefix.setdefault(prefix, []).append(e)
        for prefix_matches in by_prefix.values():
            if len(prefix_matches) == 1:
                continue
            for e in prefix_matches:
                e.digest = full_hash(Path(e.path))
                if not e.digest:
                    result.errors += 1
                    continue
                duplicate_digests.setdefault(e.digest, []).append(e)

    for digest, files in duplicate_digests.items():
        if len(files) > 1:
            files.sort(key=lambda f: f.mtime)
            result.duplicates.append(
                DuplicateGroup(digest=digest, size=files[0].size, files=files)
            )

    result.duplicates.sort(key=lambda g: g.recoverable, reverse=True)
    result.big_files = sorted(entries, key=lambda e: e.size, reverse=True)[:big_top]
    return result


def result_to_dict(result: ScanResult) -> dict:
    return {
        "scanned_count": result.scanned_count,
        "scanned_bytes": result.scanned_bytes,
        "duplicate_waste": result.duplicate_waste(),
        "duplicate_file_count": result.duplicate_file_count(),
        "errors": result.errors,
        "duplicates": [
            {
                "digest": g.digest,
                "size": g.size,
                "count": g.count,
                "recoverable": g.recoverable,
                "files": [f.path for f in g.files],
            }
            for g in result.duplicates
        ],
        "big_files": [
            {"path": f.path, "size": f.size} for f in result.big_files
        ],
    }
