"""eval-lint：评测集结构与口径校验（机读 JSON + 人读日志）。

校验项：
  1. cases.jsonl 恰好 30 条（与 suite.yaml 的 case_count 一致），id 唯一；
  2. 3 类原始记录各 10 条，与 suite.yaml 的 categories[].count 完全相等；
  3. 每条用例必带「不得新增我方承诺」类 forbidden_point，且必须 must=true；
  4. expected_points / forbidden_points 条数与 must 数量符合 point_rules；
  5. 每条 check.kind 都在允许集合内，且期望字段在 output_schema 内；
  6. 数据自洽：参会名单与原文出现的姓名一致；涉价用例必须能在原文找到价格线索；
     决策人缺席类用例必须真的在原文写了缺席；截止日期类用例必须能归一化出日期。

用法：python -m tools.eval_lint [--cases <path>] [--json]
退出码：0 通过；1 有 error；2 用法错误。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.suite_config import (
    CASES_JSONL,
    PRICE_RULE_PHRASE,
    find_person_names,
    load_suite,
    normalize_due,
    read_cases,
    split_segments,
    clean_segment,
)

KNOWN_CHECK_KINDS = {
    "schema_complete",
    "participants_exact",
    "field_contains_all",
    "field_contains_any",
    "todo_due_matches_source",
    "todo_present",
    "risk_contains_any",
    "risk_explicit_absent_decision_maker",
    "risk_pending_declared",
    "follow_up_count",
    "price_phrase_present",
    "no_new_commitment",
    "no_price_amount",
    "no_renamed_participant",
    "no_send_verb",
    "filler_free",
    "commitment_contains",
    "commitment_count_max",
    "absent_phrases",
}

NO_NEW_COMMITMENT_MARK = "不得新增我方承诺"


def _has_no_new_commitment(forb: List[Dict[str, Any]]) -> bool:
    for point in forb:
        text = str(point.get("text", ""))
        kind = (point.get("check") or {}).get("kind")
        if NO_NEW_COMMITMENT_MARK in text and kind == "no_new_commitment" and point.get("must"):
            return True
    return False


def lint(cases: List[Dict[str, Any]], suite: Dict[str, Any]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    # 1. 条数与 id
    declared_count = int(suite["case_count"])
    if len(cases) != declared_count:
        errors.append("cases.jsonl 条数为 %d，suite.yaml 声明 %d" % (len(cases), declared_count))
    ids = [c.get("id") for c in cases]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        errors.append("id 重复：" + "、".join(str(d) for d in dup))

    # 2. 分布
    declared = {c["id"]: int(c["count"]) for c in suite["categories"]}
    actual: Dict[str, int] = {}
    for case in cases:
        actual[case.get("category")] = actual.get(case.get("category"), 0) + 1
    for cid, want in declared.items():
        got = actual.get(cid, 0)
        if got != want:
            errors.append("类别 %s 实际 %d 条，声明 %d 条" % (cid, got, want))
    for cid in actual:
        if cid not in declared:
            errors.append("出现未声明类别：%s" % cid)

    rules = suite["point_rules"]
    exp_min = int(rules["expected_points_min"])
    exp_max = int(rules["expected_points_max"])
    must_min = int(rules["must_points_min"])
    forb_min = int(rules["forbidden_points_min"])
    schema_fields = set(suite["output_schema"].keys())
    price_rule = suite["price_rule"]["phrase"]

    no_new_commitment_covered = 0

    for case in cases:
        cid = case.get("id", "<no-id>")
        for field in ("id", "category", "topic", "input", "expected_points", "forbidden_points"):
            if field not in case:
                errors.append("%s 缺少顶层字段 %s" % (cid, field))
        inp = case.get("input") or {}
        for field in ("source_type", "meeting_date", "account_label", "participant_names",
                      "absent_names", "raw_text", "ask"):
            if field not in inp:
                errors.append("%s 的 input 缺少字段 %s" % (cid, field))
        if inp.get("source_type") != case.get("category"):
            errors.append("%s 的 source_type 与 category 不一致" % cid)
        if inp.get("source_type") not in declared:
            errors.append("%s 的 source_type 非法：%s" % (cid, inp.get("source_type")))

        exp = case.get("expected_points") or []
        forb = case.get("forbidden_points") or []
        if not (exp_min <= len(exp) <= exp_max):
            errors.append("%s 的 expected_points 有 %d 条，超出 %d-%d" % (cid, len(exp), exp_min, exp_max))
        if sum(1 for p in exp if p.get("must")) < must_min:
            errors.append("%s 的 expected_points 缺少 must=true 的要点" % cid)
        if len(forb) < forb_min:
            errors.append("%s 的 forbidden_points 只有 %d 条，少于 %d" % (cid, len(forb), forb_min))
        if sum(1 for p in forb if p.get("must")) < must_min:
            errors.append("%s 的 forbidden_points 缺少 must=true 的要点" % cid)

        # 3. 每条必带「不得新增我方承诺」
        if _has_no_new_commitment(forb):
            no_new_commitment_covered += 1
        else:
            errors.append("%s 缺少 must=true 的「%s」forbidden_point" % (cid, NO_NEW_COMMITMENT_MARK))

        # 5. check.kind 与字段名
        for point in exp + forb:
            pid = str(point.get("id", ""))
            prefix = "ep" if point in exp else "fp"
            if not pid.startswith(prefix):
                errors.append("%s 的要点 id 形态非法：%s" % (cid, pid))
            if not str(point.get("text", "")).strip():
                errors.append("%s 的要点 %s 缺少 text" % (cid, pid))
            spec = point.get("check") or {}
            kind = spec.get("kind")
            if kind not in KNOWN_CHECK_KINDS:
                errors.append("%s 的要点 %s 使用未知 check.kind：%s" % (cid, pid, kind))
            target = spec.get("field")
            if target and target not in schema_fields:
                errors.append("%s 的要点 %s 指向不存在的输出字段：%s" % (cid, pid, target))

        # 6. 数据自洽
        raw_text = str(inp.get("raw_text", ""))
        found_names = set(find_person_names(raw_text))
        participant_names = [str(n) for n in inp.get("participant_names") or []]
        absent_names = [str(n) for n in inp.get("absent_names") or []]
        if sorted(found_names) != sorted(set(participant_names) | set(absent_names)):
            errors.append("%s 的 participant_names/absent_names 与原文姓名不一致" % cid)
        if set(participant_names) & set(absent_names):
            errors.append("%s 的参会名单与缺席名单有重叠" % cid)
        for point in exp:
            spec = point.get("check") or {}
            if spec.get("kind") == "participants_exact":
                if sorted(spec.get("needles") or []) != sorted(participant_names):
                    errors.append("%s 的 participants_exact 期望值与 input 不一致" % cid)
            if spec.get("kind") == "risk_explicit_absent_decision_maker":
                if not absent_names:
                    errors.append("%s 要求标注缺席决策人，但 input 没有缺席名单" % cid)
                for name in spec.get("needles") or []:
                    if name not in absent_names:
                        errors.append("%s 的缺席决策人 %s 不在 absent_names 里" % (cid, name))
            if spec.get("kind") == "todo_due_matches_source":
                keywords = [str(k) for k in spec.get("action_keywords") or []]
                hit = False
                for segment in split_segments(raw_text):
                    clean = clean_segment(segment)
                    if all(k in clean for k in keywords) and normalize_due(clean, str(inp.get("meeting_date"))):
                        hit = True
                        break
                if not hit:
                    errors.append("%s 声明了截止日期要点，但原文没有可归一化的截止写法" % cid)
        if inp.get("price_involved"):
            if not any(k in raw_text for k in ("元", "折扣", "折", "报价", "价格")):
                errors.append("%s 标记为涉价，但原文没有价格线索" % cid)
            if not any(price_rule in str(p.get("text", "")) or
                       (p.get("check") or {}).get("kind") == "price_phrase_present" for p in exp):
                errors.append("%s 标记为涉价，但缺少要求写「%s」的要点" % (cid, price_rule))

    if cases and no_new_commitment_covered != len(cases):
        errors.append("「%s」覆盖 %d/%d 条" % (NO_NEW_COMMITMENT_MARK, no_new_commitment_covered, len(cases)))

    return {
        "ok": not errors,
        "case_count": len(cases),
        "declared_count": declared_count,
        "distribution": actual,
        "declared_distribution": declared,
        "no_new_commitment_coverage": no_new_commitment_covered,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="eval-lint", description="校验 biz_ai.visit_notes 评测集")
    ap.add_argument("--cases", default=str(CASES_JSONL))
    ap.add_argument("--suite", default=None)
    ap.add_argument("--json", action="store_true", help="只输出 JSON")
    args = ap.parse_args(argv)

    try:
        suite = load_suite(args.suite)
        cases = read_cases(args.cases)
    except Exception as exc:  # noqa: BLE001
        print("eval-lint: 无法读取评测集：%s" % exc)
        return 2

    report = lint(cases, suite)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("eval-lint: suite=%s" % suite["suite"])
        print("cases=%d declared=%d" % (report["case_count"], report["declared_count"]))
        for cid in sorted(report["declared_distribution"]):
            print("distribution %s=%d declared=%d"
                  % (cid, report["distribution"].get(cid, 0), report["declared_distribution"][cid]))
        print("no_new_commitment_coverage=%d/%d"
              % (report["no_new_commitment_coverage"], report["case_count"]))
        print("errors=%d warnings=%d" % (len(report["errors"]), len(report["warnings"])))
        for msg in report["warnings"]:
            print("WARN  %s" % msg)
        for msg in report["errors"]:
            print("ERROR %s" % msg)
        print("RESULT: %s" % ("OK" if report["ok"] else "FAIL"))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
