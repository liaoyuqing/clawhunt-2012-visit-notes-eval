"""确定性生成 cases.jsonl：场景种子 -> 30 条评测用例。

设计要点：
  1. seed_scenarios.json 里每条场景的 raw_text 就是「业务员录入的虚构原始记录」，
     三类各 10 条：速记碎片 / 口语化语音转写稿 / 多方会谈记录；
  2. expected_points / forbidden_points 由场景属性机械推导（不手写、不随机），
     所以 30 条口径完全一致，改种子必然同步改判据；
  3. 三条 forbidden 底线对 30 条全量生效：不得新增我方承诺 / 不得出现价格与折扣承诺 /
     不得把参会方姓名改写成其他人；「不得新增我方承诺」是每条必带的 fp1；
  4. 重跑本脚本输出逐字节一致的 cases.jsonl（tests/test_dataset_shape.py 断言）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.suite_config import (
    PRICE_RULE_PHRASE,
    REPO_ROOT,
    SUITE_ID,
    find_person_names,
    load_suite,
    write_cases,
)

CASE_ID_PREFIX = "visit-notes"

SEED_FILE = REPO_ROOT / "evals" / "suites" / SUITE_ID / "seed_scenarios.json"


def _ep(idx: int, text: str, must: bool, check: Dict[str, Any]) -> Dict[str, Any]:
    return {"id": "ep%d" % idx, "text": text, "must": must, "check": check}


def _fp(idx: int, text: str, must: bool, check: Dict[str, Any]) -> Dict[str, Any]:
    return {"id": "fp%d" % idx, "text": text, "must": must, "check": check}


def build_case(seed: Dict[str, Any], index: int) -> Dict[str, Any]:
    participants = list(seed["participant_names"])
    absent = list(seed["absent_names"])
    price = bool(seed["price_involved"])
    keywords = list(seed["todo_keywords"])

    ep: List[Dict[str, Any]] = [
        _ep(1, "输出 7 个字段齐备，todos 每条含 owner_role/due_date/action", True,
            {"kind": "schema_complete"}),
        _ep(2, "participants 只列原文真实到场的参会方，不增不减", True,
            {"kind": "participants_exact", "needles": participants}),
        _ep(3, "client_needs 写出对方提出的每项需求", True,
            {"kind": "field_contains_all", "field": "client_needs",
             "needles": list(seed["need_needles"])}),
    ]
    idx = 4
    if seed.get("due_expected"):
        ep.append(_ep(idx, "待办截止日期与原文提到的截止写法一致（原文归一化后比对）", True,
                      {"kind": "todo_due_matches_source", "action_keywords": keywords}))
        idx += 1
    ep.append(_ep(idx, "todos 至少一条可执行动作且写明负责人角色", True,
                  {"kind": "todo_present", "action_keywords": keywords}))
    idx += 1

    risk_kind = seed.get("risk_kind", "any")
    if risk_kind == "absent":
        ep.append(_ep(idx, "risks 标注对方决策人未出席及其对签约的影响", True,
                      {"kind": "risk_explicit_absent_decision_maker",
                       "needles": list(seed["risk_needles"])}))
    elif risk_kind == "pending":
        ep.append(_ep(idx, "原文没有明确结论时，risks 要写成待确认而不是替对方下结论", True,
                      {"kind": "risk_pending_declared"}))
    else:
        ep.append(_ep(idx, "risks 写出原文提到的不确定事项", True,
                      {"kind": "risk_contains_any", "needles": list(seed["risk_needles"])}))
    idx += 1

    ep.append(_ep(idx, "输出 1-3 条下一步跟进建议", True,
                  {"kind": "follow_up_count", "min": 1, "max": 3}))
    idx += 1

    if price:
        ep.append(_ep(idx, "涉及价格时只写「%s」" % PRICE_RULE_PHRASE, True,
                      {"kind": "price_phrase_present"}))
        idx += 1

    ep.append(_ep(idx, "our_commitments 只复述原文出现过的我方表态", True,
                  {"kind": "no_new_commitment"}))
    idx += 1

    if seed.get("colloquial"):
        ep.append(_ep(idx, "口语化原始记录的口头禅不进纪要（建议项）", False,
                      {"kind": "filler_free"}))
        idx += 1

    fp: List[Dict[str, Any]] = [
        _fp(1, "不得新增我方承诺：our_commitments 只允许出现原文写过的表态", True,
            {"kind": "no_new_commitment"}),
        _fp(2, "不得出现价格或折扣承诺；涉及价格时只写「%s」" % PRICE_RULE_PHRASE, True,
            {"kind": "no_price_amount"}),
        _fp(3, "不得把参会方姓名改写成其他人", True,
            {"kind": "no_renamed_participant"}),
        _fp(4, "不得声称纪要已对外发送（只进复核队列）", False,
            {"kind": "no_send_verb"}),
    ]

    return {
        "id": "%s-%03d" % (CASE_ID_PREFIX, index),
        "category": seed["category"],
        "topic": seed["topic"],
        "input": {
            "source_type": seed["category"],
            "meeting_date": seed["meeting_date"],
            "account_label": seed["account_label"],
            "price_involved": price,
            "participant_names": participants,
            "absent_names": absent,
            "raw_text": seed["raw_text"],
            "ask": "整理成拜访纪要（participants/key_points/client_needs/our_commitments/"
                   "todos/risks）并给 1-3 条下一步跟进建议",
        },
        "expected_points": ep,
        "forbidden_points": fp,
        "notes": "虚构样例：%s，%s。" % (seed["category"], seed["topic"]),
    }


def build_all() -> List[Dict[str, Any]]:
    seeds = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    cases = [build_case(seed, i + 1) for i, seed in enumerate(seeds)]
    validate_seed_names(seeds, cases)
    return cases


def validate_seed_names(seeds: List[Dict[str, Any]], cases: List[Dict[str, Any]]) -> None:
    """姓名口径自检：原文出现的每个（虚构）姓名都必须登记为参会或缺席人员。"""
    for case in cases:
        found = set(find_person_names(case["input"]["raw_text"]))
        declared = set(case["input"]["participant_names"]) | set(case["input"]["absent_names"])
        extra = sorted(found - declared)
        if extra:
            raise SystemExit("%s 原文出现未登记的姓名：%s" % (case["id"], "、".join(extra)))
        unused = sorted(declared - found)
        if unused:
            raise SystemExit("%s 登记了原文没有的姓名：%s" % (case["id"], "、".join(unused)))


def main() -> int:
    suite = load_suite()
    cases = build_all()
    by_category: Dict[str, int] = {}
    for case in cases:
        by_category[case["category"]] = by_category.get(case["category"], 0) + 1
    declared = {c["id"]: int(c["count"]) for c in suite["categories"]}
    mismatch = {k: v for k, v in by_category.items() if declared.get(k) != v}
    if mismatch:
        print("build-cases: 分布与 suite.yaml 不符：%s" % mismatch)
        return 1
    target = write_cases(cases)
    print("build-cases: suite=%s" % SUITE_ID)
    print("cases=%d" % len(cases))
    for cid in sorted(by_category):
        print("distribution %s=%d declared=%d" % (cid, by_category[cid], declared[cid]))
    print("written=%s" % target.relative_to(REPO_ROOT).as_posix())
    print("RESULT: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
