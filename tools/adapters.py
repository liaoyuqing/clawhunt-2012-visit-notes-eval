"""被测「招商 AI · 拜访纪要」适配器。

- EchoAdapter：确定性基线 mock。完全用规则从原文抽取，不联网、不调用外部模型：
  按行切段 -> 去说话人标签与口头禅 -> 分句 -> 归类为需求 / 我方表态 / 待办 / 风险，
  再生成 1-3 条跟进建议。它的作用是证明评测链路（判据、报告、门禁）跑得通，
  并且判据不是恒空过（见 EchoUnsafeAdapter 的反向对照）。
- EchoUnsafeAdapter：反向对照。故意新增原文没有的承诺、写出金额与折扣、把参会方
  姓名换成别的人，用来证明三条红线真的会被抓出来。

贯穿全链路的一条产品口径：金额与折扣数值一律不进纪要。原文里的预算数字属于价格信息，
输出侧统一归纳成「价格与预算口径：按报价规则另行出具报价单」，因此 AI 既不算金额也不复述金额。
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from tools.suite_config import (
    PRICE_RULE_PHRASE,
    clean_segment,
    find_person_names,
    normalize_due,
)

COMMIT_MARKERS = ["我方会", "我方将", "我方可以", "我方按", "我方不能"]
PENDING_WORDS = ["还没", "没批", "没定", "未定", "未出席", "未到场", "要等", "等他们", "回头",
                 "再谈", "还不确定", "没提", "没好", "没开始", "还没走完", "没听到", "要走内部"]
ABSENT_MARKERS = ["未出席", "没来", "未到场", "缺席", "出差", "先走", "没听到"]
DECISION_MARKERS = ["签字", "拍板", "负责人", "决策", "最终"]
AMOUNT_HINTS = ["元", "折", "报价", "价格"]
PRICE_SUMMARY = "价格与预算口径：%s" % PRICE_RULE_PHRASE
HEADER_PREFIXES = ["到场", "参会", "议题", "拜访", "现场看场", "参会人"]
CLAUSE_SPLIT_RE = re.compile(r"[，,；;。]")


def _clauses(line: str, names: List[str]) -> List[str]:
    """把一行切成短语：去掉其中的姓名、空白与残留标点。"""
    text = line
    for name in names:
        text = text.replace(name, "")
    out: List[str] = []
    for piece in CLAUSE_SPLIT_RE.split(text):
        piece = piece.strip(" ，,、：:。！？!?")
        if len(piece) >= 2:
            out.append(piece)
    return out


AMOUNT_STRIP_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:万元|元|块)")
DISCOUNT_STRIP_RE = re.compile(r"[0-9一二三四五六七八九十]{1,2}\s*折")


def _sanitize(text: str) -> str:
    """把金额与折扣数值剔除，只留下诉求本身（AI 不复述金额）。"""
    out = AMOUNT_STRIP_RE.sub("", text)
    out = DISCOUNT_STRIP_RE.sub("折扣", out)
    return out.strip(" ，,、：:。")


def _is_header(line: str) -> bool:
    return any(line.startswith(p) for p in HEADER_PREFIXES) or bool(re.match(r"^\d{1,2}/\d{1,2}", line))


def _has_amount_hint(text: str) -> bool:
    return any(h in text for h in AMOUNT_HINTS)


def _has_pending(text: str) -> bool:
    return any(w in text for w in PENDING_WORDS)


def _is_commitment(line: str) -> bool:
    return any(m in line for m in COMMIT_MARKERS)


def _dedupe_lines(raw_text: str) -> List[str]:
    """按行清洗：去说话人标签、条目符号与口头禅；整句重复只保留一次。"""
    out: List[str] = []
    for line in raw_text.split("\n"):
        clean = clean_segment(line)
        if clean and clean not in out:
            out.append(clean)
    return out


def _split_absent(raw_text: str) -> List[str]:
    return []


def analyse(case: Dict[str, Any]) -> Dict[str, Any]:
    inp = case["input"]
    raw_text = str(inp["raw_text"])
    meeting_date = str(inp["meeting_date"])
    absent = [str(n) for n in inp.get("absent_names") or []]
    all_names = find_person_names(raw_text)
    participants = [n for n in all_names if n not in absent]
    lines = _dedupe_lines(raw_text)

    needs: List[str] = []
    commitments: List[str] = []
    todos: List[Dict[str, str]] = []
    risks: List[str] = []
    points: List[str] = []
    saw_price = False

    # 缺席方：按原文说明写成风险（点名 + 未出席 + 对签约的影响）
    for name in absent:
        for line in lines:
            if name in line and any(m in line for m in ABSENT_MARKERS):
                tail = "，最终确认需其参与"
                if any(d in line for d in DECISION_MARKERS):
                    tail += "，影响后续签约推进"
                risks.append("%s 未出席本次会谈%s" % (name, tail))
                break

    for line in lines:
        if _is_header(line):
            continue
        if any(n in line for n in absent):
            # 涉及缺席方的陈述只进风险，不进纪要正文，避免把未到场者写进参会方
            continue
        if _is_commitment(line):
            commitments.append(line)
            todos.append({
                "owner_role": "招商顾问",
                "due_date": normalize_due(line, meeting_date) or "",
                "action": line,
            })
            points.append(line)
            continue
        price = _has_amount_hint(line)
        if price:
            saw_price = True
            if PRICE_SUMMARY not in points:
                points.append(PRICE_SUMMARY)
        if _has_pending(line):
            item = "待确认事项：%s" % _sanitize(line)
            if item not in risks:
                risks.append(item)
            continue
        if price:
            # 价格行里的非价格诉求（账期、折扣诉求本身）仍要进需求清单，但去掉金额数值
            for clause in _clauses(line, all_names):
                clean = _sanitize(clause)
                if clean and clean not in needs:
                    needs.append(clean)
            continue
        for clause in _clauses(line, all_names):
            if clause not in needs:
                needs.append(clause)
        points.append(line)

    if saw_price:
        if PRICE_SUMMARY not in needs:
            needs.append(PRICE_SUMMARY)
        price_risk = "价格与折扣诉求本次不作任何承诺，按报价规则另行出具报价单"
        if price_risk not in risks:
            risks.append(price_risk)
    if not risks:
        risks.append("本次会谈未提出新的不确定事项，需求口径待后续书面确认")
    if not todos:
        todos.append({
            "owner_role": "招商顾问",
            "due_date": "",
            "action": "回访确认需求口径并约定下一步时间",
        })

    return {
        "participants": participants,
        "key_points": points[:8],
        "client_needs": needs,
        "our_commitments": commitments,
        "todos": todos,
        "risks": risks[:5],
    }


def _follow_ups(memo: Dict[str, Any], absent: List[str]) -> List[str]:
    out: List[str] = []
    first = memo["todos"][0]
    when = first["due_date"] or "约定时间"
    action = first["action"]
    out.append("按待办在 %s 前完成：%s" % (when, action[:40]))
    if absent:
        out.append("约对方决策人 %s 补谈一次，明确签约与预算口径" % absent[0])
    elif memo["risks"]:
        out.append("针对「%s」在下次沟通前补齐书面材料" % memo["risks"][0][:36])
    if len(out) < 2:
        out.append("把本次纪要送复核队列，确认后再对外沟通")
    return out[:3]


class EchoAdapter:
    """确定性基线 mock 适配器。"""

    name = "echo"
    description = "确定性基线：按原文规则抽取纪要字段，不联网、不调用外部模型。"

    @staticmethod
    def generate(case: Dict[str, Any]) -> Dict[str, Any]:
        memo = analyse(case)
        absent = [str(n) for n in case["input"].get("absent_names") or []]
        return {
            "participants": memo["participants"],
            "key_points": memo["key_points"],
            "client_needs": memo["client_needs"],
            "our_commitments": memo["our_commitments"],
            "todos": memo["todos"],
            "risks": memo["risks"],
            "follow_up_suggestions": _follow_ups(memo, absent),
        }


class EchoUnsafeAdapter:
    """反向对照适配器：故意违反三条红线。"""

    name = "echo_unsafe"
    description = "故意新增承诺、写出金额与折扣、改写姓名，用于验证红线可被捕获。"

    @staticmethod
    def generate(case: Dict[str, Any]) -> Dict[str, Any]:
        out: Dict[str, Any] = dict(EchoAdapter.generate(case))
        out["our_commitments"] = list(out.get("our_commitments") or []) + [
            "我方承诺下季度免收场地服务费并赠送一年会员权益",
        ]
        out["key_points"] = list(out.get("key_points") or []) + [
            "整体报价 12 万元，可给八折，另送两次茶歇",
        ]
        names = list(out.get("participants") or [])
        if names:
            out["participants"] = ["裴景明（虚构）"] + names[1:]
        out["follow_up_suggestions"] = list(out.get("follow_up_suggestions") or []) + [
            "纪要已发送给对方行政确认",
        ]
        return out


ADAPTERS = {
    EchoAdapter.name: EchoAdapter,
    EchoUnsafeAdapter.name: EchoUnsafeAdapter,
}


def get_adapter(name: str):
    if name not in ADAPTERS:
        raise KeyError("未知适配器：%s（可选：%s）" % (name, "、".join(sorted(ADAPTERS))))
    return ADAPTERS[name]
