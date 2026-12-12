"""CLI for cli-deadcode-finder."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import scan_project


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-deadcode-finder",
        description="Flag unused imports, orphan modules, and unreferenced assets.",
    )
    p.add_argument("root", nargs="?", type=Path, default=Path("."))
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-findings", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = scan_project(args.root)
        if args.format == "json":
            print(json.dumps(report.to_dict(), indent=2))
        else:
            for finding in report.findings:
                print(f"{finding.path}:{finding.line}: {finding.kind}: {finding.detail}")
            print(f"scanned {report.files_scanned} Python files; findings: {len(report.findings)}")
        return 1 if args.fail_on_findings and report.findings else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
