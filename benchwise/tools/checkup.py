"""System & Memory > PC Checkup: runs every read-only check at once (benchwise.checkup) and shows one
line per check with its verdict, the details, and a button to the tool that explains more.  The result
can be saved as an HTML report."""

from __future__ import annotations

import datetime
import os
from tkinter import filedialog

import customtkinter as ctk

from benchwise.recovery.i18n import t

from .. import art, checkup, elevate, ui
from ..toolkit import ToolView, scroll_body, texts

texts({
    "ck_start": ("Start the checkup", "Kontrolü başlat"),
    "ck_again": ("Check again", "Yeniden kontrol et"),
    "ck_save": ("Save report", "Raporu kaydet"),
    "ck_saved": ("Saved: {path}", "Kaydedildi: {path}"),
    "ck_running": ("Checking… {done} of {n} done", "Kontrol ediliyor… {n} kontrolün {done} tanesi bitti"),
    "ck_waiting": ("Waiting…", "Bekliyor…"),
    "ck_open": ("Open", "Aç"),
    "ck_intro": ("Looks at disks, free space, crashes, drivers, updates, virus protection, battery, startup "
                 "programs, junk files, the internet connection and pending restarts. Nothing is changed.",
                 "Diskler, boş alan, çökmeler, sürücüler, güncellemeler, virüs koruması, pil, başlangıç "
                 "programları, gereksiz dosyalar, internet bağlantısı ve bekleyen yeniden başlatmalara bakar. "
                 "Hiçbir şey değiştirilmez."),
    "ck_admin": ("Some figures can only be read as administrator.", "Bazı bilgiler yalnızca yönetici olarak okunabilir."),
    "ck_admin_btn": ("Restart as administrator", "Yönetici olarak yeniden başlat"),
    "ck_took": ("Finished in {s} s", "{s} saniyede bitti"),
})

LEVEL_COLOR = {"good": ui.GOOD, "info": ui.ACCENT, "warning": ui.WARN, "bad": ui.BAD, "unknown": ui.MUTED}


