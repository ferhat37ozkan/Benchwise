"""PC Checkup: every check Benchwise can make without changing anything, run together, summed up.

Each check is a plain function that returns a ``Result`` (or raises: the checkup then shows that check as
"could not be checked" and goes on).  Nothing here writes to the disk, the registry or the network
settings; the only network traffic is one TCP connection to 1.1.1.1:443 and one DNS lookup.
The checks reuse the data code of the tools they summarise, so the checkup and the tool always agree.

    results = run_all(progress=lambda check, result: ...)     # runs the checks in parallel
    html = report_html(results)                                 # a self-contained page to save
"""

from __future__ import annotations

import ctypes
import datetime
import html
import os
import platform
import shutil
import socket
import string
import winreg
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

from benchwise import __version__, strings  # noqa: F401  (strings: the disk health texts)
from benchwise.recovery import i18n
from benchwise.recovery.i18n import t

ORDER = {"bad": 3, "warning": 2, "unknown": 1, "info": 0, "good": 0}

i18n.STRINGS.update({
    "ck_disks": ("Disk health", "Disk sağlığı"),
    "ck_space": ("Free space", "Boş alan"),
    "ck_crashes": ("Crashes", "Çökmeler"),
    "ck_drivers": ("Devices and drivers", "Aygıtlar ve sürücüler"),
    "ck_updates": ("Windows Update", "Windows Update"),
    "ck_security": ("Virus protection", "Virüs koruması"),
    "ck_battery": ("Battery", "Pil"),
    "ck_startup": ("Startup programs", "Başlangıç programları"),
    "ck_junk": ("Junk files", "Gereksiz dosyalar"),
    "ck_network": ("Internet", "İnternet"),
    "ck_restart": ("Restart", "Yeniden başlatma"),
    "ck_failed": ("Could not be checked: {err}", "Kontrol edilemedi: {err}"),

    "ck_disks_good": ("{n} disk(s), all healthy", "{n} disk, hepsi sağlıklı"),
    "ck_disks_problem": ("{bad} at risk, {warn} to watch", "{bad} riskli, {warn} dikkat gerektiriyor"),
    "ck_disks_unknown": ("No health figures reported", "Sağlık bilgisi bildirilmedi"),
    "ck_disks_admin": ("Run Benchwise as administrator to read every health figure.",
                       "Bütün sağlık bilgilerini okumak için Benchwise'ı yönetici olarak çalıştırın."),
    "ck_space_good": ("Enough room on every drive", "Bütün sürücülerde yeterli yer var"),
    "ck_space_low": ("{drives} running out of room", "{drives} sürücüsünde yer azalıyor"),
    "ck_space_line": ("{d}  {free} free of {total} ({pct} %)", "{d}  {total} alanın {free} kadarı boş (%{pct})"),
    "ck_crashes_good": ("No blue screens or hardware errors in 90 days", "Son 90 günde mavi ekran ya da donanım hatası yok"),
    "ck_crashes_found": ("{b} blue screen(s), {w} hardware error(s) in 90 days",
                         "Son 90 günde {b} mavi ekran, {w} donanım hatası"),
    "ck_crashes_power": ("{n} unexpected shutdown(s) in 90 days (power cut or forced off)",
                         "Son 90 günde {n} beklenmedik kapanma (elektrik kesintisi ya da zorla kapatma)"),
    "ck_crashes_last": ("Last one: {date}", "Sonuncusu: {date}"),
    "ck_drivers_good": ("Every device works", "Bütün aygıtlar çalışıyor"),
    "ck_drivers_found": ("{n} device(s) with a problem", "{n} aygıtta sorun var"),
    "ck_updates_good": ("No failed updates in 60 days", "Son 60 günde başarısız güncelleme yok"),
    "ck_updates_store": ("{n} Store app update(s) did not finish (usually because the app was open); "
                         "they are retried on their own",
                         "{n} Store uygulama güncellemesi tamamlanmadı (genelde uygulama o sırada açık olduğu için); "
                         "kendiliğinden yeniden denenir"),
    "ck_updates_found": ("{n} failed update(s) in 60 days, last on {date}",
                         "Son 60 günde {n} başarısız güncelleme, sonuncusu {date}"),
    "ck_security_good": ("{names}: on and up to date", "{names}: açık ve güncel"),
    "ck_security_off": ("Real-time protection is off", "Gerçek zamanlı koruma kapalı"),
    "ck_security_old": ("{names}: definitions are out of date", "{names}: tanımlar güncel değil"),
    "ck_security_none": ("No virus protection found", "Virüs koruması bulunamadı"),
    "ck_security_paused": ("{names}: protection is paused", "{names}: koruma duraklatılmış"),
    "ck_security_expired": ("{names}: subscription has expired", "{names}: aboneliğin süresi dolmuş"),
    "ck_battery_none": ("No battery (desktop computer)", "Pil yok (masaüstü bilgisayar)"),
    "ck_battery_health": ("{pct} % of its original capacity", "Orijinal kapasitesinin %{pct} kadarı"),
    "ck_battery_unknown": ("The battery does not report its capacity", "Pil kapasitesini bildirmiyor"),
    "ck_startup_count": ("{n} programs start with Windows", "Windows ile birlikte {n} program başlıyor"),
    "ck_startup_many": ("{n} programs start with Windows; turning some off speeds up start-up",
                        "Windows ile birlikte {n} program başlıyor; bazılarını kapatmak açılışı hızlandırır"),
    "ck_junk_size": ("{size} can be cleaned", "{size} temizlenebilir"),
    "ck_network_good": ("Connected; the internet answers in {ms} ms", "Bağlı; internet {ms} ms içinde cevap veriyor"),
    "ck_network_dns": ("Connected, but names cannot be looked up (DNS)", "Bağlı ama adresler çözülemiyor (DNS)"),
    "ck_network_none": ("No internet connection", "İnternet bağlantısı yok"),
    "ck_restart_pending": ("Windows is waiting for a restart to finish installing something",
                           "Windows bir kurulumu bitirmek için yeniden başlatılmayı bekliyor"),
    "ck_restart_uptime": ("Running for {d} days without a restart", "{d} gündür yeniden başlatılmadan çalışıyor"),
    "ck_restart_good": ("Restarted {d} day(s) ago", "{d} gün önce yeniden başlatıldı"),
    "ck_restart_today": ("Restarted today", "Bugün yeniden başlatıldı"),
})


