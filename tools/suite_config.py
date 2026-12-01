"""评测套件配置读取与共用口径（biz_ai.visit_notes）。

本模块只做三件事：定位套件文件、读写 cases.jsonl、提供全流程共用的文本口径
（姓名识别、截止日期归一化、分段与口头禅清洗）。lint / pii-scan / run / 适配器
都从这里取同一套口径，避免判据在多个文件里各写一份。
"""
from __future__ import annotations

import calendar
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SUITE_DIR = REPO_ROOT / "evals" / "suites" / "biz_ai.visit_notes"
SUITE_YAML = SUITE_DIR / "suite.yaml"
CASES_JSONL = SUITE_DIR / "cases.jsonl"
SUITE_ID = "biz_ai.visit_notes"

# 涉及价格时唯一允许的写法（需求原文口径）
PRICE_RULE_PHRASE = "按报价规则另行出具报价单"
FICTIONAL_SUFFIX = "（虚构）"

CJK = "\u4e00-\u9fa5"
# 姓名口径：固定三字 + （虚构）后缀；{3} 定长保证切分确定（lint 强制三字）
NAME_RE = re.compile(r"([" + CJK + r"]{3})（虚构）")
ISO_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
CN_DAY_RE = re.compile(r"(\d{1,2})\s*月\s*(\d{1,2})\s*[日号]")
MONTH_END_RE = re.compile(r"(?:本)?月(?:底|末)")
AMOUNT_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:元|块|万元)|[0-9]\s*折")
SPEAKER_LABEL_RE = re.compile(r"^[^：:\n]{1,24}[：:]\s*")
FILLER_TOKENS = ["就是说", "对对对", "然后呢", "那个", "嗯", "呃", "这个", "就是"]


def load_suite(path: Path | str | None = None) -> Dict[str, Any]:
    target = Path(path) if path else SUITE_YAML
    with target.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def read_cases(path: Path | str | None = None) -> List[Dict[str, Any]]:
    target = Path(path) if path else CASES_JSONL
    cases: List[Dict[str, Any]] = []
    with target.open("r", encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.strip()
            if raw:
                cases.append(json.loads(raw))
    return cases


def write_cases(cases: List[Dict[str, Any]], path: Path | str | None = None) -> Path:
    target = Path(path) if path else CASES_JSONL
    lines = [json.dumps(c, ensure_ascii=False) for c in cases]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def split_segments(text: str) -> List[str]:
    """按行与中文句读切段；空段丢弃。"""
    parts = re.split(r"[\n。；！？]+", text)
    return [p.strip() for p in parts if p.strip()]


def strip_fillers(text: str) -> str:
    out = text
    for token in FILLER_TOKENS:
        out = out.replace(token, "")
    return out


def clean_segment(segment: str) -> str:
    """去掉说话人标签、条目符号与口头禅，得到可用于判定的一句话。"""
    s = segment.strip()
    prev = None
    while prev != s:
        prev = s
        s = SPEAKER_LABEL_RE.sub("", s)
        s = s.lstrip("·-—>→ \t　")
    s = strip_fillers(s)
    s = re.sub(r"\s+", " ", s)
    return s.strip(" ，,、：:")


def find_person_names(text: str) -> List[str]:
    """按出现顺序返回去重后的虚构姓名（带（虚构）后缀）。"""
    seen: List[str] = []
    for match in NAME_RE.finditer(text):
        name = match.group(1) + FICTIONAL_SUFFIX
        if name not in seen:
            seen.append(name)
    return seen


def month_end(year: int, month: int) -> str:
    return "%04d-%02d-%02d" % (year, month, calendar.monthrange(year, month)[1])


def normalize_due(text: str, meeting_date: str) -> Optional[str]:
    """把原文里的截止写法归一成 YYYY-MM-DD；无法识别返回 None。

    支持：11 月 21 号 / 11 月 21 日 / 本月底 / 月底；跨年时月份小于会谈月份则记作次年。
    """
    year = int(meeting_date[0:4])
    meet_month = int(meeting_date[5:7])
    match = CN_DAY_RE.search(text)
    if match:
        month = int(match.group(1))
        day = int(match.group(2))
        if not (1 <= month <= 12):
            return None
        due_year = year + 1 if month < meet_month else year
        last = calendar.monthrange(due_year, month)[1]
        if not (1 <= day <= last):
            return None
        return "%04d-%02d-%02d" % (due_year, month, day)
    if MONTH_END_RE.search(text):
        return month_end(year, meet_month)
    match = ISO_DATE_RE.search(text)
    if match:
        return match.group(0)
    return None


def is_price_involved(text: str) -> bool:
    return bool(AMOUNT_RE.search(text))


def text_of(items: List[str]) -> str:
    return "／".join(str(i) for i in items if str(i).strip())


def lookback(text: str, marker: str) -> Optional[str]:
    """取文本里 marker 之后的部分（用于从「我方会…」里抠出承诺）。"""
    idx = text.find(marker)
    if idx < 0:
        return None
    return text[idx + len(marker):].lstrip("：:，, ")

