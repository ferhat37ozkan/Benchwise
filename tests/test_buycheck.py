"""Second-hand Check: the result rules, the identity rows and the report.

    python tests\\test_buycheck.py
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from benchwise import buycheck  # noqa: E402
from benchwise.checkup import Result  # noqa: E402
from benchwise.recovery.i18n import t  # noqa: E402


def test_license():
    assert buycheck.license_result({"status": 1, "channel": "OEM:DM"}).level == "good"
    assert buycheck.license_result({"status": 0}).level == "warning"
    assert buycheck.license_result({"status": 5}).level == "warning"
    assert buycheck.license_result(None).summary == t("bc_license_none")


def test_battery_and_hours():
    assert buycheck.battery_result([]).level == "info"
    res = buycheck.battery_result([{"design": 50000, "full": 42000, "cycles": 312}])
    assert res.level == "good" and "84" in res.summary and "312" in res.summary
    assert buycheck.battery_result([{"design": 50000, "full": 25000}]).level == "bad"
    assert "2" in buycheck.span(2 * 365 * 24) and "3" in buycheck.span(90 * 24)


def test_identity_rows():
    info = {"computer": {"maker": "To be filled by O.E.M.", "model": "Default string", "ram": 0},
            "board": {"maker": "ACME", "model": "B550", "pc_serial": "PF2ABC12"},
            "cpu": {"name": "Some CPU 8-Core"}, "slots": 4,
            "ram": [{"size": 8 << 30, "speed": 3200}, {"size": 8 << 30, "speed": 3200}],
            "gpu": [{"name": "Some Virtual Monitor"}, {"name": "Some GPU"}], "disks": [{"model": "SSD 1TB", "size": 1 << 40}],
            "os": {"caption": "Windows 11 Pro", "build": "26100", "installed": "2024-01-02 10:00"}}
    rows = dict(buycheck.identity_rows(info))
    assert rows[t("bc_model")] == "ACME B550"                 # placeholder maker/model skipped
    assert rows[t("bc_serial")] == "PF2ABC12"
    assert "16.0 GB" in rows[t("bc_ram")] and "3200 MHz" in rows[t("bc_ram")] and "4" in rows[t("bc_ram")]
    assert rows[t("bc_gpu")] == "Some GPU"
    assert "SSD 1TB" in rows[t("bc_disks")] and "26100" in rows[t("bc_windows")]
    assert buycheck.identity_rows(None)                       # nothing read: rows with empty values


def test_summary_and_report():
    marks = {test.id: ("ok", "") for test in buycheck.TESTS}
    good = {"license": Result("good", "activated")}
    assert buycheck.summary(good, marks)[:2] == ("good", t("bc_sum_good"))
    marks["keyboard"] = ("problem", "<F5> dead")
    marks["camera"] = ("skip", "")
    res = dict(good, disks=Result("warning", "1 to watch", ["Disk 0: 8,123 hours"]))
    level, head, untested = buycheck.summary(res, marks)
    assert level == "bad" and "2" in head and untested == 1
    page = buycheck.report_html([("Model", "ACME <B550>")], res, marks)
    assert page.startswith("<!doctype html>")
    assert "ACME &lt;B550&gt;" in page and "&lt;F5&gt; dead" in page and "8,123 hours" in page
    assert t("bc_mark_problem") in page and t("bc_sum_untested", n=1) in page


def test_registered():
    from benchwise import art
    from benchwise.registry import find_tool
    cat, tool = find_tool("system.buycheck")
    assert tool is not None and tool.ready and tool.admin and tool.icon in art.DRAWINGS
    for test in buycheck.TESTS:
        assert t(test.title_key) != test.title_key and t(test.how_key) != test.how_key
        assert test.icon in art.DRAWINGS
        if test.tool:
            assert find_tool(test.tool)[1] is not None, test.tool
    for c in buycheck.CHECKS:
        assert t(c.title_key) != c.title_key


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