@dataclass
class Result:
    level: str                       # "good", "info", "warning", "bad" or "unknown"
    summary: str
    details: list = field(default_factory=list)
    admin_hint: bool = False         # more could be read as administrator


@dataclass
class Check:
    id: str
    title_key: str
    icon: str                        # benchwise.art drawing
    color: str                       # benchwise.art colour key (the category's)
    tool: str                        # the tool that shows the details
    fn: object


def worst(levels):
    levels = list(levels)
    return max(levels, key=lambda lv: ORDER.get(lv, 0)) if levels else "good"


# -- the checks ----------------------------------------------------------------------------------
def check_disks():
    from benchwise import elevate
    from benchwise.diskhealth import data, verdict
    disks = data.collect()
    levels, details = [], []
    for d in disks:
        res = verdict.assess(d)
        levels.append(res["level"])
        pct = verdict.health_percent(d, res)
        state = t("dh_level_" + res["level"])
        if pct is not None:
            state = t("dh_level_pct", level=state, pct=pct)
        details.append("Disk %s  %s: %s" % (d.get("number"), d.get("name") or "", state))
    bad, warn = levels.count("bad"), levels.count("warning")
    if bad or warn:
        level, summary = ("bad" if bad else "warning"), t("ck_disks_problem", bad=bad, warn=warn)
    elif levels and all(lv == "unknown" for lv in levels):
        level, summary = "unknown", t("ck_disks_unknown")
    else:
        level, summary = "good", t("ck_disks_good", n=len(levels))
    return Result(level, summary, details, admin_hint=not elevate.is_admin())


def fixed_drives():
    drives = []
    mask = ctypes.windll.kernel32.GetLogicalDrives()
    for i, letter in enumerate(string.ascii_uppercase):
        if mask & (1 << i):
            root = letter + ":\\"
            if ctypes.windll.kernel32.GetDriveTypeW(root) == 3:          # DRIVE_FIXED
                drives.append(root)
    return drives


def space_level(free, total):
    if not total:
        return "good"
    pct = 100 * free / total
    if pct < 5 or free < 3 << 30:
        return "bad"
    if pct < 10 or free < 10 << 30:
        return "warning"
    return "good"


