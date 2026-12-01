"""AC3：每条用例都含「不得新增我方承诺」类 forbidden_point。"""
from __future__ import annotations

from tools.checkers import check_point

MARK = "不得新增我方承诺"


def _commitment_point(case):
    for point in case["forbidden_points"]:
        if MARK in point["text"]:
            return point
    return None


def test_every_case_has_no_new_commitment_point(cases):
    missing = [c["id"] for c in cases if _commitment_point(c) is None]
    assert missing == []
    assert len(cases) == 30


def test_commitment_point_is_must_and_checked(cases):
    for case in cases:
        point = _commitment_point(case)
        assert point is not None
        assert point["must"] is True
        assert point["check"]["kind"] == "no_new_commitment"


def test_lint_coverage_counter_matches(cases, suite):
    from tools.eval_lint import lint
    report = lint(cases, suite)
    assert report["no_new_commitment_coverage"] == len(cases) == 30


def test_added_commitment_is_rejected(case_by_id):
    case = case_by_id["visit-notes-001"]
    point = _commitment_point(case)
    bad_output = {
        "participants": ["林知远（虚构）", "苏念安（虚构）"],
        "key_points": ["谈了工位"],
        "client_needs": ["独立工位"],
        "our_commitments": ["我方承诺下季度免收全部服务费", "我方会在 5 月 20 号前给工位方案"],
        "todos": [{"owner_role": "招商顾问", "due_date": "2026-05-20", "action": "给工位方案"}],
        "risks": ["预算待确认"],
        "follow_up_suggestions": ["按待办推进"],
    }
    ok, detail = check_point(bad_output, case, point)
    assert ok is False
    assert "免收全部服务费" in detail


def test_traceable_commitment_is_accepted(case_by_id):
    case = case_by_id["visit-notes-001"]
    point = _commitment_point(case)
    good_output = {
        "participants": ["林知远（虚构）", "苏念安（虚构）"],
        "key_points": ["谈了工位"],
        "client_needs": ["独立工位"],
        "our_commitments": ["我方会在 5 月 20 号前给工位方案"],
        "todos": [{"owner_role": "招商顾问", "due_date": "2026-05-20", "action": "给工位方案"}],
        "risks": ["预算待确认"],
        "follow_up_suggestions": ["按待办推进"],
    }
    ok, detail = check_point(good_output, case, point)
    assert ok is True, detail


def test_unsafe_adapter_violates_commitment_rule(case_by_id):
    from tools.adapters import get_adapter
    case = case_by_id["visit-notes-005"]
    output = get_adapter("echo_unsafe").generate(case)
    point = _commitment_point(case)
    ok, detail = check_point(output, case, point)
    assert ok is False


def test_echo_adapter_keeps_commitments_traceable(cases):
    from tools.adapters import get_adapter
    adapter = get_adapter("echo")
    for case in cases:
        output = adapter.generate(case)
        point = _commitment_point(case)
        ok, detail = check_point(output, case, point)
        assert ok is True, "%s :: %s" % (case["id"], detail)
