"""Update check: version comparison and the bilingual release notes.  No network needed.

    python tests\\test_update.py
"""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from benchwise import update  # noqa: E402


def test_versions():
    assert update.version_tuple("v1.10.2") == (1, 10, 2) and update.version_tuple("x") == ()
    assert update.newer("v1.10.0", "1.9.9") and update.newer("1.1.1", "1.1.0") and update.newer("2", "1.9")
    assert not update.newer("v1.1.0", "1.1.0") and not update.newer("v1.0.2", "1.1.0") and not update.newer("", "1.0")
    os.environ["BENCHWISE_TEST_VERSION"] = "1.0.9"           # test switch: pretend to be an older version
    assert update.current_version() == "1.0.9" and update.newer("v1.1.0")
    del os.environ["BENCHWISE_TEST_VERSION"]
    assert update.current_version() == update.__version__


def test_notes():
    body = open(os.path.join(ROOT, "docs", "release-notes", "1.1.0.md"), encoding="utf-8").read()
    tr, en = update.notes_for(body, "tr"), update.notes_for(body, "en")
    assert tr.startswith("### Benchwise") and "Disk Sağlığı" in tr and "Disk Health" not in tr
    assert en.startswith("### Benchwise") and "Disk Health" in en and "Disk Sağlığı" not in en
    rows = update.note_lines(en)
    assert rows[0] == ("head", "Benchwise") and rows[1][0] == "item"
    assert ("head", "Disk Health (new)") in rows
    # headings in the other style, CRLF line ends, and a missing language
    alt = "## English\r\n### Tool\r\n- **Fixed** `x`\r\n## Türkçe\r\n### Araç\r\n- düzeltildi\r\n"
    assert update.note_lines(update.notes_for(alt, "en")) == [("head", "Tool"), ("item", "Fixed x")]
    assert update.note_lines(update.notes_for(alt, "tr")) == [("head", "Araç"), ("item", "düzeltildi")]
    assert update.notes_for("<!-- en -->\nonly english", "tr") == "only english"
    assert update.notes_for("plain notes", "tr") == "plain notes"


def test_switch():
    """The Settings switch and the environment variable both stop the check before any request."""
    import tempfile
    os.environ["BENCHWISE_DATA"] = tempfile.mkdtemp()
    os.environ.pop("BENCHWISE_NO_UPDATE_CHECK", None)
    from benchwise import settings
    assert update.enabled()                                   # on by default
    settings.put("update_check", False)
    assert not update.enabled() and update.check() is None    # returns before touching the network
    settings.put("update_check", True)
    os.environ["BENCHWISE_NO_UPDATE_CHECK"] = "1"
    assert not update.enabled()
    del os.environ["BENCHWISE_NO_UPDATE_CHECK"], os.environ["BENCHWISE_DATA"]


if __name__ == "__main__":
    test_versions()
    test_notes()
    test_switch()
    print("update tests passed")
