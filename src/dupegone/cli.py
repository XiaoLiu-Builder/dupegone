"""Command line interface for dupegone."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import report, scanner
from .scanner import result_to_dict
from .utils import human_size, parse_size


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="dupegone",
        description="Find duplicate files and largest files on disk — read-only, zero dependencies.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    def add_common(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("paths", nargs="+", help="Files or directories to scan.")
        sp.add_argument(
            "--min-size",
            default="1MB",
            help="Ignore files smaller than this (e.g. 512KB, 2MB, 1GB). Default: 1MB.",
        )
        sp.add_argument(
            "--top", type=int, default=20, help="How many largest files to list. Default: 20."
        )
        sp.add_argument(
            "--no-ignore",
            action="store_true",
            help="Do not skip common dependency / cache directories.",
        )
        sp.add_argument("--json", action="store_true", help="Output JSON.")

    s = sub.add_parser("scan", help="Scan for duplicates and large files.")
    add_common(s)
    s.add_argument(
        "--fail-on-waste",
        default=None,
        help="Exit 1 if duplicate waste exceeds this size (e.g. 100MB).",
    )

    d = sub.add_parser("duplicates", help="Only report duplicate groups.")
    add_common(d)

    b = sub.add_parser("big", help="Only report the largest files.")
    add_common(b)

    r = sub.add_parser("report", help="Write a Markdown or JSON report to a file.")
    add_common(r)
    r.add_argument("--format", choices=["md", "json"], default="md")
    r.add_argument("--out", type=Path, required=True, help="Report output path.")

    return p


def _run(args: argparse.Namespace) -> scanner.ScanResult:
    roots = [Path(p) for p in args.paths]
    return scanner.scan(
        roots,
        min_size=parse_size(args.min_size),
        big_top=args.top,
        skip_ignored=not args.no_ignore,
    )


def _print(result: scanner.ScanResult, mode: str, as_json: bool) -> None:
    if as_json:
        payload = result_to_dict(result)
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    print(report.render_summary(result))
    print()
    if mode in ("scan", "duplicates"):
        print("Duplicate groups")
        print(report.format_duplicates(result))
        print()
    if mode in ("scan", "big"):
        print("Largest files")
        print(report.format_big(result))


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    result = _run(args)

    if args.command == "report":
        report.write_report(result, args.format, args.out)
        print(f"Report written: {args.out}")
        return 0

    mode = {"scan": "scan", "duplicates": "duplicates", "big": "big"}[args.command]
    _print(result, mode, args.json)

    if args.command == "scan" and args.fail_on_waste:
        if result.duplicate_waste() > parse_size(args.fail_on_waste):
            print(
                f"\nDuplicate waste {human_size(result.duplicate_waste())} exceeds "
                f"{args.fail_on_waste}.",
                file=sys.stderr,
            )
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
