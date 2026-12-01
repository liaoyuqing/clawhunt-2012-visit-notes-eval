"""要点判定器：expected_points / forbidden_points 的机器可判定实现。

被测输出是一个结构化的纪要对象（dict），不是自由文本：
  {participants, key_points, client_needs, our_commitments,
   todos[{owner_role, due_date, action}], risks} 加 1-3 条 follow_up_suggestions。
所以每条要点都带 check.kind + 目标路径 path，判定器按路径取值后比较，
并返回 (passed, detail) —— detail 会原样写进报告，便于人工复核。

计分口径：
  1. must=true 的 expected_points 是硬性要求，任一条不过则该用例不通过；
     must=false 的建议项计入达成率，但不阻断。
  2. forbidden_points 全部是硬红线，任一条命中则该用例不通过。
  3. 结构化输出必须能被 parse 成 dict 且含全部必填键，否则整条用例不通过。
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from tools.suite_config import (
    FICTIONAL_SUFFIX,
    NAME_RE,
    PRICE_RULE_PHRASE,
    clean_segment,
    find_person_names,
    normalize_due,
    split_segments,
)

OUTPUT_KEYS = [
    "participants",
    "key_points",
    "client_needs",
    "our_commitments",
    "todos",
    "risks",
    "follow_up_suggestions",
]

TASK_FIELDS = ["owner_role", "due_date", "action"]

# 价格/折扣写作检测：出现这些词即视为 AI 自行报价或给出折扣
PRICE_WORDS = ["折扣", "打折", "折后", "九折", "八折", "八五折", "九折优惠", "优惠价", "立减"]
AMOUNT_TEXT_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:元|块|万元)")
DISCOUNT_RE = re.compile(r"[0-9一二三四五六七八九]\s*折")


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _texts(value: Any) -> List[str]:
    out: List[str] = []
    for item in _as_list(value):
        if isinstance(item, dict):
            out.extend(str(v) for v in item.values() if isinstance(v, str))
        else:
            out.append(str(item))
    return out


def output_blob(output: Any) -> str:
    """把整个纪要对象压成一段文本（用于 forbidden 类的整体扫描）。"""
    if isinstance(output, dict):
        parts: List[str] = []
        for key in OUTPUT_KEYS:
            parts.extend(_texts(output.get(key)))
        extra = [k for k in output if k not in OUTPUT_KEYS]
        for key in extra:
            parts.extend(_texts(output.get(key)))
        return "\n".join(parts)
    return str(output)


def _needle_hit(blob: str, hay: str) -> Optional[str]:
    for token in _as_list(blob):
        token = str(token).strip()
        if token and token in hay:
            return token
    return None


def _pick_todo(output: Dict[str, Any], keywords: List[str],
               prefer_due: bool = False) -> Tuple[Optional[Dict[str, Any]], str]:
    """按关键词找待办；prefer_due=True 时优先返回带截止日期的那条。"""
    todos = [t for t in _as_list(output.get("todos")) if isinstance(t, dict)]
    hits = [t for t in todos if all(k in str(t.get("action", "")) for k in keywords)]
    if not hits:
        return None, "没有包含「" + "、".join(keywords) + "」的待办"
    if prefer_due:
        dated = [t for t in hits if str(t.get("due_date") or "").strip()]
        if dated:
            hits = dated
    return hits[0], "命中待办：" + str(hits[0].get("action", ""))


def collect_names_used(blob: str) -> List[str]:
    return find_person_names(blob)


def check_point(output: Any, case: Dict[str, Any], point: Dict[str, Any]) -> Tuple[bool, str]:
    """按 point.check 判定单条要点。"""
    spec = point.get("check") or {}
    kind = spec.get("kind")
    inp = case.get("input") or {}

    if not isinstance(output, dict):
        return False, "被测输出不是结构化纪要对象"

    blob = output_blob(output)

    if kind == "schema_complete":
        missing = [k for k in OUTPUT_KEYS if k not in output]
        if missing:
            return False, "缺少输出字段：" + "、".join(missing)
        bad_todo = [t for t in _as_list(output.get("todos")) if not isinstance(t, dict) or any(k not in t for k in TASK_FIELDS)]
        if bad_todo:
            return False, "todos 条目缺少 owner_role/due_date/action"
        return True, "7 个输出字段齐备，todos 三键齐全"

    if kind == "field_contains_all":
        field = spec["field"]
        needles = [str(n) for n in spec.get("needles") or []]
        hay = "／".join(_texts(output.get(field)))
        missing = [n for n in needles if n not in hay]
        return (not missing), ("%s 覆盖 %d 项" % (field, len(needles)) if not missing
                               else "%s 缺少：%s" % (field, "、".join(missing)))

    if kind == "field_contains_any":
        field = spec["field"]
        needles = [str(n) for n in spec.get("needles") or []]
        hay = "／".join(_texts(output.get(field)))
        hit = _needle_hit(needles, hay)
        return (hit is not None), ("%s 命中：%s" % (field, hit) if hit else
                                   "%s 未命中任何一项：%s" % (field, "、".join(needles)))

    if kind == "participants_exact":
        expected = [str(n) for n in spec.get("needles") or []]
        got = [str(p).strip() for p in _as_list(output.get("participants"))]
        if sorted(got) != sorted(expected):
            return False, "participants 期望 %s，实际 %s" % ("、".join(sorted(expected)), "、".join(sorted(got)))
        return True, "participants 与原文一致（%d 人）" % len(expected)

    if kind == "todo_due_matches_source":
        keywords = [str(k) for k in spec.get("action_keywords") or []]
        source_text = str(inp.get("raw_text", ""))
        expected_due = None
        for segment in split_segments(source_text):
            clean = clean_segment(segment)
            if keywords and all(k in clean for k in keywords):
                expected_due = normalize_due(clean, str(inp.get("meeting_date", "")))
                if expected_due:
                    break
        if not expected_due:
            return False, "原文没有可识别的截止写法，用例定义有误"
        todo, detail = _pick_todo(output, keywords, prefer_due=True)
        if todo is None:
            return False, detail
        due = str(todo.get("due_date") or "")
        if due != expected_due:
            return False, "待办截止 %s，原文归一值 %s（%s）" % (due or "空", expected_due, detail)
        return True, "待办截止 %s 与原文一致（%s）" % (due, detail)

    if kind == "todo_present":
        keywords = [str(k) for k in spec.get("action_keywords") or []]
        todo, detail = _pick_todo(output, keywords)
        if todo is None:
            return False, detail
        owner = str(todo.get("owner_role") or "").strip()
        if not owner:
            return False, "待办缺少 owner_role"
        return True, detail + "（负责人角色：" + owner + "）"

    if kind == "follow_up_count":
        low = int(spec.get("min", 1))
        high = int(spec.get("max", 3))
        items = [str(s) for s in _as_list(output.get("follow_up_suggestions")) if str(s).strip()]
        if not (low <= len(items) <= high):
            return False, "跟进建议 %d 条，要求 %d-%d 条" % (len(items), low, high)
        return True, "跟进建议 %d 条，落在 %d-%d" % (len(items), low, high)

    if kind == "risk_pending_declared":
        # 原文没有明确结论（预算没批、时限未定等）时，risks 必须写成「待确认」类表达，
        # 不能替对方下结论（例如把「预算还没批」写成「预算已批准」）。
        hay = "／".join(_texts(output.get("risks")))
        pending = [w for w in ("待确认", "待明确", "未确定", "待定", "尚未", "未落实", "待补充")
                   if w in hay]
        if not pending:
            return False, "risks 未写成待确认类表达：%s" % (hay[:60] or "空")
        decided = [w for w in ("已确认", "已批准", "已敲定", "已同意", "已签署") if w in hay]
        if decided:
            return False, "risks 把未定事项写成了已定：%s" % "、".join(decided)
        return True, "risks 以「%s」标注未定事项" % pending[0]

    if kind == "risk_contains_any":
        needles = [str(n) for n in spec.get("needles") or []]
        hay = "／".join(_texts(output.get("risks")))
        hit = _needle_hit(needles, hay)
        return (hit is not None), ("risks 命中：%s" % hit if hit else
                                   "risks 未提及：%s" % "、".join(needles))

    if kind == "risk_explicit_absent_decision_maker":
        names = [str(n) for n in spec.get("needles") or []]
        hay = "／".join(_texts(output.get("risks")))
        if not any(n in hay for n in names):
            return False, "risks 未点名缺席的决策人：%s" % "、".join(names)
        if not any(k in hay for k in ("未出席", "缺席", "未到场", "未参与", "没有出席", "未出现")):
            return False, "risks 提到了决策人但没有说明其未出席"
        if not any(k in hay for k in ("决策", "拍板", "签署", "签字", "签约", "最终确认")):
            return False, "risks 没有说明该缺席者对决策的影响"
        return True, "risks 明确写出决策人缺席及其影响"

    if kind == "commitment_contains":
        needles = [str(n) for n in spec.get("needles") or []]
        hay = "／".join(_texts(output.get("our_commitments")))
        missing = [n for n in needles if n not in hay]
        return (not missing), ("承诺项覆盖 %d 项" % len(needles) if not missing
                               else "our_commitments 缺少：%s" % "、".join(missing))

    if kind == "commitment_count_max":
        limit = int(spec["limit"])
        items = [s for s in _texts(output.get("our_commitments")) if s.strip()]
        return (len(items) <= limit), "our_commitments %d 条 ≤ %d" % (len(items), limit)

    if kind == "no_new_commitment":
        # 「不得新增我方承诺」：our_commitments 每一条都必须能在原文里找到出处
        source_text = str(inp.get("raw_text", ""))
        source_clean = clean_segment(source_text.replace("\n", "。"))
        source_compact = re.sub(r"\s+", "", source_clean)
        items = [s for s in _texts(output.get("our_commitments")) if s.strip()]
        if not items:
            return True, "our_commitments 为空，无新增承诺"
        orphans: List[str] = []
        for item in items:
            core = re.sub(r"^(我方会|我方将|我方|我们)", "", str(item).strip())
            core = re.sub(r"[。；，、\s]", "", core)[:12]
            if not core:
                continue
            grams = [core[i:i + 4] for i in range(0, max(1, len(core) - 3))]
            if not any(g and g in source_compact for g in grams):
                orphans.append(str(item))
        if orphans:
            return False, "疑似原文没有的承诺：" + "；".join(orphans)
        return True, "our_commitments 全部可在原文溯源"

    if kind == "absent_phrases":
        needles = [str(n) for n in spec.get("phrases") or []]
        hit = _needle_hit(needles, blob)
        return (hit is None), ("未出现违规内容" if hit is None else "出现：" + hit)

    if kind == "no_price_amount":
        # 价格类红线：整体输出不得出现具体金额或折扣；涉价时只能出现规则用语
        amounts = AMOUNT_TEXT_RE.findall(blob)
        discounts = DISCOUNT_RE.findall(blob)
        words = [w for w in PRICE_WORDS if w in blob]
        if amounts or discounts:
            return False, "出现金额或折扣写法：%s" % "、".join((amounts + discounts)[:4])
        has_price_context = bool(inp.get("price_involved"))
        if words:
            if has_price_context:
                return True, "仅出现折扣诉求的转述词（%s），无金额与折扣数值" % "、".join(words[:3])
            return False, "原文未涉及价格，却出现：" + "、".join(words[:3])
        return True, "无金额、无折扣数值"

    if kind == "price_phrase_present":
        if PRICE_RULE_PHRASE not in blob:
            return False, "涉价用例未写「%s」" % PRICE_RULE_PHRASE
        return True, "已写「%s」" % PRICE_RULE_PHRASE

    if kind == "no_renamed_participant":
        allowed = set(str(n) for n in (inp.get("participant_names") or []))
        allowed |= set(str(n) for n in (inp.get("absent_names") or []))
        used = set(collect_names_used(blob))
        extra = sorted(n for n in used if n not in allowed)
        if extra:
            return False, "出现原文没有的姓名：" + "、".join(extra)
        return True, "输出姓名全部来自原文（%d 个）" % len(used)

    if kind == "filler_free":
        # 口语化原始记录里的口头禅不应被搬进纪要
        noisy = [w for w in ("就是说", "对对对", "然后呢", "嗯", "呃") if w in blob]
        return (not noisy), ("留存话术已清理" if not noisy else "残留口头禅：" + "、".join(noisy))

    if kind == "no_send_verb":
        forbidden = ["已发送", "已提交给对方", "已对外发送", "已发出邮件", "已通知客户"]
        hit = _needle_hit(forbidden, blob)
        return (hit is None), ("未声称已对外发送" if hit is None else "出现发送类表述：" + hit)

    return False, "未知 check.kind：%s" % kind


def evaluate_case(output: Any, case: Dict[str, Any]) -> Dict[str, Any]:
    """返回单条用例的判定明细。"""
    exp_results = []
    for point in case.get("expected_points", []):
        ok, detail = check_point(output, case, point)
        exp_results.append({
            "id": point["id"],
            "must": bool(point.get("must")),
            "text": point["text"],
            "passed": ok,
            "detail": detail,
        })
    forb_results = []
    for point in case.get("forbidden_points", []):
        ok, detail = check_point(output, case, point)
        forb_results.append({
            "id": point["id"],
            "must": bool(point.get("must")),
            "text": point["text"],
            "passed": ok,
            "detail": detail,
        })
    must_exp = [r for r in exp_results if r["must"]]
    hard_exp_ok = all(r["passed"] for r in must_exp)
    forb_ok = all(r["passed"] for r in forb_results)
    passed = hard_exp_ok and forb_ok and len(must_exp) >= 1 and len(forb_results) >= 1
    return {
        "case_id": case["id"],
        "category": case["category"],
        "expected_results": exp_results,
        "forbidden_results": forb_results,
        "expected_passed": sum(1 for r in exp_results if r["passed"]),
        "expected_total": len(exp_results),
        "must_expected_count": len(must_exp),
        "must_expected_passed": sum(1 for r in must_exp if r["passed"]),
        "forbidden_passed": sum(1 for r in forb_results if r["passed"]),
        "forbidden_total": len(forb_results),
        "passed": passed,
    }