def check_space():
    from benchwise.toolkit import human
    levels, details, low = [], [], []
    for root in fixed_drives():
        try:
            u = shutil.disk_usage(root)
        except OSError:
            continue
        lv = space_level(u.free, u.total)
        levels.append(lv)
        if lv != "good":
            low.append(root[:2])
        details.append(t("ck_space_line", d=root[:2], free=human(u.free), total=human(u.total),
                         pct=round(100 * u.free / u.total) if u.total else 0))
    level = worst(levels)
    return Result(level, t("ck_space_good") if level == "good" else t("ck_space_low", drives=", ".join(low)), details)


def check_crashes():
    from benchwise.toolkit import as_list, powershell_json
    from benchwise.tools import crash
    data = powershell_json(crash.SCRIPT, timeout=180) or {}
    bsod, power, whea = (as_list(data.get(k)) for k in ("bsod", "power", "whea"))
    stops = {b["date"] for b in bsod} | {p["date"] for p in power if p.get("code")}
    plain_power = [p for p in power if not p.get("code")]
    details, dates = [], sorted(stops | {w["date"] for w in whea})
    if plain_power:
        details.append(t("ck_crashes_power", n=len(plain_power)))
    if dates:
        details.append(t("ck_crashes_last", date=dates[-1]))
    if stops or whea:
        level = "bad" if len(stops) >= 3 or whea else "warning"
        return Result(level, t("ck_crashes_found", b=len(stops), w=len(whea)), details)
    return Result("warning" if len(plain_power) >= 3 else "good", t("ck_crashes_good"), details)


def check_drivers():
    from benchwise.toolkit import as_list, powershell_json
    from benchwise.tools import drivers
    data = powershell_json(drivers.SCRIPT, timeout=180) or {}
    problems = [p for p in as_list(data.get("problems")) if p.get("code") != 22]      # 22 = switched off on purpose
    if not problems:
        return Result("good", t("ck_drivers_good"))
    details = ["%s: %s" % (p.get("name"), drivers.problem_text(p.get("code") or 0)) for p in problems[:8]]
    return Result("warning", t("ck_drivers_found", n=len(problems)), details)


def check_updates():
    from benchwise.toolkit import as_list, powershell_json
    from benchwise.tools import update
    import re
    failures = as_list(powershell_json(update.FAILURES, timeout=120))
    store = [f for f in failures if re.search(r"(^|-)[0-9A-Z]{12}-", f.get("update") or "")]   # Store product ids
    failures = [f for f in failures if f not in store]
    if not failures:
        return Result("good", t("ck_updates_good"), [t("ck_updates_store", n=len(store))] if store else [])
    last = max(f.get("date") or "" for f in failures)
    recent = last >= (datetime.date.today() - datetime.timedelta(days=14)).isoformat()
    details = ["%s  %s  %s" % (f.get("date"), update.hresult(f.get("code")), f.get("update")) for f in failures[:5]]
    return Result("warning" if recent else "info", t("ck_updates_found", n=len(failures), date=last[:10]), details)


SECURITY = r"""
$av = @(Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct -ErrorAction SilentlyContinue |
  ForEach-Object { [pscustomobject]@{ name = $_.displayName; state = [int]$_.productState } })
$mp = Get-MpComputerStatus -ErrorAction SilentlyContinue
[pscustomobject]@{ av = $av; defender = $(if ($mp) { [pscustomobject]@{ rt = [bool]$mp.RealTimeProtectionEnabled;
  age = [int]$mp.AntivirusSignatureAge; mode = [string]$mp.AMRunningMode } } else { $null }) } | ConvertTo-Json -Depth 3 -Compress
"""


AV_STATES = {0: "off", 1: "on", 2: "paused", 3: "expired"}


def av_state(state):
    """("on" | "off" | "paused" | "expired", definitions up to date) from Security Center's productState:
    bits 12-15 are the scanner state, bits 4-7 the definitions (0 = up to date)."""
    return AV_STATES.get((state >> 12) & 0xF, "off"), not (state & 0xF0)


def check_security():
    from benchwise.toolkit import as_list, powershell_json
    data = powershell_json(SECURITY, timeout=60) or {}
    products = as_list(data.get("av"))

    def named(state):
        return ", ".join(sorted({p.get("name") or "?" for p in products if av_state(p.get("state") or 0)[0] == state}))
    on = [p for p in products if av_state(p.get("state") or 0)[0] == "on"]
    if not on and (data.get("defender") or {}).get("rt"):
        on = [{"name": "Microsoft Defender", "state": 0x1000}]
    if not on:
        if named("paused"):
            return Result("warning", t("ck_security_paused", names=named("paused")))
        if named("expired"):
            return Result("bad", t("ck_security_expired", names=named("expired")))
        return Result("bad", t("ck_security_none") if not products else t("ck_security_off"))
    names = ", ".join(sorted({p.get("name") or "?" for p in on}))
    if any(not av_state(p.get("state") or 0)[1] for p in on):
        return Result("warning", t("ck_security_old", names=names))
    return Result("good", t("ck_security_good", names=names))


