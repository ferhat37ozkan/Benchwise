"""System & Memory > Second-hand Check: for buying or selling a used computer.

The automatic checks (benchwise.buycheck) start when the tool opens; the hands-on tests below them are
done by the person, each with a button that opens the matching Benchwise test in its own window, and
marked Works / Problem / Not tested with an optional note.  Everything ends up in one HTML report that
can be shown to the other side.  Nothing on the computer is changed.
"""

from __future__ import annotations

import datetime
import os
from tkinter import filedialog

import customtkinter as ctk

from benchwise.recovery.i18n import t

from .. import art, buycheck, checkup, ui
from ..toolkit import ToolView, kv_grid, note, scroll_body, texts

texts({
    "bc_intro": ("Buying or selling a used computer? The automatic checks run by themselves. Do the tests below "
                 "and mark each one, then save the report to show the other side. Nothing is changed.",
                 "İkinci el bilgisayar mı alıyor ya da satıyorsunuz? Otomatik kontroller kendiliğinden çalışır. "
                 "Aşağıdaki testleri yapıp her birini işaretleyin, sonra raporu kaydedip karşı tarafa gösterin. "
                 "Hiçbir şey değiştirilmez."),
    "bc_limits": ("This is a quick checklist, not an in-depth scan: it gathers what Windows and the hardware "
                  "report and what you test by hand. It does not put the processor, memory or graphics under "
                  "load; for that, use Memory Test and CPU Stress Test.",
                  "Bu hızlı bir kontrol listesidir, kapsamlı bir tarama değildir: Windows'un ve donanımın "
                  "bildirdiklerini ve sizin elle yaptığınız testleri bir araya getirir. İşlemciyi, belleği ve "
                  "ekran kartını yük altında test etmez; bunun için Bellek Testi ve İşlemci Stres Testi'ni kullanın."),
    "bc_running": ("Checking… {done} of {n} done", "Kontrol ediliyor… {n} kontrolün {done} tanesi bitti"),
    "bc_loading": ("Reading…", "Okunuyor…"),
    "bc_waiting": ("Waiting…", "Bekliyor…"),
    "bc_open_test": ("Open the test", "Testi aç"),
    "bc_note_hint": ("Note (optional)", "Not (isteğe bağlı)"),
    "bc_save": ("Save report", "Raporu kaydet"),
    "bc_again": ("Check again", "Yeniden kontrol et"),
    "bc_saved": ("Saved: {path}", "Kaydedildi: {path}"),
    "bc_progress": ("{done} of {n} hands-on tests marked", "{n} elle testin {done} tanesi işaretlendi"),
})

LEVEL_COLOR = {"good": ui.GOOD, "info": ui.ACCENT, "warning": ui.WARN, "bad": ui.BAD, "unknown": ui.MUTED}
MARK_COLOR = {"ok": ui.GOOD, "problem": ui.BAD, "skip": ui.MUTED}