class View(ToolView):
    title_key = "tool_checkup"

    def fill(self):
        self.results = getattr(self, "results", {})
        self.rows = {}
        self.save_btn = ui.button(self.head, t("ck_save"), self.save, 140)
        self.save_btn.pack(side="right", padx=(8, 0))
        self.start_btn = ui.button(self.head, t("ck_again") if self.results else t("ck_start"), self.start, 170,
                                   primary=True)
        self.start_btn.pack(side="right")
        page = scroll_body(self)
        top = ui.card(page)
        top.pack(fill="x", pady=(0, 12), padx=(0, 6))
        self.headline = ctk.CTkLabel(top, text=t("ck_start"), font=("Segoe UI Semibold", 20), text_color=ui.TEXT,
                                     anchor="w")
        self.headline.pack(fill="x", padx=20, pady=(16, 2))
        self.subline = ctk.CTkLabel(top, text=t("ck_intro"), font=("Segoe UI", 12), text_color=ui.MUTED, anchor="w",
                                    justify="left", wraplength=820)
        self.subline.pack(fill="x", padx=20)
        self.bar = ctk.CTkProgressBar(top, height=8, corner_radius=4, fg_color=ui.KEY, progress_color=ui.ACCENT)
        self.bar.set(0)
        self.bar.pack(fill="x", padx=20, pady=(12, 16))
        self.admin_row = ctk.CTkFrame(top, fg_color="transparent")
        for c in checkup.CHECKS:
            self.rows[c.id] = self.row(page, c)
        if self.results:
            for c in checkup.CHECKS:
                if c.id in self.results:
                    self.show_result(c, self.results[c.id])
            self.finished(None)
        else:
            self.save_btn.configure(state="disabled")
            self.after(200, self.start)

    # -- one line per check -------------------------------------------------------------------------
    def row(self, parent, c):
        box = ui.card(parent)
        box.pack(fill="x", pady=(0, 8), padx=(0, 6))
        pil = art.tile(c.icon, c.color, 80)
        ctk.CTkLabel(box, text="", image=ctk.CTkImage(light_image=pil, dark_image=pil, size=(40, 40))).pack(
            side="left", padx=(16, 14), pady=14, anchor="n")
        right = ctk.CTkFrame(box, fg_color="transparent")
        right.pack(side="right", padx=(8, 16), pady=14, anchor="n")
        chip = ctk.CTkLabel(right, text=t("ck_waiting"), font=("Segoe UI Semibold", 11), text_color=ui.MUTED,
                            fg_color=ui.KEY, corner_radius=10, height=22, padx=10)
        chip.pack(side="left")
        if c.tool:
            ui.button(right, t("ck_open") + "  ›", lambda tool=c.tool: self.open_tool(tool), 80).pack(
                side="left", padx=(10, 0))
        text = ctk.CTkFrame(box, fg_color="transparent")
        text.pack(side="left", fill="x", expand=True, pady=12)
        ctk.CTkLabel(text, text=t(c.title_key), font=("Segoe UI Semibold", 14), text_color=ui.TEXT, anchor="w").pack(
            fill="x")
        summary = ctk.CTkLabel(text, text=" ", font=("Segoe UI", 12), text_color=ui.MUTED, anchor="w", justify="left",
                               wraplength=640)
        summary.pack(fill="x")
        details = ctk.CTkLabel(text, text="", font=("Segoe UI", 11), text_color=ui.MUTED, anchor="w", justify="left",
                               wraplength=640)
        return {"chip": chip, "summary": summary, "details": details}

    def reset_row(self, cid):
        r = self.rows[cid]
        r["chip"].configure(text=t("ck_waiting"), text_color=ui.MUTED, fg_color=ui.KEY)
        r["summary"].configure(text=" ", text_color=ui.MUTED)
        r["details"].pack_forget()

    def show_result(self, c, res):
        r = self.rows.get(c.id)
        if r is None:
            return
        color = LEVEL_COLOR.get(res.level, ui.MUTED)
        r["chip"].configure(text=t("ck_level_" + res.level), text_color=color, fg_color=ui.tint(color, 0.86))
        r["summary"].configure(text=res.summary, text_color=color if res.level in ("warning", "bad") else ui.TEXT)
        if res.details:
            r["details"].configure(text="\n".join(res.details))
            r["details"].pack(fill="x", pady=(2, 0))
        else:
            r["details"].pack_forget()

    # -- running ----------------------------------------------------------------------------------
    def start(self):
        if self.busy():
            return
        self.results = {}
        self.started = datetime.datetime.now()
        for c in checkup.CHECKS:
            self.reset_row(c.id)
        self.start_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        self.bar.set(0)
        self.admin_row.pack_forget()
        self.subline.configure(text=t("ck_intro"))
        self.subline.pack_configure(pady=(0, 0))
        self.bar.pack(fill="x", padx=20, pady=(12, 16))
        self.progress_text(0)

        def progress(c, res):
            self.post(self.one_done, c, res)
        self.run(lambda: checkup.run_all(progress), self.finished)

    def progress_text(self, done):
        n = len(checkup.CHECKS)
        self.headline.configure(text=t("ck_running", done=done, n=n), text_color=ui.TEXT)
        self.bar.set(done / n)

    def one_done(self, c, res):
        self.results[c.id] = res
        self.show_result(c, res)
        self.progress_text(len(self.results))

    def finished(self, results):
        if isinstance(results, Exception):
            self.headline.configure(text=t("ck_failed", err=results), text_color=ui.BAD)
        elif isinstance(results, dict):
            self.results = results
        self.start_btn.configure(state="normal", text=t("ck_again"))
        if not self.results:
            return
        self.save_btn.configure(state="normal")
        level, text = checkup.headline(self.results)
        self.headline.configure(text=text, text_color=LEVEL_COLOR[level])
        self.bar.pack_forget()
        self.subline.pack_configure(pady=(0, 16))
        if getattr(self, "started", None):
            secs = max(1, round((datetime.datetime.now() - self.started).total_seconds()))
            self.subline.configure(text=t("ck_took", s=secs))
        if any(r.admin_hint for r in self.results.values()) and not elevate.is_admin():
            for w in self.admin_row.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.admin_row, text=t("ck_admin"), font=("Segoe UI", 12), text_color=ui.MUTED).pack(
                side="left")
            ui.button(self.admin_row, t("ck_admin_btn"), self.as_admin, 210).pack(side="left", padx=(12, 0))
            self.admin_row.pack(fill="x", padx=20, pady=(0, 14))

    # -- actions -----------------------------------------------------------------------------------
    def open_tool(self, tool_id):
        shell = self.winfo_toplevel()
        if hasattr(shell, "open_tool_id"):
            shell.open_tool_id(tool_id)

    def as_admin(self):
        from ..registry import find_tool
        shell = self.winfo_toplevel()
        cat, tool = find_tool("system.checkup")
        if hasattr(shell, "ask_admin") and tool is not None:
            shell.ask_admin(tool)

    def save(self):
        if not self.results:
            return
        name = "Benchwise-checkup-%s.html" % datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
        path = filedialog.asksaveasfilename(title=t("ck_save"), defaultextension=".html", initialfile=name,
                                            filetypes=[("HTML", "*.html")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            f.write(checkup.report_html(self.results))
        self.subline.configure(text=t("ck_saved", path=path))
        try:
            os.startfile(path)
        except OSError:
            pass
