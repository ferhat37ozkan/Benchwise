"""Second-hand Check: what to look at when buying or selling a used computer, gathered in one report.

Two parts:
  - automatic checks, read-only (as in PC Checkup): what the computer is, disk health and power-on
    hours, battery wear and charge cycles, crashes, devices, whether Windows is activated;
  - hands-on tests a person does and marks (screen, keyboard, touchpad, sound, camera, charging, ports,
    Wi-Fi, the case), most with a button that opens the matching Benchwise test.

    results = checkup.run_all(progress, checks=CHECKS)
    html = report_html(identity_rows(info), results, marks)       # marks: {test id: (state, note)}
"""

from __future__ import annotations

import datetime
import html
import platform
from dataclasses import dataclass

from benchwise import __version__, checkup
from benchwise.checkup import Check, Result, worst
from benchwise.recovery import i18n
from benchwise.recovery.i18n import t

i18n.STRINGS.update({
    "bc_identity": ("This computer", "Bu bilgisayar"),
    "bc_model": ("Model", "Model"),
    "bc_serial": ("Serial number", "Seri numarası"),
    "bc_cpu": ("Processor", "İşlemci"),
    "bc_ram": ("Memory", "Bellek"),
    "bc_ram_slots": ("{total} · {used} of {slots} slots used", "{total} · {slots} slottan {used} tanesi dolu"),
    "bc_gpu": ("Graphics", "Ekran kartı"),
    "bc_disks": ("Disks", "Diskler"),
    "bc_windows": ("Windows", "Windows"),
    "bc_installed": ("Windows installed on", "Windows kurulum tarihi"),

    "bc_disk_health": ("Disk health and usage", "Disk sağlığı ve kullanım"),
    "bc_disk_hours": ("{hours} hours switched on (about {span})", "{hours} saat açık kalmış (yaklaşık {span})"),
    "bc_years": ("{n} years", "{n} yıl"),
    "bc_months": ("{n} months", "{n} ay"),
    "bc_days": ("{n} days", "{n} gün"),
    "bc_battery": ("Battery wear", "Pil yıpranması"),
    "bc_battery_line": ("{pct} % of its original capacity", "Orijinal kapasitesinin %{pct} kadarı"),
    "bc_cycles": ("{n} charge cycles", "{n} şarj döngüsü"),
    "bc_license": ("Windows activation", "Windows etkinleştirme"),
    "bc_license_ok": ("Windows is activated", "Windows etkinleştirilmiş"),
    "bc_license_not": ("Windows is not activated", "Windows etkinleştirilmemiş"),
    "bc_license_grace": ("Windows is not fully activated (status {n})", "Windows tam etkinleştirilmemiş (durum {n})"),
    "bc_license_none": ("No Windows licence found", "Windows lisansı bulunamadı"),
    "bc_channel": ("Licence type: {c}", "Lisans türü: {c}"),

    "bc_screen": ("Screen", "Ekran"),
    "bc_screen_how": ("Run the dead pixel test and look closely at every colour. Also look for marks, bright "
                      "patches at the edges and flicker.",
                      "Ölü piksel testini çalıştırıp her renkte yakından bakın. Lekelere, kenarlardaki ışık "
                      "sızmalarına ve titremeye de bakın."),
    "bc_keyboard": ("Keyboard", "Klavye"),
    "bc_keyboard_how": ("Press every key once: each one must light up.", "Her tuşa bir kez basın: hepsi yanmalı."),
    "bc_mouse": ("Touchpad or mouse", "Touchpad veya mouse"),
    "bc_mouse_how": ("Left and right click, double-click and scrolling.", "Sol ve sağ tık, çift tık ve kaydırma."),
    "bc_sound": ("Speakers and microphone", "Hoparlör ve mikrofon"),
    "bc_sound_how": ("Play the left and right test sounds, then record a few words and play them back.",
                     "Sol ve sağ test seslerini çalın, sonra birkaç kelime kaydedip dinleyin."),
    "bc_camera": ("Camera", "Kamera"),
    "bc_camera_how": ("The picture must be clear and not stay black.", "Görüntü net olmalı, siyah kalmamalı."),
    "bc_charging": ("Charging", "Şarj"),
    "bc_charging_how": ("Plug the charger in and out: the battery icon must switch between charging and on "
                        "battery. Skip this on a desktop.",
                        "Şarj aletini takıp çıkarın: pil simgesi şarj oluyor ile pilde arasında değişmeli. "
                        "Masaüstünde atlayın."),
    "bc_ports": ("USB ports", "USB girişleri"),
    "bc_ports_how": ("Plug a USB stick into every port: it must show up each time.",
                     "Her girişe bir USB bellek takın: her seferinde görünmeli."),
    "bc_wifi": ("Wi-Fi", "Wi-Fi"),
    "bc_wifi_how": ("Nearby networks must be listed and it must connect.",
                    "Yakındaki ağlar listelenmeli ve bağlanabilmeli."),
    "bc_body": ("Case, hinges and screws", "Kasa, menteşeler ve vidalar"),
    "bc_body_how": ("Cracks, loose hinges, missing screws or signs of opening; open and close the lid a few times.",
                    "Çatlak, gevşek menteşe, eksik vida veya açılma izi; kapağı birkaç kez açıp kapatın."),

    "bc_mark_ok": ("Works", "Çalışıyor"),
    "bc_mark_problem": ("Problem", "Sorunlu"),
    "bc_mark_skip": ("Not tested", "Test edilmedi"),

    "bc_report_title": ("Second-hand check report", "İkinci el kontrol raporu"),
    "bc_auto": ("Automatic checks", "Otomatik kontroller"),
    "bc_manual": ("Hands-on tests", "Elle yapılan testler"),
    "bc_note": ("Note", "Not"),
    "bc_sum_good": ("No problems found", "Sorun bulunmadı"),
    "bc_sum_problems": ("{n} thing(s) need attention", "{n} konu dikkat gerektiriyor"),
    "bc_sum_untested": ("{n} hands-on test(s) not done yet", "{n} elle test henüz yapılmadı"),
    "bc_disclaimer": ("Made with Benchwise on this computer. This is a quick checklist, not an in-depth scan: "
                      "automatic checks are read from Windows and the hardware, nothing is tested under load, "
                      "and hands-on results are as marked by the person who did the tests.",
                      "Bu bilgisayarda Benchwise ile hazırlandı. Bu hızlı bir kontrol listesidir, kapsamlı bir "
                      "tarama değildir: otomatik kontroller Windows'tan ve donanımdan okunur, hiçbir parça yük "
                      "altında test edilmez; elle yapılan testlerin sonuçları testi yapan kişinin işaretlediği gibidir."),
})


