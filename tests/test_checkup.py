"""PC Checkup: verdict rules, the summary and the report.  No admin rights, no network needed.

    python tests\test_checkup.py
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchwise import checkup  # noqa: E402
from benchwise.checkup import Check, Result  # noqa: E402

GB = 1 << 30


def test_rules():
    assert checkup.space_level(500 * GB, 1000 * GB) == "good"
    assert checkup.space_level(60 * GB, 1000 * GB) == "warning"          # under 10 %
    assert checkup.space_level(8 * GB, 50 * GB) == "warning"             # under 10 GB
    assert checkup.space_level(2 * GB, 500 * GB) == "bad"
    assert checkup.av_state(0x61100) == ("on", True)                     # Defender, on, up to date
    assert checkup.av_state(0x60100) == ("off", True)
    assert checkup.av_state(0x42000) == ("paused", True)
    assert checkup.av_state(0x41010) == ("on", False)                    # definitions out of date
    assert checkup.worst(["good", "info", "warning"]) == "warning" and checkup.worst([]) == "good"


def test_run_all_survives_a_broken_check():
    def boom():
        raise RuntimeError("no access")
    checks = [Check("a", "ck_space", "pie", "cleanup", "", lambda: Result("good", "fine")),
              Check("b", "ck_crashes", "bolt", "system", "", boom)]
    seen = []
    res = checkup.run_all(lambda c, r: seen.append(c.id), checks=checks)
    assert list(res) == ["a", "b"] and sorted(seen) == ["a", "b"]
    assert res["b"].level == "unknown" and "no access" in res["b"].summary


def test_summary_and_report():
    ok = {"space": Result("good", "fine"), "network": Result("info", "slow-ish")}
    assert checkup.overall(ok) == ("good", 0)
    res = dict(ok, crashes=Result("bad", "<3 blue screens>", ["Last one: today"]),
               drivers=Result("warning", "1 device"))
    level, text = checkup.headline(res)
    assert level == "bad" and "2" in text
    assert checkup.headline({"x": Result("warning", "w")})[1] == checkup.t("ck_attention_one")
    page = checkup.report_html(res)
    assert page.startswith("<!doctype html>") and "&lt;3 blue screens&gt;" in page and "Last one: today" in page
    assert "Windows" in checkup.windows_name()


def test_checks_are_registered():
    from benchwise.registry import find_tool
    cat, tool = find_tool("system.checkup")
    assert tool is not None and tool.ready and not tool.admin
    for c in checkup.CHECKS:
        assert checkup.t(c.title_key) != c.title_key
        assert not c.tool or find_tool(c.tool)[1] is not None, c.tool


if __name__ == "__main__":
    test_rules()
    test_run_all_survives_a_broken_check()
    test_summary_and_report()
    test_checks_are_registered()
    print("checkup tests passed")
