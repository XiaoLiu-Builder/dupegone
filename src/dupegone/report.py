"""Text table and Markdown / JSON report rendering."""
from __future__ import annotations

import json
from pathlib import Path

from .scanner import ScanResult
from .scanner import result_to_dict
from .utils import human_size


def render_summary(result: ScanResult) -> str:
    lines = [
        f"Scanned {result.scanned_count} files ({human_size(result.scanned_bytes)}).",
        f"  duplicate waste : {human_size(result.duplicate_waste())} "
        f"({result.duplicate_file_count()} copies in {len(result.duplicates)} groups)",
        f"  read errors     : {result.errors}",
    ]
    return "\n".join(lines)


def _table(headers: list[str], rows: list[list[str]]) -> str:
    if not rows:
        return "Nothing found."
    widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))

    def fmt(cells: list[str]) -> str:
        return "  ".join(c.ljust(widths[i]) for i, c in enumerate(cells))

    out = [fmt(headers), fmt(["-" * w for w in widths])]
    out += [fmt(r) for r in rows]
    return "\n".join(out)


def format_duplicates(result: ScanResult) -> str:
    rows = [
        [
            human_size(g.recoverable),
            str(g.count),
            human_size(g.size),
            g.files[0].path,
        ]
        for g in result.duplicates
    ]
    return _table(["Reclaimable", "Copies", "Size", "One copy path"], rows)


def format_big(result: ScanResult) -> str:
    rows = [[human_size(e.size), e.path] for e in result.big_files]
    return _table(["Size", "Path"], rows)


def render_markdown(result: ScanResult) -> str:
    lines: list[str] = ["# dupegone report", ""]
    lines.append(render_summary(result))
    lines.append("")
    lines.append("## Duplicate groups")
    lines.append("")
    if result.duplicates:
        lines.append("| Reclaimable | Copies | Size | Files |")
        lines.append("|---|---|---|---|")
        for g in result.duplicates:
            files = "<br>".join(f"`{f.path}`" for f in g.files)
            lines.append(
                f"| {human_size(g.recoverable)} | {g.count} | "
                f"{human_size(g.size)} | {files} |"
            )
    else:
        lines.append("No duplicate files found.")
    lines.append("")
    lines.append("## Largest files")
    lines.append("")
    if result.big_files:
        lines.append("| Size | Path |")
        lines.append("|---|---|")
        for e in result.big_files:
            lines.append(f"| {human_size(e.size)} | `{e.path}` |")
    lines.append("")
    return "\n".join(lines)


def write_report(result: ScanResult, fmt: str, out: Path) -> Path:
    fmt = fmt.lower()
    if fmt == "json":
        out.write_text(
            json.dumps(result_to_dict(result), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    else:
        out.write_text(render_markdown(result), encoding="utf-8")
    return out