# -- automatic checks -----------------------------------------------------------------------------
def span(hours):
    """A rough length of time for a number of hours: years, months or days."""
    days = hours / 24
    if days >= 365:
        return t("bc_years", n=("%.1f" % (days / 365)).rstrip("0").rstrip("."))
    if days >= 60:
        return t("bc_months", n=round(days / 30))
    return t("bc_days", n=max(1, round(days)))


def group(n):
    return "{:,}".format(int(n)).replace(",", "." if i18n.language() == "tr" else ",")


def check_disks():
    from benchwise import elevate
    from benchwise.diskhealth import data, verdict
    levels, details = [], []
    for d in data.collect():
        res = verdict.assess(d)
        levels.append(res["level"])
        pct = verdict.health_percent(d, res)
        state = t("dh_level_" + res["level"])
        if pct is not None:
            state = t("dh_level_pct", level=state, pct=pct)
        line = "Disk %s  %s: %s" % (d.get("number"), d.get("name") or "", state)
        if d.get("hours"):
            line += "  ·  " + t("bc_disk_hours", hours=group(d["hours"]), span=span(d["hours"]))
        details.append(line)
    bad, warn = levels.count("bad"), levels.count("warning")
    if bad or warn:
        level, summary = ("bad" if bad else "warning"), t("ck_disks_problem", bad=bad, warn=warn)
    elif levels and all(lv == "unknown" for lv in levels):
        level, summary = "unknown", t("ck_disks_unknown")
    else:
        level, summary = "good", t("ck_disks_good", n=len(levels))
    return Result(level, summary, details, admin_hint=not elevate.is_admin())


def battery_result(batteries):
    from benchwise.tools import battery
    if not batteries:
        return Result("info", t("ck_battery_none"))
    levels, lines = [], []
    for b in batteries:
        pct, level = battery.health(b.get("design"), b.get("full"))
        levels.append(level)
        line = t("bc_battery_line", pct=pct) if pct is not None else t("ck_battery_unknown")
        if b.get("cycles"):
            line += ", " + t("bc_cycles", n=b["cycles"])
        lines.append(line)
    return Result(worst(levels), lines[0] if len(lines) == 1 else "; ".join(lines))


def check_battery():
    from benchwise.toolkit import as_list, powershell_json
    from benchwise.tools import battery
    return battery_result(as_list(powershell_json(battery.SCRIPT, timeout=60)))


