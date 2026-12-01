"""AC1：cases.jsonl 恰 30 条，3 类原始记录数量与说明一致。"""
from __future__ import annotations

import json

from tools.build_cases import build_all
from tools.eval_lint import lint
from tools.suite_config import CASES_JSONL, load_suite, read_cases, write_cases


def test_case_count_is_exactly_thirty(cases):
    assert len(cases) == 30
    raw_lines = [l for l in CASES_JSONL.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(raw_lines) == 30


def test_jsonl_every_line_is_valid_json(cases):
    raw_lines = [l for l in CASES_JSONL.read_text(encoding="utf-8").splitlines() if l.strip()]
    for line in raw_lines:
        assert isinstance(json.loads(line), dict)


def test_three_source_types_are_ten_each(cases, suite):
    declared = {c["id"]: c["count"] for c in suite["categories"]}
    assert declared == {"shorthand": 10, "voice_transcript": 12, "multi_party": 8}
    actual = {}
    for case in cases:
        actual[case["category"]] = actual.get(case["category"], 0) + 1
    assert actual == {"shorthand": 10, "voice_transcript": 12, "multi_party": 8}
    assert sum(actual.values()) == 30


def test_ids_are_unique_and_sequential(cases):
    ids = [c["id"] for c in cases]
    assert len(set(ids)) == 30
    assert ids[0].endswith("-001") and ids[-1].endswith("-030")


def test_lint_reports_zero_errors(cases, suite):
    report = lint(cases, suite)
    assert report["errors"] == []
    assert report["ok"] is True
    assert report["case_count"] == 30
    assert report["distribution"] == report["declared_distribution"]


def test_build_is_deterministic(tmp_path):
    target = tmp_path / "cases.jsonl"
    write_cases(build_all(), target)
    assert target.read_text(encoding="utf-8") == CASES_JSONL.read_text(encoding="utf-8")


def test_every_case_declares_source_type_matching_category(cases):
    for case in cases:
        assert case["input"]["source_type"] == case["category"]


def test_raw_text_present_and_substantial(cases):
    for case in cases:
        assert len(case["input"]["raw_text"]) >= 40


def test_suite_yaml_counts_match_cases(suite, cases):
    assert int(suite["case_count"]) == len(cases)
