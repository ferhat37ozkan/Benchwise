"""Colours and small building blocks shared by the Benchwise window and its tools.

Two looks: "light" (the default: white cards on a pale blue-grey page, pastel icon tiles, pill
buttons) and "dark" (the original).  The choice is read from the settings once, when this module is first
imported, because every module takes its colours from here at import time; changing it in
Settings restarts the program.  Every colour a tool uses must come from this module.
"""

from __future__ import annotations

import customtkinter as ctk


def _theme():
    try:
        from . import settings
        return "dark" if settings.get("theme") == "dark" else "light"      # light unless dark was chosen
    except Exception:
        return "light"


THEME = _theme()
LIGHT = THEME == "light"

_PALETTES = {
    "dark": dict(
        BG="#0f1420", CARD="#182033", CARD_HOVER="#1d2740", BORDER="#263149",
        TEXT="#e8ecf4", MUTED="#8b96ad", ACCENT="#2f7cf6", ACCENT_HOVER="#2467d3",
        GOOD="#3ecf8e", WARN="#f5b84b", BAD="#f26d6d",
        HOVER="#33405c",        # hover of neutral buttons, scrollbar thumbs
        SELECT="#22304d",       # selected row in tables
        SUNKEN="#0b101a",       # drawing areas (mouse test)
        KEY="#222c42",          # empty cells: keyboard keys, surface map
        FAINT="#5b657a",        # disabled text, empty-graph text
        GOOD_DIM="#1f7a4a",     # done / fast cells
        GOOD_TINT="#173d2e",    # background of a green status chip
        ON_GOOD="#06210f",      # text on a green button
        GRAPH_FILL="#1b3358",   # area under a line graph
        TRAIL="#3a4a6b",        # mouse trail
        HEAD="#ffffff",         # bold head lines in logs
        CHIP="#0f1420",         # background of small badges on cards
        SHIMMER=((0x1f, 0x27, 0x3a), (0x33, 0x40, 0x5e)),
    ),
    "light": dict(
        BG="#f3f6fb", CARD="#ffffff", CARD_HOVER="#f7faff", BORDER="#e2e8f0",
        TEXT="#1b2536", MUTED="#6b778c", ACCENT="#1e88e5", ACCENT_HOVER="#1873c4",
        GOOD="#16a34a", WARN="#d97706", BAD="#e5484d",
        HOVER="#e8eef6",
        SELECT="#e3effd",
        SUNKEN="#f6f8fc",
        KEY="#edf1f7",
        FAINT="#a0aabb",
        GOOD_DIM="#86d9a8",
        GOOD_TINT="#e3f6ea",
        ON_GOOD="#ffffff",
        GRAPH_FILL="#dbeafe",
        TRAIL="#9db6dc",
        HEAD="#1b2536",
        CHIP="#eef3fa",
        SHIMMER=((0xe9, 0xee, 0xf5), (0xf7, 0xf9, 0xfc)),
    ),
}
_P = _PALETTES[THEME]
BG, CARD, CARD_HOVER, BORDER = _P["BG"], _P["CARD"], _P["CARD_HOVER"], _P["BORDER"]
TEXT, MUTED, ACCENT, ACCENT_HOVER = _P["TEXT"], _P["MUTED"], _P["ACCENT"], _P["ACCENT_HOVER"]
GOOD, WARN, BAD = _P["GOOD"], _P["WARN"], _P["BAD"]
HOVER, SELECT, SUNKEN, KEY, FAINT = _P["HOVER"], _P["SELECT"], _P["SUNKEN"], _P["KEY"], _P["FAINT"]
GOOD_DIM, GOOD_TINT, ON_GOOD, GRAPH_FILL = _P["GOOD_DIM"], _P["GOOD_TINT"], _P["ON_GOOD"], _P["GRAPH_FILL"]
TRAIL, HEAD, CHIP = _P["TRAIL"], _P["HEAD"], _P["CHIP"]
LEVEL = {"good": GOOD, "warning": WARN, "bad": BAD, "unknown": MUTED, "info": ACCENT}
RADIUS = 14 if LIGHT else 12            # cards
BTN_RADIUS = 18 if LIGHT else 6         # light: pill buttons
# light look: a slate knob, so the switch stands out on a white bar (a white knob melts into it)
SWITCH = dict(fg_color="#d5dde8", button_color="#475569", button_hover_color="#334155") if LIGHT else {}


