"""Static finder for unused imports, orphan modules, and unreferenced assets."""

from __future__ import annotations

import ast
import contextlib
from dataclasses import dataclass
from pathlib import Path

ASSET_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".css", ".html", ".webp", ".ico"}
ENTRYPOINT_NAMES = {"__main__.py", "main.py", "app.py", "cli.py", "__init__.py", "conftest.py"}


@dataclass(frozen=True, slots=True)
class Finding:
    kind: str
    path: str
    detail: str
    line: int = 0

    def to_dict(self):
        return {"kind": self.kind, "path": self.path, "detail": self.detail, "line": self.line}


@dataclass(frozen=True, slots=True)
class DeadCodeReport:
    findings: tuple[Finding, ...]
    files_scanned: int

    @property
    def ok(self):
        return not self.findings

    def to_dict(self):
        return {
            "ok": self.ok,
            "files_scanned": self.files_scanned,
            "findings": [f.to_dict() for f in self.findings],
        }


def _used_names(tree):
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            used.add(node.id)
        elif isinstance(node, ast.Attribute):
            value = node
            while isinstance(value, ast.Attribute):
                value = value.value
            if isinstance(value, ast.Name):
                used.add(value.id)
    return used


def unused_imports(path):
    try:
        tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    except SyntaxError:
        return []
    used = _used_names(tree)
    findings = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".")[0]
                if bound not in used and alias.name != "annotations":
                    findings.append(Finding("unused_import", str(path), alias.name, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name == "*":
                    continue
                bound = alias.asname or alias.name
                if bound not in used:
                    findings.append(Finding("unused_import", str(path), alias.name, node.lineno))
    return findings


def _module_name(base, path):
    rel = path.relative_to(base)
    parts = []
    for part in rel.parts:
        if part == "__init__.py":
            continue
        parts.append(part.removesuffix(".py"))
    return ".".join(parts)


def scan_project(root):
    base = Path(root)
    python_files = sorted(
        p for p in base.rglob("*.py") if ".venv" not in p.parts and "__pycache__" not in p.parts
    )
    findings = []
    for path in python_files:
        findings.extend(unused_imports(path))

    all_text = {}
    for path in base.rglob("*"):
        if (
            path.is_file()
            and ".venv" not in path.parts
            and "__pycache__" not in path.parts
            and path.suffix
            in {".py", ".ts", ".tsx", ".js", ".jsx", ".md", ".json", ".toml", ".html", ".css"}
        ):
            with contextlib.suppress(OSError):
                all_text[path] = path.read_text(encoding="utf-8", errors="ignore")

    for path in python_files:
        if path.name in ENTRYPOINT_NAMES or path.name.startswith("test_"):
            continue
        module = _module_name(base, path)
        leaf = module.split(".")[-1]
        referenced = any(
            module in text or leaf in text for other, text in all_text.items() if other != path
        )
        if not referenced:
            findings.append(Finding("orphan_module", str(path), module, 0))

    for path in base.rglob("*"):
        if path.is_file() and path.suffix.lower() in ASSET_EXTENSIONS and ".venv" not in path.parts:
            referenced = any(path.name in text for other, text in all_text.items() if other != path)
            if not referenced:
                findings.append(Finding("unreferenced_asset", str(path), path.name, 0))

    findings.sort(key=lambda f: (f.path, f.line, f.kind, f.detail))
    return DeadCodeReport(tuple(findings), len(python_files))