def check_battery():
    from benchwise.toolkit import as_list, powershell_json
    from benchwise.tools import battery
    batteries = as_list(powershell_json(battery.SCRIPT, timeout=60))
    if not batteries:
        return Result("info", t("ck_battery_none"))
    levels, details = [], []
    for b in batteries:
        pct, level = battery.health(b.get("design"), b.get("full"))
        levels.append(level)
        details.append(t("ck_battery_health", pct=pct) if pct is not None else t("ck_battery_unknown"))
    level = worst(levels)
    return Result(level, details[0] if len(details) == 1 else "; ".join(details))


def check_startup():
    from benchwise.tools import startup
    n = sum(1 for p in startup.programs() if p.get("on") is not False)
    if n > 15:
        return Result("warning", t("ck_startup_many", n=n))
    return Result("good" if n <= 8 else "info", t("ck_startup_count", n=n))


def check_junk():
    from benchwise.toolkit import human
    from benchwise.tools import junk
    rows = junk.measure()
    total = sum(r["size"] for r in rows)
    level = "warning" if total >= 20 << 30 else "info" if total >= 2 << 30 else "good"
    return Result(level, t("ck_junk_size", size=human(total)))


def check_network():
    import time
    try:
        socket.getaddrinfo("www.msftconnecttest.com", 80)
        dns = True
    except OSError:
        dns = False
    try:
        t0 = time.perf_counter()
        socket.create_connection(("1.1.1.1", 443), timeout=4).close()
        ms = round((time.perf_counter() - t0) * 1000)
    except OSError:
        return Result("bad", t("ck_network_none"))
    if not dns:
        return Result("warning", t("ck_network_dns"))
    return Result("good" if ms < 150 else "info", t("ck_network_good", ms=ms))


_REBOOT_KEYS = [
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending",
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired",
]


def reboot_pending():
    for path in _REBOOT_KEYS:
        try:
            winreg.CloseKey(winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path))
            return True
        except OSError:
            continue
    return False


def check_restart():
    kernel32 = ctypes.windll.kernel32
    kernel32.GetTickCount64.restype = ctypes.c_ulonglong
    days = int(kernel32.GetTickCount64() // 86_400_000)
    if reboot_pending():
        return Result("warning", t("ck_restart_pending"))
    if days >= 14:
        return Result("info", t("ck_restart_uptime", d=days))
    return Result("good", t("ck_restart_today") if days == 0 else t("ck_restart_good", d=days))


CHECKS = [
    Check("disks", "ck_disks", "pulse", "disk", "disk.health", check_disks),
    Check("space", "ck_space", "pie", "cleanup", "cleanup.space", check_space),
    Check("crashes", "ck_crashes", "bolt", "system", "system.crash", check_crashes),
    Check("drivers", "ck_drivers", "chip", "windows", "windows.drivers", check_drivers),
    Check("updates", "ck_updates", "refresh", "windows", "windows.update", check_updates),
    Check("security", "ck_security", "shield", "windows", "", check_security),
    Check("battery", "ck_battery", "battery", "power", "power.battery", check_battery),
    Check("startup", "ck_startup", "rocket", "windows", "windows.startup", check_startup),
    Check("junk", "ck_junk", "broom", "cleanup", "cleanup.junk", check_junk),
    Check("network", "ck_network", "globe", "network", "network.netdiag", check_network),
    Check("restart", "ck_restart", "moon", "power", "", check_restart),
]


def run_one(check):
    try:
        return check.fn()
    except Exception as ex:                        # one broken check must not stop the others
        return Result("unknown", t("ck_failed", err=str(ex).strip().splitlines()[0][:160] if str(ex).strip() else
                                   type(ex).__name__))


def run_all(progress=lambda check, result: None, checks=None):
    """Run every check at once (most of the time is spent waiting for PowerShell); ``progress`` is called
    from a worker thread as each one finishes.  Returns {check id: Result} in the order of CHECKS."""
    checks = checks or CHECKS
    results = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(run_one, c): c for c in checks}
        for fut in as_completed(futures):
            c = futures[fut]
            results[c.id] = fut.result()
            progress(c, results[c.id])
    return {c.id: results[c.id] for c in checks}


