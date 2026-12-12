# cli-deadcode-finder

Static analyser flagging unused imports, orphan modules, and unreferenced assets in Python projects.

Built in Python for developer CLI workflows and media automation—fast, scriptable, and offline-testable.

## Problem

Dead code accumulates quietly: imports nobody uses, modules nothing imports, and assets no page references. This tool scans a project tree and reports those issues with locations.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Scan a project:

```bash
cli-deadcode-finder . --fail-on-findings
```

3. Emit JSON for CI:

```bash
cli-deadcode-finder . --format json > deadcode-report.json
```

## Architecture

Unused imports come from AST name analysis. Orphan detection builds dotted module names and checks references across source/docs/config text, exempting entrypoints (`main.py`, `app.py`, `cli.py`, `__init__.py`, `__main__.py`) and tests. Assets are flagged when their filename appears nowhere else.

## Usage

```python
from cli_deadcode_finder import scan_project

report = scan_project(".")
for finding in report.findings:
    print(finding.kind, finding.path, finding.detail)
```

CLI flags: positional `root`, `--format {text,json}`, and `--fail-on-findings`.

## License

Apache-2.0. See [LICENSE](LICENSE).