# neutral (secondary) buttons drawn by hand: grey blocks in the dark look, white outlined pills in the light one
NEUTRAL = (dict(fg_color=CARD, hover_color=HOVER, border_width=1, border_color=BORDER, corner_radius=BTN_RADIUS)
           if LIGHT else dict(fg_color=BORDER, hover_color=HOVER))
# segmented buttons share one text colour for every segment, so the light look keeps white text on a mid grey
SEGMENT = (dict(fg_color="#aab5c6", unselected_color="#aab5c6", unselected_hover_color="#98a4b7",
                selected_color=ACCENT, selected_hover_color=ACCENT_HOVER, text_color="#ffffff") if LIGHT
           else dict(selected_color=ACCENT, unselected_color=CARD))


def switch_ring(switch, on):
    """Kept for callers; the slate knob needs no ring."""


def pill_body(pill):
    """The contents of a rounded status bar sit in an inner frame kept clear of the bar's
    outline, so labels and switches do not paint over it (the bar would look cut into pieces)."""
    body = ctk.CTkFrame(pill, fg_color="transparent")
    body.pack(padx=9, pady=4) if LIGHT else body.pack(padx=4, pady=2)
    return body


def tint(color, amount=0.88, base="#ffffff"):
    """``color`` mixed with ``base`` (white by default): the pastel background of an icon or chip."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def _fast_scrollbars():
    """customtkinter's scrollbar calls update_idletasks() at the end of every redraw, which forces a layout
    pass of the whole window, and it redraws on every set() even when nothing moved.  A page with a few
    tables then spends most of its build time in those passes, and a window being resized redraws in
    steps.  Tk draws the canvas on its own at the next idle moment, so the forced pass is dropped, and an
    unchanged position is not drawn again."""
    cls = ctk.CTkScrollbar
    if getattr(cls, "_benchwise_fast", False):
        return
    draw, set_ = cls._draw, cls.set

    def _draw(self, no_color_updates=False):
        canvas = self._canvas
        canvas.update_idletasks = lambda: None          # instance attribute: hides the method for this call
        try:
            return draw(self, no_color_updates)
        finally:
            del canvas.update_idletasks

    def set(self, start_value, end_value):
        value = (float(start_value), float(end_value))
        if getattr(self, "_benchwise_last", None) == value:
            return
        self._benchwise_last = value
        set_(self, start_value, end_value)

    cls._draw, cls.set, cls._benchwise_fast = _draw, set, True


_fast_scrollbars()


# -- skeletons: grey "ghost" bars where content will appear --------------------------------------
# A light wave runs across them from left to right, as on web pages: every bar takes its shade from a
# sine wave of time and of its x position on screen, redrawn ~30 times a second.  The bars are plain Tk
# frames, so a frame costs one colour change per bar, and only for bars whose shade actually moved.
GHOST_BASE, GHOST_LIGHT = _P["SHIMMER"]
SHIMMER_PERIOD = 1.5          # seconds for one wave to pass a point
SHIMMER_WAVE = 700            # wave length on screen, in pixels
_STEPS = 24
_SHADES = ["#%02x%02x%02x" % tuple(round(a + (b - a) * k / (_STEPS - 1)) for a, b in zip(GHOST_BASE, GHOST_LIGHT))
           for k in range(_STEPS)]
_ghosts = {}                   # bar -> [x on screen or None, current shade index]
_pulse = {"on": False, "xs_at": 0.0}


def ghost(parent, width, height=10, bg=CARD, **pack):
    """A ghost bar ``width`` x ``height`` (unscaled px) packed into ``parent``.  Plain Tk frames: cheap
    to create and to recolour, so a page full of them costs nothing.  The shimmer runs on all of them."""
    import tkinter as tk
    k = ctk.ScalingTracker.get_widget_scaling(parent)
    bar = tk.Frame(parent, width=round(width * k), height=round(height * k), bg=_SHADES[0], bd=0,
                   highlightthickness=0)
    pady = pack.pop("pady", 3)
    bar.pack(anchor=pack.pop("anchor", "w"), pady=_scaled(pady, k), padx=_scaled(pack.pop("padx", 0), k), **pack)
    _ghosts[bar] = [None, 0]
    if not _pulse["on"]:
        _pulse["on"] = True
        bar.after(33, _tick, bar.winfo_toplevel())
    return bar


def _scaled(v, k):
    return tuple(round(x * k) for x in v) if isinstance(v, tuple) else round(v * k)


def _tick(top):
    import math
    import time
    for bar in [b for b in _ghosts if not b.winfo_exists()]:
        del _ghosts[bar]
    if not _ghosts or not top.winfo_exists():
        _pulse["on"] = False
        _ghosts.clear()
        return
    now = time.monotonic()
    if now - _pulse["xs_at"] > 0.5:                 # positions change only on layout / scroll
        _pulse["xs_at"] = now
        left = top.winfo_rootx()
        for bar, st in _ghosts.items():
            st[0] = bar.winfo_rootx() - left if bar.winfo_ismapped() else None
    for bar, st in _ghosts.items():
        if st[0] is None:
            continue
        phase = now / SHIMMER_PERIOD - st[0] / SHIMMER_WAVE
        level = (1 - math.cos(2 * math.pi * phase)) / 2           # 0..1, smooth
        idx = round(level ** 2 * (_STEPS - 1))                    # squared: a narrower, brighter crest
        if idx != st[1]:
            st[1] = idx
            bar.configure(bg=_SHADES[idx])
    top.after(33, _tick, top)


def ghost_card(parent, rows=4, title=True, **pack):
    """A card-shaped skeleton: a title bar and ``rows`` label / value bars."""
    import tkinter as tk
    c = card(parent)
    c.pack(fill="x", **({"pady": (0, 8)} | pack))
    k = ctk.ScalingTracker.get_widget_scaling(parent)
    inner = tk.Frame(c, bg=CARD, bd=0, highlightthickness=0)
    inner.pack(fill="x", padx=round(16 * k), pady=round(12 * k))
    if title:
        ghost(inner, 150, 14, pady=(0, 10))
    for i in range(rows):
        row = tk.Frame(inner, bg=CARD, bd=0, highlightthickness=0)
        row.pack(fill="x")
        ghost(row, 90 + (i * 23) % 40, side="left", padx=(0, 24))
        ghost(row, 120 + (i * 47) % 110, side="left")
    return c


def card(parent, title=None, **kw):
    frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=RADIUS, border_width=1, border_color=BORDER, **kw)
    if title:
        ctk.CTkLabel(frame, text=title, font=("Segoe UI Semibold", 14), text_color=TEXT, anchor="w").pack(
            fill="x", padx=18, pady=(12, 6))
    return frame


def button(parent, text, command, width=110, primary=False, **kw):
    if primary:
        return ctk.CTkButton(parent, text=text, command=command, width=width, height=34, fg_color=ACCENT,
                             hover_color=ACCENT_HOVER, font=("Segoe UI Semibold", 12),
                             corner_radius=BTN_RADIUS, **kw)
    return ctk.CTkButton(parent, text=text, command=command, width=width, height=30, fg_color=CARD,
                         hover_color=HOVER if LIGHT else BORDER, border_width=1, border_color=BORDER, text_color=TEXT,
                         corner_radius=BTN_RADIUS, **kw)


def tool_header(parent, title, subtitle=None):
    """Title row of a tool screen; returns the frame so the tool can add buttons on the right."""
    head = ctk.CTkFrame(parent, fg_color=BG)
    head.pack(fill="x")
    ctk.CTkLabel(head, text=title, font=("Segoe UI Semibold", 22), text_color=TEXT).pack(side="left")
    if subtitle:
        ctk.CTkLabel(parent, text=subtitle, font=("Segoe UI", 12), text_color=MUTED, anchor="w").pack(
            fill="x", pady=(0, 10))
    return head