LICENSE_SCRIPT = r"""
$p = Get-CimInstance SoftwareLicensingProduct -Filter "ApplicationId='55c92734-d682-4d71-983e-d6ec3f16059f' AND PartialProductKey IS NOT NULL" |
  Sort-Object LicenseStatus | Select-Object -First 1
if ($p) { [pscustomobject]@{ status = [int]$p.LicenseStatus; channel = [string]$p.ProductKeyChannel } | ConvertTo-Json -Compress }
"""


def license_result(data):
    """``data``: {"status": SoftwareLicensingProduct.LicenseStatus, "channel": ...} or nothing."""
    if not data:
        return Result("warning", t("bc_license_none"))
    status, channel = data.get("status"), data.get("channel")
    details = [t("bc_channel", c=channel)] if channel else []
    if status == 1:
        return Result("good", t("bc_license_ok"), details)
    if status == 0:
        return Result("warning", t("bc_license_not"), details)
    return Result("warning", t("bc_license_grace", n=status), details)


def check_license():
    from benchwise.toolkit import powershell_json
    return license_result(powershell_json(LICENSE_SCRIPT, timeout=90))


CHECKS = [
    Check("disks", "bc_disk_health", "pulse", "disk", "disk.health", check_disks),
    Check("battery", "bc_battery", "battery", "power", "power.battery", check_battery),
    Check("crashes", "ck_crashes", "bolt", "system", "system.crash", checkup.check_crashes),
    Check("drivers", "ck_drivers", "chip", "windows", "windows.drivers", checkup.check_drivers),
    Check("license", "bc_license", "windows", "windows", "", check_license),
]


# -- identity ---------------------------------------------------------------------------------------
def identity_rows(info):
    """[(label, value)] from ``benchwise.tools.sysinfo.collect()``: what the buyer should compare with the ad."""
    from benchwise.toolkit import as_list, human
    from benchwise.tools.sysinfo import real
    info = info or {}
    c, b, o = info.get("computer") or {}, info.get("board") or {}, info.get("os") or {}
    model = " ".join(x for x in (real(c.get("maker")), real(c.get("model"))) if x)
    if not model:
        model = " ".join(x for x in (real(b.get("maker")), real(b.get("model"))) if x)
    ram = as_list(info.get("ram"))
    total = sum(m.get("size") or 0 for m in ram) or c.get("ram") or 0
    ram_text = human(total) if total else ""
    if total and info.get("slots"):
        ram_text = t("bc_ram_slots", total=human(total), used=len(ram), slots=info["slots"])
    if ram:
        speed = max((m.get("speed") or m.get("rated") or 0) for m in ram)
        if speed:
            ram_text += " · %d MHz" % speed
    disks = ["%s (%s)" % (d.get("model") or "?", human(d.get("size"))) for d in as_list(info.get("disks"))
             if d.get("size")]
    gpus = [g["name"] for g in as_list(info.get("gpu"))        # virtual displays (remote desktop, headsets) left out
            if g.get("name") and not any(w in g["name"].lower() for w in ("virtual", "remote", "basic display"))]
    return [
        (t("bc_model"), model),
        (t("bc_serial"), real(b.get("pc_serial")) or ""),
        (t("bc_cpu"), ", ".join(x.get("name") for x in as_list(info.get("cpu")) if x.get("name"))),
        (t("bc_ram"), ram_text),
        (t("bc_gpu"), ", ".join(gpus)),
        (t("bc_disks"), ", ".join(disks)),
        (t("bc_windows"), " ".join(x for x in (o.get("caption"), o.get("build") and "(build %s)" % o["build"]) if x)),
        (t("bc_installed"), o.get("installed") or ""),
    ]


# -- hands-on tests ----------------------------------------------------------------------------------
@dataclass
class Test:
    id: str
    icon: str                        # benchwise.art drawing
    color: str                       # benchwise.art colour key
    tool: str                        # the Benchwise test to open, or "" (look and mark)

    @property
    def title_key(self):
        return "bc_" + self.id

    @property
    def how_key(self):
        return "bc_" + self.id + "_how"


TESTS = [
    Test("screen", "pixels", "display", "display.pixels"),
    Test("keyboard", "keyboard", "display", "display.keyboard"),
    Test("mouse", "mouse", "display", "display.mouse"),
    Test("sound", "speaker", "display", "display.audio"),
    Test("camera", "camera", "display", "display.camera"),
    Test("charging", "battery", "power", "power.battery"),
    Test("ports", "disk", "disk", ""),
    Test("wifi", "wifi", "network", "network.wifi"),
    Test("body", "tag", "system", ""),
]

MARKS = ("ok", "problem", "skip")


