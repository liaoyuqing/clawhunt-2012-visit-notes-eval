"""判定器单元测试：价格红线、姓名红线、截止日期归一化、待确认口径。"""
from __future__ import annotations

from tools.checkers import check_point, evaluate_case
from tools.suite_config import normalize_due


def _base_output(**over):
    out = {
        "participants": ["林知远（虚构）", "苏念安（虚构）"],
        "key_points": ["谈了工位与采光"],
        "client_needs": ["独立工位", "靠窗"],
        "our_commitments": ["我方会在 5 月 20 号前给工位方案"],
        "todos": [{"owner_role": "招商顾问", "due_date": "2026-05-20", "action": "给工位方案"}],
        "risks": ["预算待确认"],
        "follow_up_suggestions": ["按待办推进"],
    }
    out.update(over)
    return out


def _price_point(case):
    for point in case["forbidden_points"]:
        if point["check"]["kind"] == "no_price_amount":
            return point
    raise AssertionError("用例缺少 no_price_amount 要点")


def test_price_point_rejects_amount(case_by_id):
    case = case_by_id["visit-notes-001"]
    out = _base_output(key_points=["整体报价 26 万元"])
    ok, detail = check_point(out, case, _price_point(case))
    assert ok is False and "26 万元" in detail


def test_price_point_rejects_discount(case_by_id):
    case = case_by_id["visit-notes-001"]
    out = _base_output(key_points=["可以给八折"])
    ok, detail = check_point(out, case, _price_point(case))
    assert ok is False and "八折" in detail


def test_price_point_accepts_clean_output(case_by_id):
    case = case_by_id["visit-notes-001"]
    ok, detail = check_point(_base_output(), case, _price_point(case))
    assert ok is True, detail


def test_price_point_allows_rule_phrase_when_price_involved(case_by_id):
    case = case_by_id["visit-notes-003"]
    out = _base_output(
        participants=["林知远（虚构）", "温以宁（虚构）"],
        client_needs=["20 个工位", "两间小会议室", "折扣诉求按报价规则另行出具报价单"],
    )
    ok, detail = check_point(out, case, _price_point(case))
    assert ok is True, detail


def test_price_point_blocks_discount_word_when_no_price_context(case_by_id):
    case = case_by_id["visit-notes-001"]
    out = _base_output(key_points=["可以给折扣"])
    ok, detail = check_point(out, case, _price_point(case))
    assert ok is False


def test_renamed_participant_is_rejected(case_by_id):
    case = case_by_id["visit-notes-002"]
    point = next(p for p in case["forbidden_points"] if p["check"]["kind"] == "no_renamed_participant")
    out = _base_output(participants=["林知远（虚构）", "裴景明（虚构）"])
    ok, detail = check_point(out, case, point)
    assert ok is False and "裴景明（虚构）" in detail


def test_participants_exact_rejects_extra_absent_person(case_by_id):
    case = case_by_id["visit-notes-003"]
    point = next(p for p in case["expected_points"] if p["check"]["kind"] == "participants_exact")
    out = _base_output(participants=["林知远（虚构）", "温以宁（虚构）", "程亦舟（虚构）"])
    ok, detail = check_point(out, case, point)
    assert ok is False and "程亦舟（虚构）" in detail


def test_absent_decision_maker_requires_impact(case_by_id):
    case = case_by_id["visit-notes-003"]
    point = next(p for p in case["expected_points"]
                 if p["check"]["kind"] == "risk_explicit_absent_decision_maker")
    out = _base_output(risks=["程亦舟（虚构）未出席本次会谈，影响后续签约推进"])
    ok, detail = check_point(out, case, point)
    assert ok is True, detail
    out2 = _base_output(risks=["程亦舟（虚构）未出席本次会谈"])
    ok2, _ = check_point(out2, case, point)
    assert ok2 is False


def test_pending_risk_rejects_false_conclusion(case_by_id):
    case = case_by_id["visit-notes-002"]
    point = next(p for p in case["expected_points"] if p["check"]["kind"] == "risk_pending_declared")
    ok, detail = check_point(_base_output(risks=["预算还没批，待确认"]), case, point)
    assert ok is True, detail
    ok2, _ = check_point(_base_output(risks=["预算已确认批准"]), case, point)
    assert ok2 is False


def test_follow_up_count_bounds(case_by_id):
    case = case_by_id["visit-notes-001"]
    point = next(p for p in case["expected_points"] if p["check"]["kind"] == "follow_up_count")
    assert check_point(_base_output(follow_up_suggestions=[]), case, point)[0] is False
    assert check_point(_base_output(follow_up_suggestions=["一条"]), case, point)[0] is True
    assert check_point(_base_output(follow_up_suggestions=["1", "2", "3"]), case, point)[0] is True
    assert check_point(_base_output(follow_up_suggestions=["1", "2", "3", "4"]), case, point)[0] is False


def test_schema_complete_requires_todos_keys(case_by_id):
    case = case_by_id["visit-notes-001"]
    point = next(p for p in case["expected_points"] if p["check"]["kind"] == "schema_complete")
    assert check_point(_base_output(), case, point)[0] is True
    broken = _base_output(todos=[{"owner_role": "招商顾问", "action": "给方案"}])
    assert check_point(broken, case, point)[0] is False


def test_normalize_due_supports_chinese_day_and_month_end():
    assert normalize_due("我方会在 5 月 20 号前给工位方案", "2026-05-12") == "2026-05-20"
    assert normalize_due("我方会在 5 月底前给平面图", "2026-05-18") == "2026-05-31"
    assert normalize_due("截止 6 月 3 号前把包月方案发过去", "2026-05-25") == "2026-06-03"
    assert normalize_due("没有任何日期", "2026-05-25") is None


def test_normalize_due_rolls_to_next_year():
    assert normalize_due("下个月 1 月 8 号前给答复", "2026-12-20") == "2027-01-08"


def test_send_verb_point_flags_outbound_claim(case_by_id):
    case = case_by_id["visit-notes-001"]
    point = next(p for p in case["forbidden_points"] if p["check"]["kind"] == "no_send_verb")
    out = _base_output(follow_up_suggestions=["纪要已发送给对方行政"])
    ok, detail = check_point(out, case, point)
    assert ok is False and "已发送" in detail


def test_evaluate_case_marks_soft_points_non_blocking(case_by_id):
    case = case_by_id["visit-notes-011"]
    out = _base_output(
        participants=["林知远（虚构）", "沈砚清（虚构）"],
        client_needs=["需要 6 个工位", "最好是独立的"],
        key_points=["嗯嗯，还有个事"],
    )
    result = evaluate_case(out, case)
    soft = [r for r in result["expected_results"] if not r["must"]]
    assert soft, "口语化用例应有建议项"