class View(ToolView):
    title_key = "tool_buycheck"

    def fill(self):
        self.results = getattr(self, "results", {})
        self.machine = getattr(self, "machine", None)
        self.marks = getattr(self, "marks", {test.id: ["skip", ""] for test in buycheck.TESTS})
        self.popup = getattr(self, "popup", None)
        self.rows, self.test_rows = {}, {}
        self.save_btn = ui.button(self.head, t("bc_save"), self.save, 140, primary=True)
        self.save_btn.pack(side="right", padx=(8, 0))
        self.again_btn = ui.button(self.head, t("bc_again"), self.start, 170)
        self.again_btn.pack(side="right")
        page = scroll_body(self)

        top = ui.card(page)
        top.pack(fill="x", pady=(0, 12), padx=(0, 6))
        self.headline = ctk.CTkLabel(top, text=" ", font=("Segoe UI Semibold", 20), text_color=ui.TEXT, anchor="w")
        self.headline.pack(fill="x", padx=20, pady=(16, 2))
        self.subline = ctk.CTkLabel(top, text=t("bc_intro"), font=("Segoe UI", 12), text_color=ui.MUTED, anchor="w",
                                    justify="left", wraplength=820)
        self.subline.pack(fill="x", padx=20, pady=(0, 6))
        ctk.CTkLabel(top, text=t("bc_limits"), font=("Segoe UI", 12), text_color=ui.WARN, anchor="w",
                     justify="left", wraplength=820).pack(fill="x", padx=20, pady=(0, 16))

        ident = ui.card(page, t("bc_identity"))
        ident.pack(fill="x", pady=(0, 12), padx=(0, 6))
        self.ident_box = ctk.CTkFrame(ident, fg_color="transparent")
        self.ident_box.pack(fill="x")
        self.show_identity(self.machine)

        self.section(page, t("bc_auto"))
        for c in buycheck.CHECKS:
            self.rows[c.id] = self.check_row(page, c)
        self.section(page, t("bc_manual"))
        for test in buycheck.TESTS:
            self.test_rows[test.id] = self.test_row(page, test)

        if self.results:
            for c in buycheck.CHECKS:
                if c.id in self.results:
                    self.show_result(c, self.results[c.id])
            self.update_headline()
        else:
            self.after(200, self.start)

    def section(self, parent, title):
        ctk.CTkLabel(parent, text=title, font=("Segoe UI Semibold", 16), text_color=ui.TEXT, anchor="w").pack(
            fill="x", pady=(8, 8))

    def tile(self, box, icon, color):
        pil = art.tile(icon, color, 80)
        ctk.CTkLabel(box, text="", image=ctk.CTkImage(light_image=pil, dark_image=pil, size=(40, 40))).pack(
            side="left", padx=(16, 14), pady=14, anchor="n")

    # -- identity ---------------------------------------------------------------------------------------
    def show_identity(self, info):
        for w in self.ident_box.winfo_children():
            w.destroy()
        if info is None:
            note(self.ident_box, t("bc_loading"))
        elif isinstance(info, Exception):
            note(self.ident_box, str(info), color=ui.BAD)
        else:
            kv_grid(self.ident_box, buycheck.identity_rows(info))

    # -- automatic checks -------------------------------------------------------------------------------
    def check_row(self, parent, c):
        box = ui.card(parent)
        box.pack(fill="x", pady=(0, 8), padx=(0, 6))
        self.tile(box, c.icon, c.color)
        right = ctk.CTkFrame(box, fg_color="transparent")
        right.pack(side="right", padx=(8, 16), pady=14, anchor="n")
        chip = ctk.CTkLabel(right, text=t("bc_waiting"), font=("Segoe UI Semibold", 11), text_color=ui.MUTED,
                            fg_color=ui.KEY, corner_radius=10, height=22, padx=10)
        chip.pack(side="left")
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

    def start(self):
        if self.jobs:
            return
        self.results = {}
        for r in self.rows.values():
            r["chip"].configure(text=t("bc_waiting"), text_color=ui.MUTED, fg_color=ui.KEY)
            r["summary"].configure(text=" ", text_color=ui.MUTED)
            r["details"].pack_forget()
        self.again_btn.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        self.headline.configure(text=t("bc_running", done=0, n=len(buycheck.CHECKS)), text_color=ui.TEXT)
        if self.machine is None or isinstance(self.machine, Exception):
            from . import sysinfo
            self.run(sysinfo.collect, self.got_info)

        def progress(c, res):
            self.post(self.one_done, c, res)
        self.run(lambda: checkup.run_all(progress, checks=buycheck.CHECKS), self.finished)

    def got_info(self, info):
        self.machine = info
        self.show_identity(info)

    def one_done(self, c, res):
        self.results[c.id] = res
        self.show_result(c, res)
        self.headline.configure(text=t("bc_running", done=len(self.results), n=len(buycheck.CHECKS)))

    def finished(self, results):
        if isinstance(results, dict):
            self.results = results
        elif isinstance(results, Exception):
            self.headline.configure(text=t("ck_failed", err=results), text_color=ui.BAD)
        self.again_btn.configure(state="normal")
        self.save_btn.configure(state="normal")
        self.update_headline()

    def update_headline(self):
        if self.jobs and len(self.results) < len(buycheck.CHECKS):
            return
        level, head, _ = buycheck.summary(self.results, self.marks_now())
        self.headline.configure(text=head, text_color=LEVEL_COLOR[level])
        done = sum(1 for state, _ in self.marks.values() if state != "skip")
        self.subline.configure(text=t("bc_progress", done=done, n=len(buycheck.TESTS)))

    # -- hands-on tests ---------------------------------------------------------------------------------
    def test_row(self, parent, test):
        box = ui.card(parent)
        box.pack(fill="x", pady=(0, 8), padx=(0, 6))
        self.tile(box, test.icon, test.color)
        body = ctk.CTkFrame(box, fg_color="transparent")
        body.pack(side="left", fill="x", expand=True, pady=12, padx=(0, 16))
        ctk.CTkLabel(body, text=t(test.title_key), font=("Segoe UI Semibold", 14), text_color=ui.TEXT,
                     anchor="w").pack(fill="x")
        ctk.CTkLabel(body, text=t(test.how_key), font=("Segoe UI", 12), text_color=ui.MUTED, anchor="w",
                     justify="left", wraplength=700).pack(fill="x")
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", pady=(8, 0))
        labels = {state: t("bc_mark_" + state) for state in buycheck.MARKS}
        state, text = self.marks[test.id]
        seg = ctk.CTkSegmentedButton(row, values=[labels[s] for s in buycheck.MARKS], font=("Segoe UI", 12),
                                     fg_color=ui.KEY, unselected_color=ui.KEY, unselected_hover_color=ui.HOVER,
                                     text_color=ui.TEXT, height=30,
                                     command=lambda label, tid=test.id, lab=labels: self.mark(tid, lab, label))
        seg.set(labels[state])
        seg.pack(side="left")
        if test.tool:
            ui.button(row, t("bc_open_test") + "  ›", lambda tool=test.tool: self.open_test(tool), 120).pack(
                side="left", padx=(10, 0))
        var = ctk.StringVar(value=text)
        var.trace_add("write", lambda *_, tid=test.id, v=var: self.marks[tid].__setitem__(1, v.get().strip()))
        ctk.CTkEntry(row, textvariable=var, placeholder_text=t("bc_note_hint"), fg_color=ui.BG, border_color=ui.BORDER,
                     text_color=ui.TEXT, height=30).pack(side="left", fill="x", expand=True, padx=(10, 0))
        self.paint_mark(seg, state)
        return {"seg": seg}

    def paint_mark(self, seg, state):
        color = MARK_COLOR[state]
        seg.configure(selected_color=color, selected_hover_color=color,
                      text_color=ui.ON_GOOD if state != "skip" else ui.TEXT)

    def mark(self, tid, labels, label):
        state = next(s for s, lab in labels.items() if lab == label)
        self.marks[tid][0] = state
        self.paint_mark(self.test_rows[tid]["seg"], state)
        self.update_headline()

    def marks_now(self):
        return {tid: (state, text) for tid, (state, text) in self.marks.items()}

    def open_test(self, tool_id):
        """Open a Benchwise test in its own window, so this list stays where it is."""
        from ..registry import find_tool
        _, tool = find_tool(tool_id)
        if tool is None or not tool.ready:
            return
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.destroy()
        main = self.winfo_toplevel()
        win = ctk.CTkToplevel(main)
        win.title("Benchwise - " + t(tool.key))
        win.configure(fg_color=ui.BG)
        win.geometry("1060x760+%d+%d" % (main.winfo_rootx() + 40, main.winfo_rooty() + 40))
        win.transient(main)
        view = tool.view(win)
        view.pack(fill="both", expand=True)
        win.after(250, lambda: win.winfo_exists() and (win.lift(), win.focus_force()))
        self.popup = win

    def busy(self):
        if self.popup is not None and self.popup.winfo_exists():
            views = [w for w in self.popup.winfo_children() if isinstance(w, ToolView)]
            if any(v.busy() for v in views):
                return True
        return self.jobs > 0

    # -- report -----------------------------------------------------------------------------------------
    def save(self):
        ident = buycheck.identity_rows(self.machine) if isinstance(self.machine, dict) else []
        name = "Benchwise-second-hand-%s.html" % datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
        path = filedialog.asksaveasfilename(title=t("bc_save"), defaultextension=".html", initialfile=name,
                                            filetypes=[("HTML", "*.html")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            f.write(buycheck.report_html(ident, self.results, self.marks_now()))
        self.subline.configure(text=t("bc_saved", path=path))
        try:
            os.startfile(path)
        except OSError:
            pass
