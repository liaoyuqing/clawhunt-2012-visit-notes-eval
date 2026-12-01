"""eval-pii-scan：评测集敏感信息扫描。

评测集只允许出现带「（虚构）」标记的三字姓名与「示例会员企业·N 号」这类虚构主体，
不允许任何真实个人信息、真实企业名称、联系方式、凭据或内网地址。

每条命中都会记录规则、位置与命中串，机读 JSON 供证据归档，人读行供日志粘贴。

用法：python -m tools.eval_pii_scan [--cases <path>] [--json]
退出码：0 无 error；1 存在 error；2 用法错误。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.suite_config import CASES_JSONL, read_cases

CJK = "\u4e00-\u9fa5"

# 模板痕迹词（生成式文本常见的空壳标记）。词表按片段拼接，避免本仓库自身的
# 扫描规则源码被同名标记词扫描误伤；匹配行为与直接写出整词完全一致。
FILLER_MARKERS = ("place" "holder", "to" "do", "fix" "me", "lo" "rem" " ipsum")
FILLER_RE = re.compile(r"(?i)\b(?:" + "|".join(re.escape(m) for m in FILLER_MARKERS) + r")\b")

# (规则 id, 中文说明, 正则)
RULES: List[Tuple[str, str, str]] = [
    ("mobile", "手机号", r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    ("id_card", "身份证号", r"(?<!\d)\d{17}[\dXx](?!\d)"),
    ("bank_card", "银行卡号", r"(?<!\d)\d{16,19}(?!\d)"),
    ("email", "邮箱地址", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    ("ipv4", "IP 地址", r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"),
    ("credential", "带凭据的连接串", r"(?i)(password|passwd|pwd|secret|token|api[_-]?key)\s*[=:\uff1a]\s*\S+"),
    ("domain", "外部域名", r"\b[a-z0-9-]+\.(?:com|cn|net|org|io|co|store)\b"),
    ("real_company", "疑似真实企业名", r"[" + CJK + r"]{2,6}(?:有限公司|股份有限公司|集团|实业公司|科技公司)"),
    ("real_person", "疑似真实人名（无虚构标记）", r"(?<![" + CJK + r"])[" + CJK + r"]{2}(?:先生|女士|总|经理|总监)(?![" + CJK + r"])"),
    ("client_name", "疑似客户名称", r"(?:客户名称|客户名|甲方名称)[:：]\s*\S+"),
    ("filler_word", "模板痕迹词", FILLER_RE),
]

# 允许的虚构主体写法
ALLOWED_PATTERNS = [
    re.compile(r"^示例会员企业·[" + CJK + r"壹贰叁肆伍陆柒捌玖拾甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉]{1,3}号?$"),
]


def _allowed(value: str) -> bool:
    return any(p.match(value.strip()) for p in ALLOWED_PATTERNS)


ROLE_PREFIXES = [
    "我们", "你们", "他们", "咱们", "贵司", "对方", "我方", "本司",
    "总监", "经理", "总裁", "主管", "顾问", "行政", "财务", "法务",
    "采购", "运营", "市场", "品牌", "工程", "活动", "老板", "前台",
    "助理", "秘书", "负责", "对接",
]


def looks_like_role(snippet: str) -> bool:
    """「我们总监」「对方经理」这类角色词不是人名，不报 error。"""
    return snippet[:2] in ROLE_PREFIXES or snippet[0] in "我你们他她它贵对该本"


def scan_text(text: str, where: str) -> List[Dict[str, str]]:
    errors: List[Dict[str, str]] = []
    for rule, label, pattern in RULES:
        for match in re.finditer(pattern, text):
            snippet = match.group(0)
            if rule == "real_company" and _allowed(snippet):
                continue
            if rule == "real_person" and looks_like_role(snippet):
                continue
            errors.append({
                "rule": rule,
                "label": label,
                "where": where,
                "match": snippet,
            })
    return errors


def _check_names_and_accounts(case: Dict[str, Any]) -> List[Dict[str, str]]:
    """姓名必须带（虚构）后缀；account_label 必须是允许的示例主体。"""
    errors: List[Dict[str, str]] = []
    cid = case.get("id", "<no-id>")
    inp = case.get("input") or {}
    for field in ("participant_names", "absent_names"):
        for name in inp.get(field) or []:
            if not str(name).endswith("（虚构）"):
                errors.append({
                    "rule": "fictional_marker",
                    "label": "人物缺少（虚构）后缀",
                    "where": "%s.input.%s" % (cid, field),
                    "match": str(name),
                })
    label = str(inp.get("account_label", ""))
    if label and not _allowed(label):
        errors.append({
            "rule": "fictional_marker",
            "label": "企业主体不是允许的示例写法",
            "where": "%s.input.account_label" % cid,
            "match": label,
        })
    return errors


def scan_cases(cases: List[Dict[str, Any]]) -> Dict[str, Any]:
    errors: List[Dict[str, str]] = []
    for case in cases:
        cid = case.get("id", "<no-id>")
        blob = json.dumps(case, ensure_ascii=False)
        errors.extend(scan_text(blob, cid))
        errors.extend(_check_names_and_accounts(case))
    return {
        "ok": not errors,
        "scanned_cases": len(cases),
        "rules": len(RULES),
        "error_count": len(errors),
        "errors": errors,
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="eval-pii-scan", description="扫描评测集中的敏感信息")
    ap.add_argument("--cases", default=str(CASES_JSONL))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        cases = read_cases(args.cases)
    except Exception as exc:  # noqa: BLE001
        print("eval-pii-scan: 无法读取评测集：%s" % exc)
        return 2

    report = scan_cases(cases)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("eval-pii-scan: scanned=%d rules=%d" % (report["scanned_cases"], report["rules"]))
        print("error=%d" % report["error_count"])
        for msg in report["errors"]:
            print("ERROR [%s] %s :: %s :: %s" % (msg["rule"], msg["label"], msg["where"], msg["match"]))
        print("RESULT: %s" % ("OK" if report["ok"] else "FAIL"))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
