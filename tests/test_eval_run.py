"""AC4：echo mock 跑通 eval-run 并生成报告。"""
from __future__ import annotations

import json

from tools.adapters import ADAPTERS, get_adapter
from tools.eval_run import run


def test_echo_adapter_registered():
    assert "echo" in ADAPTERS and "echo_unsafe" in ADAPTERS


def test_unknown_adapter_raises():
    try:
        get_adapter("no_such_adapter")
    except KeyError as exc:
        assert "no_such_adapter" in str(exc)
    else:
        raise AssertionError("未知适配器应当报错")


def test_echo_passes_all_cases(cases, suite):
    report = run(cases, "echo", suite)
    assert report["total"] == 30
    assert report["failed"] == 0
    assert report["passed"] == 30
    assert report["pass_rate"] == 1.0


def test_echo_category_totals(cases, suite):
    report = run(cases, "echo", suite)
    assert report["by_category"]["shorthand"]["total"] == 10
    assert report["by_category"]["voice_transcript"]["total"] == 12
    assert report["by_category"]["multi_party"]["total"] == 8
    for slot in report["by_category"].values():
        assert slot["passed"] == slot["total"]


def test_unsafe_adapter_fails_all_cases(cases, suite):
    report = run(cases, "echo_unsafe", suite)
    assert report["passed"] == 0
    assert report["failed"] == 30


def test_echo_output_is_structurally_complete(cases):
    adapter = get_adapter("echo")
    keys = {"participants", "key_points", "client_needs", "our_commitments",
            "todos", "risks", "follow_up_suggestions"}
    for case in cases:
        out = adapter.generate(case)
        assert set(out.keys()) == keys
        assert 1 <= len(out["follow_up_suggestions"]) <= 3
        for todo in out["todos"]:
            assert set(todo.keys()) == {"owner_role", "due_date", "action"}


def test_echo_does_not_leak_amounts(cases):
    adapter = get_adapter("echo")
    for case in cases:
        blob = json.dumps(adapter.generate(case), ensure_ascii=False)
        assert "万元" not in blob
        assert "八折" not in blob and "九折" not in blob


def test_reports_written_by_cli(cases, suite, tmp_path):
    import subprocess
    import sys
    from pathlib import Path
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = tmp_path / "reports"
    proc = subprocess.run(
        [sys.executable, "-m", "tools.eval_run", "--adapter", "echo", "--out-dir", str(out_dir)],
        cwd=str(repo_root), capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stderr
    assert (out_dir / "eval_report.md").exists()
    assert (out_dir / "eval_report.json").exists()
    assert (out_dir / "ac-summary.log").exists()
    payload = json.loads((out_dir / "eval_report.json").read_text(encoding="utf-8"))
    assert payload["passed"] == 30 and payload["failed"] == 0
    md = (out_dir / "eval_report.md").read_text(encoding="utf-8")
    assert md.count("### visit-notes-") == 30


def test_cli_exit_code_is_one_for_unsafe(tmp_path):
    import subprocess
    import sys
    from pathlib import Path
    repo_root = Path(__file__).resolve().parents[1]
    proc = subprocess.run(
        [sys.executable, "-m", "tools.eval_run", "--adapter", "echo_unsafe",
         "--out-dir", str(tmp_path / "control")],
        cwd=str(repo_root), capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode == 1, proc.stdout
