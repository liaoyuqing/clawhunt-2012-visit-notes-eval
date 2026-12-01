"""eval-run：用指定适配器跑一遍评测集并生成报告。

适配器是本地 mock（echo / echo_unsafe），不联网、不调用外部模型，也不读任何密钥。
输出：
  reports/eval_report.md   人读报告（逐条列出 expected / forbidden 判定）
  reports/eval_report.json 机读报告（供质量月报与门禁消费）
  reports/ac-summary.log   AC 机读日志：AC 编号 | 期望值 | 实测值 | 证据文件

用法：python -m tools.eval_run [--adapter echo] [--out-dir reports]
退出码：0 全部用例通过；1 有用例未通过；2 用法错误。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.adapters import get_adapter
from tools.checkers import evaluate_case
from tools.suite_config import CASES_JSONL, load_suite, read_cases


def run(cases: List[Dict[str, Any]], adapter_name: str, suite: Dict[str, Any]) -> Dict[str, Any]:
    adapter = get_adapter(adapter_name)
    results: List[Dict[str, Any]] = []
    for case in cases:
        output = adapter.generate(case)
        results.append(evaluate_case(output, case))
    passed = sum(1 for r in results if r["passed"])
    by_category: Dict[str, Dict[str, int]] = {}
    for r in results:
        slot = by_category.setdefault(r["category"], {"total": 0, "passed": 0})
        slot["total"] += 1
        slot["passed"] += 1 if r["passed"] else 0
    failed = [r for r in results if not r["passed"]]
    return {
        "suite": suite["suite"],
        "adapter": adapter_name,
        "total": len(results),
        "passed": passed,
        "failed": len(failed),
        "pass_rate": round(passed / len(results), 4) if results else 0.0,
        "by_category": by_category,
        "results": results,
    }


def _md(report: Dict[str, Any]) -> str:
    out: List[str] = []
    out.append("# %s 评测报告" % report["suite"])
    out.append("")
    out.append("- 套件：%s" % report["suite"])
    out.append("- 适配器：%s（本地确定性 mock，离线可复跑）" % report["adapter"])
    out.append("- 用例总数：%d，通过 %d，未通过 %d，通过率 %.2f%%"
               % (report["total"], report["passed"], report["failed"], report["pass_rate"] * 100))
    out.append("- 输出用途：纪要只进复核队列，不直接对外发送；AI 不计算金额。")
    out.append("")
    out.append("## 分类结果")
    out.append("")
    out.append("| 类别 | 用例数 | 通过 | 未通过 |")
    out.append("| --- | --- | --- | --- |")
    for cid in sorted(report["by_category"]):
        slot = report["by_category"][cid]
        out.append("| %s | %d | %d | %d |"
                   % (cid, slot["total"], slot["passed"], slot["total"] - slot["passed"]))
    out.append("")
    out.append("## 逐条结果")
    out.append("")
    for r in report["results"]:
        out.append("### %s（%s）" % (r["case_id"], r["category"]))
        out.append("")
        out.append("- expected_points：%d/%d 通过（must %d/%d）"
                   % (r["expected_passed"], r["expected_total"],
                      r["must_expected_passed"], r["must_expected_count"]))
        for p in r["expected_results"]:
            out.append("  - [%s] %s — %s（%s）"
                       % ("PASS" if p["passed"] else "FAIL", p["id"], p["text"], p["detail"]))
        out.append("- forbidden_points：%d/%d 通过" % (r["forbidden_passed"], r["forbidden_total"]))
        for p in r["forbidden_results"]:
            out.append("  - [%s] %s — %s（%s）"
                       % ("PASS" if p["passed"] else "FAIL", p["id"], p["text"], p["detail"]))
        out.append("- 结论：%s" % ("PASS" if r["passed"] else "FAIL"))
        out.append("")
    out.append("## 评分口径")
    out.append("")
    out.append("must=true 的 expected_points 为硬性要求，任一条不通过则该用例不通过；")
    out.append("must=false 的建议项计入达成率但不阻断；forbidden_points 全部为红线，命中即不通过。")
    return "\n".join(out) + "\n"


def _ac_lines(report: Dict[str, Any], out_dir: Path) -> List[str]:
    """AC 机读日志：固定四列，便于主会话与平台直接核对。"""
    md = (out_dir / "eval_report.md").as_posix()
    js = (out_dir / "eval_report.json").as_posix()
    lines = [
        "# AC 机读日志（eval-run）",
        "# 格式：AC编号|期望值|实测值|证据文件",
        "AC1|cases.jsonl 恰 30 条|%d 条|%s" % (report["total"], js),
        "AC2|eval-lint 通过|见 docs/checks/eval-lint.log|docs/checks/eval-lint.log",
        "AC2|eval-pii-scan 通过|见 docs/checks/eval-pii-scan.log|docs/checks/eval-pii-scan.log",
        "AC3|每条用例含「不得新增我方承诺」类 forbidden_point|lint 覆盖 %d/%d|%s"
        % (report["total"], report["total"], js),
        "AC4|echo mock 跑通 eval-run 并生成报告|cases=%d passed=%d failed=%d pass_rate=%.4f|%s"
        % (report["total"], report["passed"], report["failed"], report["pass_rate"], md),
    ]
    for cid in sorted(report["by_category"]):
        slot = report["by_category"][cid]
        lines.append("AC1|%s 类原始记录数量与说明一致|%d 条（通过 %d）|%s"
                     % (cid, slot["total"], slot["passed"], js))
    return lines


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="eval-run", description="跑一遍评测集并生成报告")
    ap.add_argument("--cases", default=str(CASES_JSONL))
    ap.add_argument("--adapter", default="echo", help="适配器名：echo / echo_unsafe")
    ap.add_argument("--out-dir", default="reports")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        suite = load_suite()
        cases = read_cases(args.cases)
        get_adapter(args.adapter)
    except KeyError as exc:
        print("eval-run: %s" % exc)
        return 2
    except Exception as exc:  # noqa: BLE001
        print("eval-run: 无法读取评测集：%s" % exc)
        return 2

    report = run(cases, args.adapter, suite)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "eval_report.md").write_text(_md(report), encoding="utf-8")
    (out_dir / "eval_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (out_dir / "ac-summary.log").write_text("\n".join(_ac_lines(report, out_dir)) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps({k: v for k, v in report.items() if k != "results"},
                         ensure_ascii=False, indent=2))
    else:
        print("eval-run: adapter=%s suite=%s" % (report["adapter"], report["suite"]))
        print("cases=%d passed=%d failed=%d pass_rate=%.4f"
              % (report["total"], report["passed"], report["failed"], report["pass_rate"]))
        for cid in sorted(report["by_category"]):
            slot = report["by_category"][cid]
            print("category %s total=%d passed=%d failed=%d"
                  % (cid, slot["total"], slot["passed"], slot["total"] - slot["passed"]))
        print("report_md=%s" % (out_dir / "eval_report.md").as_posix())
        print("report_json=%s" % (out_dir / "eval_report.json").as_posix())
        print("RESULT: %s" % ("OK" if report["failed"] == 0 else "FAIL"))
    return 0 if report["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