# -- summary and report --------------------------------------------------------------------------------
def summary(results, marks):
    """(level, headline, untested count): problems from both parts; untested tests are said separately."""
    attention = [r.level for r in results.values() if r.level in ("warning", "bad")]
    problems = [tid for tid, (state, _) in marks.items() if state == "problem"]
    untested = sum(1 for test in TESTS if marks.get(test.id, ("skip", ""))[0] == "skip")
    n = len(attention) + len(problems)
    if not n:
        return "good", t("bc_sum_good"), untested
    level = "bad" if problems or "bad" in attention else "warning"
    return level, t("bc_sum_problems", n=n), untested


_COLORS = {"good": "#16a34a", "info": "#1e88e5", "warning": "#d97706", "bad": "#e5484d", "unknown": "#6b778c"}
MARK_LEVEL = {"ok": "good", "problem": "bad", "skip": "unknown"}


def report_html(identity, results, marks, when=None):
    when = when or datetime.datetime.now()
    e = html.escape
    level, head, untested = summary(results, marks)
    ident = "".join("<tr><th>%s</th><td>%s</td></tr>" % (e(k), e(str(v))) for k, v in identity if v)

    def row(lv, chip, title, text, details=()):
        items = "".join("<li>%s</li>" % e(d) for d in details if d)
        return ('<div class="row"><span class="chip" style="color:%s;background:%s1f">%s</span>'
                '<div><h3>%s</h3>%s%s</div></div>'
                % (_COLORS[lv], _COLORS[lv], e(chip), e(title), "<p>%s</p>" % e(text) if text else "",
                   "<ul>%s</ul>" % items if items else ""))

    auto = [row(r.level, t("ck_level_" + r.level), t(c.title_key), r.summary, r.details)
            for c in CHECKS for r in [results.get(c.id)] if r is not None]
    manual = []
    for test in TESTS:
        state, note = marks.get(test.id, ("skip", ""))
        manual.append(row(MARK_LEVEL[state], t("bc_mark_" + state), t(test.title_key),
                          "%s: %s" % (t("bc_note"), note) if note else ""))
    sub = t("bc_sum_untested", n=untested) if untested else ""
    return """<!doctype html>
<html lang="%(lang)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<style>
body{margin:0;background:#f3f6fb;color:#1b2536;font:15px/1.5 "Segoe UI",system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:32px 16px}
h1{font-size:26px;margin:0 0 4px} h2{font-size:18px;margin:24px 0 10px} h3{margin:0;font-size:16px}
p{margin:2px 0;color:#4a5568} .meta{color:#6b778c;margin-bottom:20px}
.sum{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:18px 22px;margin-bottom:8px}
.sum b{font-size:20px;color:%(color)s} .sum span{display:block;color:#6b778c;font-size:14px}
table{width:100%%;background:#fff;border:1px solid #e2e8f0;border-radius:14px;border-collapse:separate;padding:10px 18px}
th{text-align:left;color:#6b778c;font-weight:400;padding:4px 24px 4px 0;white-space:nowrap;vertical-align:top}
td{font-weight:600;padding:4px 0}
.row{display:flex;gap:16px;align-items:flex-start;background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;margin-bottom:10px}
.chip{flex:none;min-width:96px;text-align:center;border-radius:10px;padding:2px 10px;font-size:12px;font-weight:600}
ul{margin:6px 0 0;padding-left:18px;color:#4a5568;font-size:13px}
footer{color:#6b778c;font-size:12px;margin-top:20px}
@media print{body{background:#fff} .row,.sum,table{break-inside:avoid}}
</style></head><body><main>
<h1>%(title)s</h1>
<div class="meta">%(date)s: %(when)s</div>
<div class="sum"><b>%(head)s</b><span>%(sub)s</span></div>
<h2>%(ident_title)s</h2>
<table>%(ident)s</table>
<h2>%(auto_title)s</h2>
%(auto)s
<h2>%(manual_title)s</h2>
%(manual)s
<footer>%(disclaimer)s<br>Benchwise %(ver)s &middot; %(node)s</footer>
</main></body></html>
""" % dict(lang=i18n.language(), title=e(t("bc_report_title")), color=_COLORS[level], head=e(head), sub=e(sub),
           date=e(t("ck_report_date")), when=when.strftime("%Y-%m-%d %H:%M"), ident_title=e(t("bc_identity")),
           ident=ident, auto_title=e(t("bc_auto")), auto="\n".join(auto), manual_title=e(t("bc_manual")),
           manual="\n".join(manual), disclaimer=e(t("bc_disclaimer")), ver=e(__version__), node=e(platform.node()))
