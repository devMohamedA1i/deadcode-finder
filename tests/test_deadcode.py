import json

from cli_deadcode_finder import scan_project, unused_imports
from cli_deadcode_finder.cli import main


def test_unused_imports(tmp_path):
    path = tmp_path / "mod.py"
    path.write_text("import os\nimport sys\nprint(sys.argv)\n")
    findings = unused_imports(path)
    assert [f.detail for f in findings] == ["os"]


def test_scan_project(tmp_path):
    (tmp_path / "main.py").write_text("import used\nprint(used.value)\n")
    (tmp_path / "used.py").write_text("value = 1\nimport os\n")
    (tmp_path / "orphan.py").write_text("x = 1\n")
    (tmp_path / "logo.png").write_bytes(b"png")
    report = scan_project(tmp_path)
    kinds = {(f.kind, f.detail) for f in report.findings}
    assert ("unused_import", "os") in kinds
    assert ("orphan_module", "orphan") in kinds
    assert ("unreferenced_asset", "logo.png") in kinds


def test_cli_json(tmp_path, capsys):
    (tmp_path / "main.py").write_text("import os\n")
    assert main([str(tmp_path), "--format", "json", "--fail-on-findings"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["findings"]
