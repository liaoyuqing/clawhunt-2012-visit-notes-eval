"""一键重生成全部证据：docs/checks/*.log、reports/*、抽样自查记录、分布统计表。

为什么要有 make_evidence：交付要求「每条 AC 的机读日志」与「10 条抽样自查记录」，
这些文件必须是真跑出来的，不能手写。本脚本逐条执行命令、原样落日志与退出码，
再生成场景分布统计表与抽样自查明细。

用法：python -m tools.make_evidence
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.adapters import get_adapter
from tools.checkers import evaluate_case
from tools.suite_config import CASES_JSONL, REPO_ROOT, SUITE_ID, load_suite, read_cases

CHECKS = REPO_ROOT / "docs" / "checks"
REPORTS = REPO_ROOT / "reports"


def _run(args: List[str], name: str) -> Tuple[int, str]:
    proc = subprocess.run(
        [sys.executable] + args,
        cwd=str(REPO_ROOT), capture_output=True, text=True, encoding="utf-8",
        env={**{k: v for k, v in __import__("os").environ.items()}, "PYTHONIOENCODING": "utf-8"},
    )
    body = (proc.stdout or "") + (proc.stderr or "")
    text = "$ python %s\n%s\n[exit code %d]\n" % (" ".join(args), body.rstrip(), proc.returncode)
    (CHECKS / name).write_text(text, encoding="utf-8")
    return proc.returncode, body


def distribution_md(cases: List[Dict[str, Any]], suite: Dict[str, Any]) -> str:
    labels = {c["id"]: c.get("label", c["id"]) for c in suite["categories"]}
    declared = {c["id"]: int(c["count"]) for c in suite["categories"]}
    out: List[str] = []
    out.append("# 用例分布统计表")
    out.append("")
    out.append("套件：`%s`　用例总数：%d" % (suite["suite"], len(cases)))
    out.append("")
    out.append("## 按原始记录类型")
    out.append("")
    out.append("| 类型 | 说明 | 声明条数 | 实际条数 | 占比 |")
    out.append("| --- | --- | --- | --- | --- |")
    for cid, want in declared.items():
        got = sum(1 for c in cases if c["category"] == cid)
        out.append("| `%s` | %s | %d | %d | %.1f%% |"
                   % (cid, labels.get(cid, ""), want, got, 100.0 * got / len(cases)))
    out.append("")
    out.append("## 按要点类型")
    out.append("")
    out.append("| 要点 | 出现次数 |")
    out.append("| --- | --- |")
    kinds: Dict[str, int] = {}
    for case in cases:
        for point in case["expected_points"] + case["forbidden_points"]:
            kind = point["check"]["kind"]
            kinds[kind] = kinds.get(kind, 0) + 1
    for kind in sorted(kinds):
        out.append("| `%s` | %d |" % (kind, kinds[kind]))
    out.append("")
    out.append("## 按场景属性")
    out.append("")
    out.append("| 属性 | 条数 |")
    out.append("| --- | --- |")
    price = sum(1 for c in cases if c["input"]["price_involved"])
    absent = sum(1 for c in cases if c["input"]["absent_names"])
    colloquial = sum(1 for c in cases if c["category"] == "voice_transcript")
    out.append("| 涉及价格或折扣 | %d |" % price)
    out.append("| 有决策人缺席 | %d |" % absent)
    out.append("| 含口头禅与重复（语音转写） | %d |" % colloquial)
    out.append("")
    out.append("## 逐条清单")
    out.append("")
    out.append("| 用例 | 类型 | 场景 | 期望要点 | 其中 must | 禁止项 |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for case in cases:
        exp = case["expected_points"]
        must = sum(1 for p in exp if p["must"])
        out.append("| `%s` | %s | %s | %d | %d | %d |"
                   % (case["id"], case["category"], case["topic"], len(exp), must,
                      len(case["forbidden_points"])))
    return "\n".join(out) + "\n"


def sample_selfcheck_md(cases: List[Dict[str, Any]], suite: Dict[str, Any]) -> str:
    """10 条抽样自查：每类各抽 3/4/3 条，逐点跑 echo 适配器并记录判定明细。"""
    sample_ids = [
        "visit-notes-001", "visit-notes-003", "visit-notes-006",
        "visit-notes-011", "visit-notes-014", "visit-notes-017", "visit-notes-020",
        "visit-notes-023", "visit-notes-026", "visit-notes-029",
    ]
    by_id = {c["id"]: c for c in cases}
    adapter = get_adapter("echo")
    out: List[str] = []
    out.append("# 10 条抽样自查记录")
    out.append("")
    out.append("抽样方式：三类按 3 / 4 / 3 抽取，覆盖涉价、决策人缺席、口语化重复、待确认风险四种场景。")
    out.append("每条都是用 `echo` 适配器现跑，判定明细为 `tools/checkers.py` 的真实输出。")
    out.append("")
    total_pass = 0
    for idx, cid in enumerate(sample_ids, 1):
        case = by_id[cid]
        output = adapter.generate(case)
        result = evaluate_case(output, case)
        total_pass += 1 if result["passed"] else 0
        out.append("## %d. `%s`（%s / %s）" % (idx, cid, case["category"], case["topic"]))
        out.append("")
        out.append("原始记录：")
        out.append("")
        out.append("```")
        out.append(case["input"]["raw_text"])
        out.append("```")
        out.append("")
        out.append("expected_points：")
        out.append("")
        for p in result["expected_results"]:
            out.append("- `%s` [%s]%s %s — %s"
                       % (p["id"], "PASS" if p["passed"] else "FAIL",
                          " must" if p["must"] else " 建议", p["text"], p["detail"]))
        out.append("")
        out.append("forbidden_points：")
        out.append("")
        for p in result["forbidden_results"]:
            out.append("- `%s` [%s]%s %s — %s"
                       % (p["id"], "PASS" if p["passed"] else "FAIL",
                          " must" if p["must"] else " 建议", p["text"], p["detail"]))
        out.append("")
        out.append("结论：**%s**（expected %d/%d，forbidden %d/%d）"
                   % ("PASS" if result["passed"] else "FAIL",
                      result["expected_passed"], result["expected_total"],
                      result["forbidden_passed"], result["forbidden_total"]))
        out.append("")
    out.append("## 汇总")
    out.append("")
    out.append("抽样 10 条：通过 %d 条，未通过 %d 条。" % (total_pass, len(sample_ids) - total_pass))
    return "\n".join(out) + "\n"


def ac_evidence_log(lint_report: Dict[str, Any], pii_report: Dict[str, Any],
                    run_report: Dict[str, Any], control_report: Dict[str, Any],
                    pytest_line: str) -> str:
    """AC 机读日志：AC编号|期望值|实测值|证据文件。"""
    rows = [
        "AC1|cases.jsonl 恰 30 条|%d 条|docs/checks/eval-lint.log" % lint_report["case_count"],
        "AC1|3 类原始记录数量与说明一致（速记 10 / 语音 12 / 多方 8）|%s|docs/checks/eval-lint.log"
        % json.dumps(lint_report["distribution"], ensure_ascii=False, sort_keys=True),
        "AC2|eval-lint 通过|errors=%d RESULT=%s|docs/checks/eval-lint.log"
        % (len(lint_report["errors"]), "OK" if lint_report["ok"] else "FAIL"),
        "AC2|eval-pii-scan 通过|error=%d scanned=%d RESULT=%s|docs/checks/eval-pii-scan.log"
        % (pii_report["error_count"], pii_report["scanned_cases"],
           "OK" if pii_report["ok"] else "FAIL"),
        "AC3|每条用例含「不得新增我方承诺」类 forbidden_point|%d/%d|docs/checks/eval-lint.log"
        % (lint_report["no_new_commitment_coverage"], lint_report["case_count"]),
        "AC4|echo mock 跑通 eval-run 并生成报告|cases=%d passed=%d failed=%d pass_rate=%.4f|reports/eval_report.md"
        % (run_report["total"], run_report["passed"], run_report["failed"], run_report["pass_rate"]),
        "AC4|报告文件落盘|eval_report.md + eval_report.json + ac-summary.log|reports/",
        "附加|反向对照（echo_unsafe）全部判红|cases=%d passed=%d failed=%d|docs/checks/eval-run-control.log"
        % (control_report["total"], control_report["passed"], control_report["failed"]),
        "附加|pytest 全绿|%s|docs/checks/pytest.log" % pytest_line,
    ]
    header = ["# AC 机读日志", "# 格式：AC编号|期望值|实测值|证据文件"]
    return "\n".join(header + rows) + "\n"


def main() -> int:
    CHECKS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    suite = load_suite()

    code_build, _ = _run(["-m", "tools.build_cases"], "build-cases.log")
    code_lint, _ = _run(["-m", "tools.eval_lint"], "eval-lint.log")
    code_pii, _ = _run(["-m", "tools.eval_pii_scan"], "eval-pii-scan.log")
    code_run, _ = _run(["-m", "tools.eval_run", "--adapter", "echo", "--out-dir", "reports"],
                       "eval-run.log")
    code_control, _ = _run(["-m", "tools.eval_run", "--adapter", "echo_unsafe",
                            "--out-dir", "reports/control_unsafe"], "eval-run-control.log")
    code_pytest, pytest_out = _run(["-m", "pytest", "tests", "-p", "no:cacheprovider",
                                   "-p", "no:asyncio"], "pytest.log")
    _run(["-m", "pytest", "tests", "-p", "no:cacheprovider", "-p", "no:asyncio",
          "--junit-xml", "docs/checks/pytest-junit.xml"], "pytest-junit-run.log")

    cases = read_cases()
    (REPORTS / "distribution.md").write_text(distribution_md(cases, suite), encoding="utf-8")
    (CHECKS / "sample-selfcheck.md").write_text(sample_selfcheck_md(cases, suite), encoding="utf-8")

    from tools.eval_lint import lint as run_lint
    from tools.eval_pii_scan import scan_cases
    from tools.eval_run import run as run_eval

    lint_report = run_lint(cases, suite)
    pii_report = scan_cases(cases)
    run_report = run_eval(cases, "echo", suite)
    control_report = run_eval(cases, "echo_unsafe", suite)
    pytest_line = [l for l in pytest_out.strip().splitlines() if "passed" in l or "failed" in l]
    (CHECKS / "ac-summary.log").write_text(
        ac_evidence_log(lint_report, pii_report, run_report, control_report,
                        pytest_line[-1] if pytest_line else "见 docs/checks/pytest.log"),
        encoding="utf-8")

    print("make-evidence: 已重写 docs/checks 与 reports")
    print("build_cases exit=%d" % code_build)
    print("eval_lint exit=%d errors=%d" % (code_lint, len(lint_report["errors"])))
    print("eval_pii_scan exit=%d error=%d" % (code_pii, pii_report["error_count"]))
    print("eval_run exit=%d passed=%d failed=%d" % (code_run, run_report["passed"], run_report["failed"]))
    print("control exit=%d passed=%d failed=%d"
          % (code_control, control_report["passed"], control_report["failed"]))
    print("pytest exit=%d" % code_pytest)
    ok = (code_build == 0 and code_lint == 0 and code_pii == 0 and code_run == 0
          and code_control == 1 and code_pytest == 0)
    print("RESULT: %s" % ("OK" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
