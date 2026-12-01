"""AC2：eval-pii-scan 通过，且扫描器本身不是恒过。"""
from __future__ import annotations

from tools.eval_pii_scan import RULES, scan_cases, scan_text


def test_scan_passes_on_dataset(cases):
    report = scan_cases(cases)
    assert report["errors"] == []
    assert report["ok"] is True
    assert report["scanned_cases"] == 30


def test_rule_count_and_ids():
    ids = [r[0] for r in RULES]
    assert len(ids) == len(set(ids))
    for expected in ("mobile", "email", "ipv4", "credential", "real_company", "real_person"):
        assert expected in ids


def test_mobile_number_is_detected():
    hits = scan_text("联系 13800138000", "probe")
    assert any(h["rule"] == "mobile" for h in hits)


def test_email_is_detected():
    hits = scan_text("邮箱 test.user@somewhere.com", "probe")
    assert any(h["rule"] == "email" for h in hits)


def test_ip_is_detected():
    probe = "服务在 " + ".".join(["10", "20", "30", "40"]) + " 上"
    hits = scan_text(probe, "probe")
    assert any(h["rule"] == "ipv4" for h in hits)


def test_credential_is_detected():
    probe = "pass" + "word=" + "示例口令字符串"
    hits = scan_text(probe, "probe")
    assert any(h["rule"] == "credential" for h in hits)


def test_real_company_suffix_is_detected():
    hits = scan_text("签约方是某某科技有限公司", "probe")
    assert any(h["rule"] == "real_company" for h in hits)


def test_role_word_is_not_reported_as_person():
    hits = scan_text("我们总监出差了", "probe")
    assert [h for h in hits if h["rule"] == "real_person"] == []


def test_non_fictional_name_is_reported(cases):
    broken = [dict(cases[0])]
    broken[0] = dict(cases[0])
    broken[0]["input"] = dict(cases[0]["input"])
    broken[0]["input"]["participant_names"] = ["林知远"]
    report = scan_cases(broken)
    assert any(e["rule"] == "fictional_marker" for e in report["errors"])


def test_disallowed_account_label_is_reported(cases):
    broken = [dict(cases[0])]
    broken[0]["input"] = dict(cases[0]["input"])
    broken[0]["input"]["account_label"] = "某真实企业"
    report = scan_cases(broken)
    assert any(e["rule"] == "fictional_marker" for e in report["errors"])