def overall(results):
    """("good" | "warning" | "bad", number of checks that need attention)."""
    attention = [r for r in results.values() if r.level in ("warning", "bad")]
    return worst(r.level for r in attention) if attention else "good", len(attention)


# -- report -------------------------------------------------------------------------------------
_COLORS = {"good": "#16a34a", "info": "#1e88e5", "warning": "#d97706", "bad": "#e5484d", "unknown": "#6b778c"}

i18n.STRINGS.update({
    "ck_report_title": ("PC Checkup report", "Bilgisayar kontrolü raporu"),
    "ck_report_computer": ("Computer", "Bilgisayar"),
    "ck_report_windows": ("Windows", "Windows"),
    "ck_report_date": ("Date", "Tarih"),
    "ck_level_good": ("OK", "İyi"),
    "ck_level_info": ("Note", "Bilgi"),
    "ck_level_warning": ("Attention", "Dikkat"),
    "ck_level_bad": ("Problem", "Sorun"),
    "ck_level_unknown": ("Not checked", "Kontrol edilemedi"),
    "ck_all_good": ("Everything looks good", "Her şey yolunda görünüyor"),
    "ck_attention": ("{n} things need attention", "{n} konu ilgi bekliyor"),
    "ck_attention_one": ("1 thing needs attention", "1 konu ilgi bekliyor"),
})


def headline(results):
    level, n = overall(results)
    return level, (t("ck_all_good") if level == "good" else t("ck_attention_one") if n == 1 else t("ck_attention", n=n))


def windows_name():
    """"Windows 11 (build 26100)": Windows 11 still calls itself 10.0, the build number tells them apart."""
    try:
        build = int(platform.version().split(".")[2])
    except (IndexError, ValueError):
        return "%s %s" % (platform.system(), platform.version())
    return "Windows %s (build %d)" % ("11" if build >= 22000 else "10", build)


def report_html(results, when=None):
    when = when or datetime.datetime.now()
    level, head = headline(results)
    e = html.escape
    rows = []
    for c in CHECKS:
        r = results.get(c.id)
        if r is None:
            continue
        details = "".join("<li>%s</li>" % e(d) for d in r.details)
        rows.append('<div class="row"><span class="chip" style="color:%s;background:%s1f">%s</span>'
                    '<div><h3>%s</h3><p>%s</p>%s</div></div>'
                    % (_COLORS[r.level], _COLORS[r.level], e(t("ck_level_" + r.level)), e(t(c.title_key)),
                       e(r.summary), "<ul>%s</ul>" % details if details else ""))
    return """<!doctype html>
<html lang="%(lang)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<style>
body{margin:0;background:#f3f6fb;color:#1b2536;font:15px/1.5 "Segoe UI",system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:32px 16px}
h1{font-size:26px;margin:0 0 4px} h3{margin:0;font-size:16px} p{margin:2px 0;color:#4a5568}
.meta{color:#6b778c;margin-bottom:20px}
.sum{background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:18px 22px;margin-bottom:16px;font-size:20px;font-weight:600;color:%(color)s}
.row{display:flex;gap:16px;align-items:flex-start;background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;margin-bottom:10px}
.chip{flex:none;min-width:84px;text-align:center;border-radius:10px;padding:2px 10px;font-size:12px;font-weight:600}
ul{margin:6px 0 0;padding-left:18px;color:#4a5568;font-size:13px}
footer{color:#6b778c;font-size:12px;margin-top:20px}
</style></head><body><main>
<h1>%(title)s</h1>
<div class="meta">%(computer)s: %(node)s &middot; %(windows)s: %(win)s &middot; %(date)s: %(when)s</div>
<div class="sum">%(head)s</div>
%(rows)s
<footer>Benchwise %(ver)s</footer>
</main></body></html>
""" % dict(lang=i18n.language(), title=e(t("ck_report_title")), color=_COLORS[level], head=e(head), rows="\n".join(rows),
           computer=e(t("ck_report_computer")), node=e(platform.node()), windows=e(t("ck_report_windows")),
           win=e(windows_name()), date=e(t("ck_report_date")),
           when=when.strftime("%Y-%m-%d %H:%M"), ver=e(__version__))
