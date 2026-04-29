"""
ANANTA - THE CLOCK
A complete clock application with World Clock, Timer, Alarm, and Stopwatch.
Requires: Python 3.x with tkinter (built-in), and optionally pygame for alarm sounds.

Install optional dependency:
    pip install pygame

Run:
    python ananta_clock.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import time
import math
import threading
import datetime
import pytz
import json
import os
from pathlib import Path

# ─── Try importing pygame for alarm sounds ───────────────────────────────────
try:
    import pygame
    pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

# ─── Timezone data ────────────────────────────────────────────────────────────
TIMEZONES = {
    "Africa": [
        "Africa/Abidjan", "Africa/Accra", "Africa/Addis_Ababa", "Africa/Algiers",
        "Africa/Cairo", "Africa/Casablanca", "Africa/Johannesburg", "Africa/Lagos",
        "Africa/Nairobi", "Africa/Tripoli", "Africa/Tunis",
    ],
    "Americas": [
        "America/Anchorage", "America/Bogota", "America/Buenos_Aires",
        "America/Chicago", "America/Denver", "America/Halifax", "America/Lima",
        "America/Los_Angeles", "America/Mexico_City", "America/New_York",
        "America/Phoenix", "America/Santiago", "America/Sao_Paulo",
        "America/Toronto", "America/Vancouver",
    ],
    "Asia": [
        "Asia/Baghdad", "Asia/Bangkok", "Asia/Calcutta", "Asia/Colombo",
        "Asia/Dhaka", "Asia/Dubai", "Asia/Hong_Kong", "Asia/Jakarta",
        "Asia/Karachi", "Asia/Kathmandu", "Asia/Kolkata", "Asia/Kuala_Lumpur",
        "Asia/Kuwait", "Asia/Manila", "Asia/Muscat", "Asia/Riyadh",
        "Asia/Seoul", "Asia/Shanghai", "Asia/Singapore", "Asia/Taipei",
        "Asia/Tehran", "Asia/Tokyo", "Asia/Yerevan",
    ],
    "Atlantic": [
        "Atlantic/Azores", "Atlantic/Bermuda", "Atlantic/Canary",
        "Atlantic/Cape_Verde", "Atlantic/Madeira", "Atlantic/Reykjavik",
    ],
    "Australia": [
        "Australia/Adelaide", "Australia/Brisbane", "Australia/Darwin",
        "Australia/Hobart", "Australia/Melbourne", "Australia/Perth",
        "Australia/Sydney",
    ],
    "Europe": [
        "Europe/Amsterdam", "Europe/Athens", "Europe/Belgrade", "Europe/Berlin",
        "Europe/Brussels", "Europe/Budapest", "Europe/Copenhagen",
        "Europe/Dublin", "Europe/Helsinki", "Europe/Istanbul",
        "Europe/Kyiv", "Europe/Lisbon", "Europe/London", "Europe/Madrid",
        "Europe/Moscow", "Europe/Oslo", "Europe/Paris", "Europe/Prague",
        "Europe/Rome", "Europe/Sofia", "Europe/Stockholm", "Europe/Vienna",
        "Europe/Warsaw", "Europe/Zurich",
    ],
    "Pacific": [
        "Pacific/Auckland", "Pacific/Fiji", "Pacific/Guam", "Pacific/Honolulu",
        "Pacific/Midway", "Pacific/Noumea", "Pacific/Port_Moresby",
        "Pacific/Tahiti",
    ],
    "UTC": ["UTC"],
}

# ─── Color Themes ─────────────────────────────────────────────────────────────
DARK_THEME = {
    "bg":           "#0d1117",
    "surface":      "#161b22",
    "surface2":     "#1c2128",
    "border":       "#30363d",
    "accent":       "#00e5c8",
    "accent2":      "#00b8a0",
    "text":         "#e6edf3",
    "subtext":      "#8b949e",
    "danger":       "#c0392b",
    "danger_bg":    "#3d1515",
    "success":      "#2ecc71",
    "card":         "#1c2128",
    "tab_inactive": "#21262d",
    "tab_active":   "#00e5c8",
    "tab_text":     "#e6edf3",
    "tab_text_act": "#0d1117",
    "hand_hour":    "#ffffff",
    "hand_min":     "#00e5c8",
    "hand_sec":     "#ff6b6b",
}

LIGHT_THEME = {
    "bg":           "#f5f7fa",
    "surface":      "#ffffff",
    "surface2":     "#edf0f5",
    "border":       "#c8d0de",
    "accent":       "#0a4d7c",
    "accent2":      "#0f588d",
    "text":         "#111827",
    "subtext":      "#d7dce7",
    "danger":       "#dc2626",
    "danger_bg":    "#fef2f2",
    "success":      "#16a34a",
    "card":         "#ffffff",
    "tab_inactive": "#e4e9f2",
    "tab_active":   "#0077cc",
    "tab_text":     "#828892",
    "tab_text_act": "#ffffff",
    "hand_hour":    "#1f2937",
    "hand_min":     "#0077cc",
    "hand_sec":     "#dc2626",
}


# ─── Alarm Sound Generator ────────────────────────────────────────────────────
def generate_beep_sound(frequency=880, duration=0.3, volume=0.7, style="classic"):
    """Generate alarm sound using pygame if available, else use system bell."""
    if not PYGAME_AVAILABLE:
        return None
    import array, math as _math
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    buf = array.array('h', [0] * n_samples)
    for i in range(n_samples):
        t = i / sample_rate
        if style == "classic":
            val = _math.sin(2 * _math.pi * frequency * t)
        elif style == "digital":
            val = 1.0 if _math.sin(2 * _math.pi * frequency * t) > 0 else -1.0
        elif style == "soft":
            envelope = _math.sin(_math.pi * t / duration)
            val = _math.sin(2 * _math.pi * frequency * t) * envelope
        elif style == "urgent":
            f = frequency * (1 + 0.1 * _math.sin(2 * _math.pi * 8 * t))
            val = _math.sin(2 * _math.pi * f * t)
        else:
            val = _math.sin(2 * _math.pi * frequency * t)
        buf[i] = int(val * 32767 * volume)
    sound = pygame.sndarray.make_sound(buf)
    return sound

ALARM_STYLES = {
    "Classic Bell":  {"frequency": 880,  "duration": 0.4, "style": "classic"},
    "Digital Beep":  {"frequency": 1000, "duration": 0.2, "style": "digital"},
    "Soft Chime":    {"frequency": 660,  "duration": 0.6, "style": "soft"},
    "Urgent Alert":  {"frequency": 1200, "duration": 0.3, "style": "urgent"},
    "Low Tone":      {"frequency": 440,  "duration": 0.5, "style": "classic"},
}


# ═════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═════════════════════════════════════════════════════════════════════════════
class AnantaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ANANTA — THE CLOCK")
        self.geometry("1100x720")
        self.minsize(900, 600)
        self.configure(bg=DARK_THEME["bg"])

        self.theme = DARK_THEME
        self.is_dark = True
        self._alarm_ringing = False
        self._alarm_thread = None
        self.world_clocks = [("Asia/Kolkata", "Local Time")]  # default

        self._build_fonts()
        self._build_ui()
        self._show_tab("world")

    # ── Fonts ─────────────────────────────────────────────────────────────────
    def _build_fonts(self):
        self.font_brand   = tkfont.Font(family="Courier New", size=22, weight="bold")
        self.font_sub     = tkfont.Font(family="Courier New", size=10)
        self.font_tab     = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.font_big     = tkfont.Font(family="Courier New", size=52, weight="bold")
        self.font_medium  = tkfont.Font(family="Courier New", size=28, weight="bold")
        self.font_small   = tkfont.Font(family="Helvetica", size=11)
        self.font_label   = tkfont.Font(family="Helvetica", size=9)
        self.font_body    = tkfont.Font(family="Helvetica", size=13)
        self.font_title   = tkfont.Font(family="Helvetica", size=16, weight="bold")

    # ── Main UI ───────────────────────────────────────────────────────────────
    def _build_ui(self):
        T = self.theme

        # Header
        self.header = tk.Frame(self, bg=T["surface"], height=70)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        logo_frame = tk.Frame(self.header, bg=T["surface"])
        logo_frame.pack(side="left", padx=20, pady=10)

        # Clock icon canvas
        self.logo_canvas = tk.Canvas(logo_frame, width=40, height=40,
                                     bg=T["surface"], highlightthickness=0)
        self.logo_canvas.pack(side="left", padx=(0, 10))
        self._draw_logo_icon()

        brand_frame = tk.Frame(logo_frame, bg=T["surface"])
        brand_frame.pack(side="left")
        self.lbl_brand = tk.Label(brand_frame, text="ANANTA",
                                  font=self.font_brand, fg=T["accent"], bg=T["surface"])
        self.lbl_brand.pack(anchor="w")
        self.lbl_sub = tk.Label(brand_frame, text="THE CLOCK",
                                font=self.font_sub, fg=T["subtext"], bg=T["surface"])
        self.lbl_sub.pack(anchor="w")

        # Header right controls
        ctrl_frame = tk.Frame(self.header, bg=T["surface"])
        ctrl_frame.pack(side="right", padx=20)

        self.btn_theme = tk.Button(ctrl_frame, text="☀", font=self.font_body,
                                   bg=T["surface"], fg=T["subtext"],
                                   relief="flat", cursor="hand2",
                                   command=self._toggle_theme)
        self.btn_theme.pack(side="right", padx=5)

        self.btn_sound = tk.Button(ctrl_frame, text="🔊", font=self.font_body,
                                   bg=T["surface"], fg=T["subtext"],
                                   relief="flat", cursor="hand2",
                                   command=self._test_sound)
        self.btn_sound.pack(side="right", padx=5)

        # Tab bar
        self.tab_bar = tk.Frame(self, bg=T["bg"], pady=12)
        self.tab_bar.pack(fill="x")

        tab_container = tk.Frame(self.tab_bar, bg=T["tab_inactive"],
                                 bd=0, relief="flat")
        tab_container.pack(anchor="center")

        self._tab_btns = {}
        tabs = [("world", "🌐  World"), ("timer", "⏱  Timer"),
                ("alarm", "🔔  Alarm"), ("stopwatch", "📈  Stopwatch"),
                ("others", "✨  Others")]
        for tid, tlabel in tabs:
            btn = tk.Button(tab_container, text=tlabel, font=self.font_tab,
                            relief="flat", cursor="hand2", padx=20, pady=8,
                            command=lambda t=tid: self._show_tab(t))
            btn.pack(side="left")
            self._tab_btns[tid] = btn

        # Content area
        self.content = tk.Frame(self, bg=T["bg"])
        self.content.pack(fill="both", expand=True)

        # Build all panels
        self.panels = {}
        self.panels["world"]     = WorldPanel(self.content, self)
        self.panels["timer"]     = TimerPanel(self.content, self)
        self.panels["alarm"]     = AlarmPanel(self.content, self)
        self.panels["stopwatch"] = StopwatchPanel(self.content, self)
        self.panels["others"]    = OthersPanel(self.content, self)

        self.current_tab = None

    def _draw_logo_icon(self):
        c = self.logo_canvas
        T = self.theme
        c.delete("all")
        c.create_oval(2, 2, 38, 38, outline=T["accent"], width=2, fill=T["surface2"])
        c.create_line(20, 20, 20, 8,  fill=T["text"],   width=2, capstyle="round")
        c.create_line(20, 20, 30, 26, fill=T["accent"], width=2, capstyle="round")
        c.create_oval(18, 18, 22, 22, fill=T["accent"], outline="")

    def _show_tab(self, tab_id):
        T = self.theme
        if self.current_tab:
            self.panels[self.current_tab].pack_forget()
        self.current_tab = tab_id
        self.panels[tab_id].pack(fill="both", expand=True)
        self.panels[tab_id].on_show()

        for tid, btn in self._tab_btns.items():
            if tid == tab_id:
                btn.config(bg=T["accent"], fg=T["tab_text_act"])
            else:
                btn.config(bg=T["tab_inactive"], fg=T["tab_text"])

    def _toggle_theme(self):
        self.is_dark = not self.is_dark
        self.theme = DARK_THEME if self.is_dark else LIGHT_THEME
        self.btn_theme.config(text="☀" if self.is_dark else "🌙")
        self._apply_theme()

    def _apply_theme(self):
        T = self.theme
        self.configure(bg=T["bg"])
        self.header.configure(bg=T["surface"])
        self.logo_canvas.configure(bg=T["surface"])
        self._draw_logo_icon()
        self.lbl_brand.configure(fg=T["accent"], bg=T["surface"])
        self.lbl_sub.configure(fg=T["subtext"], bg=T["surface"])
        self.btn_theme.configure(bg=T["surface"], fg=T["subtext"])
        self.btn_sound.configure(bg=T["surface"], fg=T["subtext"])
        self.tab_bar.configure(bg=T["bg"])
        self.content.configure(bg=T["bg"])
        for tid, btn in self._tab_btns.items():
            if tid == self.current_tab:
                btn.configure(bg=T["accent"], fg=T["tab_text_act"])
            else:
                btn.configure(bg=T["tab_inactive"], fg=T["tab_text"])
        for panel in self.panels.values():
            panel.apply_theme(T)

    def _test_sound(self):
        self._play_alarm_sound("Classic Bell", repeat=1)

    def _play_alarm_sound(self, style_name="Classic Bell", repeat=3):
        if not PYGAME_AVAILABLE:
            self.bell()
            return
        params = ALARM_STYLES.get(style_name, ALARM_STYLES["Classic Bell"])
        sound = generate_beep_sound(**params)
        if sound:
            def _play():
                for _ in range(repeat):
                    if not self._alarm_ringing:
                        break
                    sound.play()
                    time.sleep(params["duration"] + 0.15)
            t = threading.Thread(target=_play, daemon=True)
            t.start()

    def ring_alarm(self, label, sound_style):
        self._alarm_ringing = True
        def _ring_loop():
            for _ in range(20):
                if not self._alarm_ringing:
                    break
                if PYGAME_AVAILABLE:
                    params = ALARM_STYLES.get(sound_style, ALARM_STYLES["Classic Bell"])
                    sound = generate_beep_sound(**params)
                    if sound:
                        sound.play()
                        time.sleep(params["duration"] + 0.1)
                else:
                    self.bell()
                    time.sleep(0.5)
        self._alarm_thread = threading.Thread(target=_ring_loop, daemon=True)
        self._alarm_thread.start()
        self.after(0, lambda: self._show_alarm_popup(label))

    def _show_alarm_popup(self, label):
        popup = tk.Toplevel(self)
        popup.title("⏰ ALARM!")
        popup.geometry("340x200")
        popup.configure(bg=self.theme["surface"])
        popup.grab_set()
        tk.Label(popup, text="⏰", font=("Helvetica", 36),
                 bg=self.theme["surface"], fg=self.theme["accent"]).pack(pady=(20, 5))
        tk.Label(popup, text=label, font=self.font_title,
                 bg=self.theme["surface"], fg=self.theme["text"]).pack()
        tk.Label(popup, text="ALARM RINGING!", font=self.font_body,
                 bg=self.theme["surface"], fg=self.theme["danger"]).pack(pady=5)
        def dismiss():
            self._alarm_ringing = False
            popup.destroy()
        btn = tk.Button(popup, text="DISMISS", font=self.font_tab,
                        bg=self.theme["accent"], fg=self.theme["tab_text_act"],
                        relief="flat", padx=20, pady=8, cursor="hand2",
                        command=dismiss)
        btn.pack(pady=10)


# ═════════════════════════════════════════════════════════════════════════════
# BASE PANEL
# ═════════════════════════════════════════════════════════════════════════════
class BasePanel(tk.Frame):
    def __init__(self, parent, app):
        self.app = app
        super().__init__(parent, bg=app.theme["bg"])

    def on_show(self): pass

    def apply_theme(self, T):
        self.configure(bg=T["bg"])


# ═════════════════════════════════════════════════════════════════════════════
# WORLD CLOCK PANEL
# ═════════════════════════════════════════════════════════════════════════════
class WorldPanel(BasePanel):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._running = False
        self._clock_cards = []
        self._build()

    def _build(self):
        T = self.app.theme
        # Header bar
        hdr = tk.Frame(self, bg=T["bg"])
        hdr.pack(fill="x", padx=30, pady=(20, 10))
        tk.Label(hdr, text="World Clock", font=self.app.font_title,
                 fg=T["text"], bg=T["bg"]).pack(side="left")
        btn_add = tk.Button(hdr, text="+ Add Timezone", font=self.app.font_body,
                            fg=T["text"], bg=T["surface"], relief="flat",
                            padx=14, pady=6, cursor="hand2",
                            command=self._open_add_tz)
        btn_add.pack(side="right")
        self.btn_add = btn_add

        # Scrollable grid
        outer = tk.Frame(self, bg=T["bg"])
        outer.pack(fill="both", expand=True, padx=30, pady=10)

        canvas = tk.Canvas(outer, bg=T["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        self.cards_frame = tk.Frame(canvas, bg=T["bg"])

        self.cards_frame.bind("<Configure>",
                              lambda e: canvas.configure(
                                  scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.wc_canvas = canvas

        self._rebuild_cards()

    def _rebuild_cards(self):
        for w in self.cards_frame.winfo_children():
            w.destroy()
        self._clock_cards.clear()
        T = self.app.theme
        cols = 3
        for i, (tz_name, label) in enumerate(self.app.world_clocks):
            row, col = divmod(i, cols)
            card = ClockCard(self.cards_frame, self.app, tz_name, label,
                             remove_cb=lambda tz=tz_name: self._remove_tz(tz))
            card.grid(row=row, column=col, padx=12, pady=12, sticky="nsew")
            self._clock_cards.append(card)
        for c in range(cols):
            self.cards_frame.columnconfigure(c, weight=1)

    def _remove_tz(self, tz_name):
        self.app.world_clocks = [(t, l) for t, l in self.app.world_clocks if t != tz_name]
        self._rebuild_cards()

    def _open_add_tz(self):
        AddTimezoneDialog(self.app, callback=self._on_add_tz)

    def _on_add_tz(self, tz_name):
        if not any(t == tz_name for t, _ in self.app.world_clocks):
            city = tz_name.split("/")[-1].replace("_", " ")
            self.app.world_clocks.append((tz_name, ""))
            self._rebuild_cards()

    def on_show(self):
        self._running = True
        self._tick()

    def _tick(self):
        if not self._running:
            return
        for card in self._clock_cards:
            card.update_time()
        self.after(1000, self._tick)

    def apply_theme(self, T):
        super().apply_theme(T)
        self._rebuild_cards()
        self.btn_add.configure(bg=T["surface"], fg=T["text"])


# ─── Clock Card ───────────────────────────────────────────────────────────────
class ClockCard(tk.Frame):
    RADIUS = 90

    def __init__(self, parent, app, tz_name, label, remove_cb=None):
        T = app.theme
        super().__init__(parent, bg=T["card"], relief="flat",
                         highlightbackground=T["border"], highlightthickness=1)
        self.app = app
        self.tz_name = tz_name
        self.remove_cb = remove_cb
        self.tz = pytz.timezone(tz_name)
        self._build(T, label)

    def _build(self, T, label):
        city = self.tz_name.split("/")[-1].replace("_", " ")
        offset = datetime.datetime.now(self.tz).strftime("%z")
        gmt = f"GMT{offset[:3]}:{offset[3:]}" if offset else ""

        top = tk.Frame(self, bg=T["card"])
        top.pack(fill="x", padx=14, pady=(12, 0))
        tk.Label(top, text=city, font=self.app.font_title,
                 fg=T["text"], bg=T["card"]).pack(side="left")
        if self.remove_cb and self.tz_name != "Asia/Kolkata":
            rem = tk.Button(top, text="✕", font=("Helvetica", 10),
                            fg=T["subtext"], bg=T["card"], relief="flat",
                            cursor="hand2", command=self.remove_cb)
            rem.pack(side="right")

        sub_label = label if label else gmt
        tk.Label(self, text=sub_label, font=self.app.font_label,
                 fg=T["subtext"], bg=T["card"]).pack(anchor="w", padx=14)

        # Analog clock canvas
        size = self.RADIUS * 2 + 20
        self.canvas = tk.Canvas(self, width=size, height=size,
                                bg=T["card"], highlightthickness=0)
        self.canvas.pack(pady=8)

        # Digital time
        self.lbl_time = tk.Label(self, text="", font=self.app.font_medium,
                                 fg=T["accent"], bg=T["card"])
        self.lbl_time.pack()
        self.lbl_date = tk.Label(self, text="", font=self.app.font_body,
                                 fg=T["text"], bg=T["card"])
        self.lbl_date.pack(pady=(0, 14))

        self.update_time()

    def update_time(self):
        now = datetime.datetime.now(self.tz)
        self._draw_clock(now)
        self.lbl_time.config(text=now.strftime("%I:%M:%S %p"))
        self.lbl_date.config(text=now.strftime("%A\n%B %d, %Y"))

    def _draw_clock(self, now):
        T = self.app.theme
        c = self.canvas
        c.delete("all")
        cx = cy = self.RADIUS + 10
        r = self.RADIUS

        # Face
        c.create_oval(cx-r, cy-r, cx+r, cy+r,
                      fill=T["surface2"], outline=T["accent"], width=2)

        # Tick marks
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            if i % 5 == 0:
                r1, r2, w = r - 14, r - 4, 2
                color = T["text"]
            else:
                r1, r2, w = r - 8, r - 4, 1
                color = T["border"]
            x1 = cx + r1 * math.cos(angle)
            y1 = cy + r1 * math.sin(angle)
            x2 = cx + r2 * math.cos(angle)
            y2 = cy + r2 * math.sin(angle)
            c.create_line(x1, y1, x2, y2, fill=color, width=w)

        h = now.hour % 12 + now.minute / 60
        m = now.minute + now.second / 60
        s = now.second + now.microsecond / 1e6

        def hand(angle_deg, length, color, width, arrow=False):
            angle = math.radians(angle_deg - 90)
            x2 = cx + length * math.cos(angle)
            y2 = cy + length * math.sin(angle)
            c.create_line(cx, cy, x2, y2, fill=color, width=width,
                          capstyle="round")

        hand(h * 30,  r * 0.52, T["hand_hour"], 5)
        hand(m * 6,   r * 0.72, T["hand_min"],  3)
        hand(s * 6,   r * 0.82, T["hand_sec"],  1)

        # Center dot
        c.create_oval(cx-4, cy-4, cx+4, cy+4,
                      fill=T["accent"], outline="")


# ─── Add Timezone Dialog ──────────────────────────────────────────────────────
class AddTimezoneDialog(tk.Toplevel):
    def __init__(self, app, callback=None):
        super().__init__(app)
        self.app = app
        self.callback = callback
        T = app.theme
        self.configure(bg=T["surface"])
        self.title("Add a Timezone")
        self.geometry("420x260")
        self.grab_set()
        self._build(T)

    def _build(self, T):
        tk.Label(self, text="Add a Timezone", font=self.app.font_title,
                 fg=T["text"], bg=T["surface"]).pack(pady=(20, 10))

        frm = tk.Frame(self, bg=T["surface"])
        frm.pack(fill="x", padx=30)

        tk.Label(frm, text="Continent", font=self.app.font_body,
                 fg=T["text"], bg=T["surface"]).pack(anchor="w")
        self.continent_var = tk.StringVar(value="Asia")
        cont_cb = ttk.Combobox(frm, textvariable=self.continent_var,
                               values=sorted(TIMEZONES.keys()),
                               state="readonly", font=self.app.font_body)
        cont_cb.pack(fill="x", pady=(2, 10))
        cont_cb.bind("<<ComboboxSelected>>", self._on_continent_change)

        tk.Label(frm, text="City / Timezone", font=self.app.font_body,
                 fg=T["text"], bg=T["surface"]).pack(anchor="w")
        self.city_var = tk.StringVar()
        self.city_cb = ttk.Combobox(frm, textvariable=self.city_var,
                                    state="readonly", font=self.app.font_body)
        self.city_cb.pack(fill="x", pady=(2, 10))
        self._on_continent_change()

        btn = tk.Button(self, text="Add Clock", font=self.app.font_tab,
                        bg=T["accent"], fg=T["tab_text_act"], relief="flat",
                        padx=20, pady=8, cursor="hand2", command=self._add)
        btn.pack(pady=10)

        close_btn = tk.Button(self, text="✕", font=self.app.font_body,
                              bg=T["surface"], fg=T["subtext"], relief="flat",
                              cursor="hand2", command=self.destroy)
        close_btn.place(x=380, y=10)

    def _on_continent_change(self, event=None):
        continent = self.continent_var.get()
        tzs = TIMEZONES.get(continent, [])
        cities = [t.split("/")[-1].replace("_", " ") for t in tzs]
        self.city_cb["values"] = cities
        if cities:
            self.city_cb.set(cities[0])

    def _add(self):
        continent = self.continent_var.get()
        city_display = self.city_var.get()
        tzs = TIMEZONES.get(continent, [])
        cities = [t.split("/")[-1].replace("_", " ") for t in tzs]
        try:
            idx = cities.index(city_display)
            tz_name = tzs[idx]
        except ValueError:
            return
        if self.callback:
            self.callback(tz_name)
        self.destroy()


# ═════════════════════════════════════════════════════════════════════════════
# TIMER PANEL
# ═════════════════════════════════════════════════════════════════════════════
class TimerPanel(BasePanel):
    ARC_SIZE = 380   # larger so time fits comfortably inside

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._running = False
        self._total_seconds = 0
        self._remaining = 0
        self._thread = None
        self._build()

    def _build(self):
        T = self.app.theme
        self.columnconfigure(0, weight=1)

        # Centered container
        center = tk.Frame(self, bg=T["bg"])
        center.pack(expand=True)

        # Arc canvas — time drawn INSIDE the circle
        self.canvas = tk.Canvas(center, width=self.ARC_SIZE, height=self.ARC_SIZE,
                                bg=T["bg"], highlightthickness=0)
        self.canvas.pack(pady=(16, 4))

        # HH : MM : SS spinboxes
        inp_frame = tk.Frame(center, bg=T["bg"])
        inp_frame.pack(pady=4)

        self.hh_var = tk.StringVar(value="00")
        self.mm_var = tk.StringVar(value="05")
        self.ss_var = tk.StringVar(value="00")

        def spin_field(parent, var, label_txt, from_=0, to=99):
            f = tk.Frame(parent, bg=T["bg"])
            f.pack(side="left", padx=8)
            sb = tk.Spinbox(f, from_=from_, to=to, textvariable=var, width=3,
                            font=self.app.font_medium, justify="center",
                            bg=T["surface2"], fg=T["text"],
                            buttonbackground=T["surface"],
                            relief="flat", bd=0,
                            format="%02.0f")
            sb.pack()
            tk.Label(f, text=label_txt, font=self.app.font_label,
                     fg=T["subtext"], bg=T["bg"]).pack()
            return sb

        self.hh_spin = spin_field(inp_frame, self.hh_var, "HH", 0, 99)
        tk.Label(inp_frame, text=":", font=self.app.font_medium,
                 fg=T["subtext"], bg=T["bg"]).pack(side="left", pady=(0, 14))
        self.mm_spin = spin_field(inp_frame, self.mm_var, "MM", 0, 59)
        tk.Label(inp_frame, text=":", font=self.app.font_medium,
                 fg=T["subtext"], bg=T["bg"]).pack(side="left", pady=(0, 14))
        self.ss_spin = spin_field(inp_frame, self.ss_var, "SS", 0, 59)

        # Buttons
        btn_frame = tk.Frame(center, bg=T["bg"])
        btn_frame.pack(pady=14)

        self.btn_start = tk.Button(btn_frame, text="▶", font=self.app.font_medium,
                                   bg=T["accent"], fg=T["tab_text_act"],
                                   relief="flat", width=3, cursor="hand2",
                                   command=self._start)
        self.btn_start.pack(side="left", padx=10)

        self.btn_stop = tk.Button(btn_frame, text="⏹", font=self.app.font_medium,
                                  bg=T["surface2"], fg=T["text"],
                                  relief="flat", width=3, cursor="hand2",
                                  command=self._stop)
        self.btn_stop.pack(side="left", padx=10)

        self.btn_reset = tk.Button(btn_frame, text="↺", font=self.app.font_medium,
                                   bg=T["surface2"], fg=T["text"],
                                   relief="flat", width=3, cursor="hand2",
                                   command=self._reset)
        self.btn_reset.pack(side="left", padx=10)

        self._draw_arc(0, 1)

    def _start(self):
        if self._running:
            return
        hh = int(self.hh_var.get() or 0)
        mm = int(self.mm_var.get() or 0)
        ss = int(self.ss_var.get() or 0)
        total = hh * 3600 + mm * 60 + ss
        if total <= 0:
            return
        self._total_seconds = total
        self._remaining = total
        self._running = True
        self._tick()

    def _stop(self):
        self._running = False

    def _reset(self):
        self._running = False
        self.hh_var.set("00")
        self.mm_var.set("05")
        self.ss_var.set("00")
        self._draw_arc(0, 1)

    def _tick(self):
        if not self._running:
            return
        if self._remaining <= 0:
            self._running = False
            self._draw_arc(0, 1)
            self.app.ring_alarm("Timer Done!", "Digital Beep")
            return
        frac = self._remaining / self._total_seconds
        self._draw_arc(self._remaining, frac)
        self._remaining -= 1
        self.after(1000, self._tick)

    def _draw_arc(self, secs, frac):
        T = self.app.theme
        c = self.canvas
        c.delete("all")
        S = self.ARC_SIZE
        cx = cy = S // 2
        r = S // 2 - 28

        # Background ring
        c.create_oval(cx-r, cy-r, cx+r, cy+r,
                      outline=T["border"], width=10, fill=T["bg"])

        # Progress arc (teal/accent)
        if frac > 0:
            extent = -frac * 359.9
            c.create_arc(cx-r, cy-r, cx+r, cy+r,
                         start=90, extent=extent,
                         outline=T["accent"], width=10,
                         style="arc")

        # "SET TIME" label above center
        h = secs // 3600
        m = (secs % 3600) // 60
        s = secs % 60
        if secs == 0 and not self._running:
            h = int(self.hh_var.get() or 0)
            m = int(self.mm_var.get() or 0)
            s = int(self.ss_var.get() or 0)
            c.create_text(cx, cy - 30,
                          text="SET TIME",
                          font=self.app.font_label,
                          fill=T["subtext"])

        # Time text drawn INSIDE the circle — use a fixed-size font
        txt = f"{h:02d}:{m:02d}:{s:02d}"
        c.create_text(cx, cy + 10,
                      text=txt,
                      font=("Courier New", 36, "bold"),
                      fill=T["text"])

    def on_show(self): pass

    def apply_theme(self, T):
        super().apply_theme(T)
        self.canvas.configure(bg=T["bg"])
        frac = self._remaining / max(self._total_seconds, 1) if self._total_seconds else 1
        self._draw_arc(self._remaining, frac)
        self.btn_start.configure(bg=T["accent"], fg=T["tab_text_act"])
        self.btn_stop.configure(bg=T["surface2"], fg=T["text"])
        self.btn_reset.configure(bg=T["surface2"], fg=T["text"])


# ═════════════════════════════════════════════════════════════════════════════
# ALARM PANEL
# ═════════════════════════════════════════════════════════════════════════════
class AlarmPanel(BasePanel):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._alarms = []  # list of {h, m, s, ampm, label, sound, active, var}
        self._build()
        self._checking = False

    def _build(self):
        T = self.app.theme
        hdr = tk.Frame(self, bg=T["bg"])
        hdr.pack(fill="x", padx=30, pady=(20, 10))
        tk.Label(hdr, text="Alarms", font=self.app.font_title,
                 fg=T["text"], bg=T["bg"]).pack(side="left")
        btn = tk.Button(hdr, text="+ Add Alarm", font=self.app.font_body,
                        fg=T["text"], bg=T["surface"], relief="flat",
                        padx=14, pady=6, cursor="hand2",
                        command=self._open_add_alarm)
        btn.pack(side="right")
        self.btn_add = btn

        self.list_frame = tk.Frame(self, bg=T["bg"])
        self.list_frame.pack(fill="both", expand=True, padx=30, pady=10)

        self.no_alarms_lbl = tk.Label(self.list_frame,
                                      text="No alarms set.\nClick '+ Add Alarm' to add one.",
                                      font=self.app.font_body, fg=T["subtext"], bg=T["bg"],
                                      justify="center")
        self.no_alarms_lbl.pack(expand=True)

    def _open_add_alarm(self):
        AlarmDialog(self.app, callback=self._on_add_alarm)

    def _on_add_alarm(self, alarm_data):
        self._alarms.append(alarm_data)
        self._rebuild_list()

    def _rebuild_list(self):
        T = self.app.theme
        for w in self.list_frame.winfo_children():
            w.destroy()
        if not self._alarms:
            self.no_alarms_lbl = tk.Label(self.list_frame,
                                          text="No alarms set.\nClick '+ Add Alarm' to add one.",
                                          font=self.app.font_body, fg=T["subtext"], bg=T["bg"],
                                          justify="center")
            self.no_alarms_lbl.pack(expand=True)
            return

        for i, alarm in enumerate(self._alarms):
            row = tk.Frame(self.list_frame, bg=T["card"],
                           highlightbackground=T["border"],
                           highlightthickness=1)
            row.pack(fill="x", pady=5, ipady=10)

            time_str = f"{alarm['h']:02d}:{alarm['m']:02d}:{alarm['s']:02d} {alarm['ampm']}"
            tk.Label(row, text=time_str, font=self.app.font_medium,
                     fg=T["accent"], bg=T["card"]).pack(side="left", padx=20)

            info_frame = tk.Frame(row, bg=T["card"])
            info_frame.pack(side="left", padx=10)
            tk.Label(info_frame, text=alarm["label"], font=self.app.font_body,
                     fg=T["text"], bg=T["card"]).pack(anchor="w")
            tk.Label(info_frame, text=f"🔊 {alarm['sound']}",
                     font=self.app.font_label, fg=T["subtext"], bg=T["card"]).pack(anchor="w")

            # Toggle
            var = alarm.get("var") or tk.BooleanVar(value=True)
            alarm["var"] = var
            toggle = tk.Checkbutton(row, variable=var, font=self.app.font_body,
                                    bg=T["card"], fg=T["accent"],
                                    selectcolor=T["surface2"],
                                    activebackground=T["card"],
                                    text="Active", cursor="hand2")
            toggle.pack(side="right", padx=10)

            del_btn = tk.Button(row, text="🗑", font=self.app.font_body,
                                bg=T["card"], fg=T["danger"],
                                relief="flat", cursor="hand2",
                                command=lambda idx=i: self._delete_alarm(idx))
            del_btn.pack(side="right", padx=10)

    def _delete_alarm(self, idx):
        self._alarms.pop(idx)
        self._rebuild_list()

    def on_show(self):
        if not self._checking:
            self._checking = True
            self._check_alarms()

    def _check_alarms(self):
        if not self._checking:
            return
        now = datetime.datetime.now()
        for alarm in self._alarms:
            if not alarm.get("var") or not alarm["var"].get():
                continue
            if alarm.get("rung_minute") == (now.hour, now.minute, now.second):
                continue
            h24 = alarm["h"] % 12
            if alarm["ampm"] == "PM":
                h24 += 12
            target_h = h24
            target_m = alarm["m"]
            target_s = alarm["s"]
            if now.hour == target_h and now.minute == target_m and now.second == target_s:
                alarm["rung_minute"] = (now.hour, now.minute, now.second)
                self.app.ring_alarm(alarm["label"], alarm["sound"])
        self.after(1000, self._check_alarms)

    def apply_theme(self, T):
        super().apply_theme(T)
        self.btn_add.configure(bg=T["surface"], fg=T["text"])
        self._rebuild_list()


# ─── Alarm Dialog ─────────────────────────────────────────────────────────────
class AlarmDialog(tk.Toplevel):
    def __init__(self, app, callback=None):
        super().__init__(app)
        self.app = app
        self.callback = callback
        T = app.theme
        self.configure(bg=T["surface"])
        self.title("Set Alarm")
        self.geometry("440x380")
        self.grab_set()
        self._build(T)

    def _build(self, T):
        tk.Label(self, text="Set Alarm", font=self.app.font_title,
                 fg=T["text"], bg=T["surface"]).pack(pady=(20, 15))

        # Time row
        time_row = tk.Frame(self, bg=T["surface"])
        time_row.pack()

        def num_field(parent, from_, to, init, w=3):
            var = tk.StringVar(value=f"{init:02d}")
            sb = tk.Spinbox(parent, from_=from_, to=to, textvariable=var, width=w,
                            font=self.app.font_medium, justify="center",
                            bg=T["surface2"], fg=T["text"],
                            buttonbackground=T["surface"],
                            relief="flat", bd=2, format="%02.0f")
            sb.pack(side="left", padx=4)
            return var

        tk.Label(time_row, text="HH", font=self.app.font_label,
                 fg=T["subtext"], bg=T["surface"]).pack(side="left", padx=(10, 0))
        self.h_var = num_field(time_row, 1, 12, 7)
        tk.Label(time_row, text=":", font=self.app.font_medium,
                 fg=T["text"], bg=T["surface"]).pack(side="left")
        tk.Label(time_row, text="MM", font=self.app.font_label,
                 fg=T["subtext"], bg=T["surface"]).pack(side="left", padx=(4, 0))
        self.m_var = num_field(time_row, 0, 59, 0)
        tk.Label(time_row, text=":", font=self.app.font_medium,
                 fg=T["text"], bg=T["surface"]).pack(side="left")
        tk.Label(time_row, text="SS", font=self.app.font_label,
                 fg=T["subtext"], bg=T["surface"]).pack(side="left", padx=(4, 0))
        self.s_var = num_field(time_row, 0, 59, 0)

        # AM/PM
        self.ampm_var = tk.StringVar(value="AM")
        ampm_frame = tk.Frame(self, bg=T["surface"])
        ampm_frame.pack(pady=8)
        for val in ["AM", "PM"]:
            rb = tk.Radiobutton(ampm_frame, text=val, variable=self.ampm_var, value=val,
                                font=self.app.font_body, fg=T["text"], bg=T["surface"],
                                selectcolor=T["surface2"], activebackground=T["surface"],
                                cursor="hand2")
            rb.pack(side="left", padx=10)

        # Label
        frm = tk.Frame(self, bg=T["surface"])
        frm.pack(fill="x", padx=40, pady=5)
        tk.Label(frm, text="Label", font=self.app.font_body,
                 fg=T["text"], bg=T["surface"]).pack(anchor="w")
        self.label_var = tk.StringVar(value="Wake up")
        entry = tk.Entry(frm, textvariable=self.label_var, font=self.app.font_body,
                         bg=T["surface2"], fg=T["text"], relief="flat",
                         insertbackground=T["accent"], bd=4)
        entry.pack(fill="x", pady=(4, 10))

        # Sound selector
        tk.Label(frm, text="Alarm Sound", font=self.app.font_body,
                 fg=T["text"], bg=T["surface"]).pack(anchor="w")
        self.sound_var = tk.StringVar(value="Classic Bell")
        sound_cb = ttk.Combobox(frm, textvariable=self.sound_var,
                                values=list(ALARM_STYLES.keys()),
                                state="readonly", font=self.app.font_body)
        sound_cb.pack(fill="x", pady=(4, 10))

        # Preview button
        preview_btn = tk.Button(frm, text="▶ Preview Sound", font=self.app.font_small,
                                bg=T["surface2"], fg=T["text"], relief="flat",
                                cursor="hand2",
                                command=lambda: self.app._play_alarm_sound(
                                    self.sound_var.get(), repeat=1))
        preview_btn.pack(anchor="w")

        # Save
        save_btn = tk.Button(self, text="Save Alarm", font=self.app.font_tab,
                             bg=T["accent"], fg=T["tab_text_act"], relief="flat",
                             padx=20, pady=10, cursor="hand2", command=self._save)
        save_btn.pack(pady=15, fill="x", padx=40)

        # Close
        close_btn = tk.Button(self, text="✕", font=self.app.font_body,
                              bg=T["surface"], fg=T["subtext"], relief="flat",
                              cursor="hand2", command=self.destroy)
        close_btn.place(x=400, y=12)

    def _save(self):
        alarm = {
            "h": int(self.h_var.get()),
            "m": int(self.m_var.get()),
            "s": int(self.s_var.get()),
            "ampm": self.ampm_var.get(),
            "label": self.label_var.get() or "Alarm",
            "sound": self.sound_var.get(),
            "var": tk.BooleanVar(value=True),
        }
        if self.callback:
            self.callback(alarm)
        self.destroy()
        # ═════════════════════════════════════════════════════════════════════════════
# STOPWATCH PANEL
# ═════════════════════════════════════════════════════════════════════════════
class StopwatchPanel(BasePanel):
    ARC_SIZE = 380

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._running = False
        self._elapsed = 0.0
        self._start_time = None
        self._laps = []
        self._build()

    def _build(self):
        T = self.app.theme

        # Arc canvas
        self.canvas = tk.Canvas(self, width=self.ARC_SIZE, height=self.ARC_SIZE,
                                bg=T["bg"], highlightthickness=0)
        self.canvas.pack(pady=(20, 5))

        # Buttons
        btn_row = tk.Frame(self, bg=T["bg"])
        btn_row.pack(pady=10)

        self.btn_lap = tk.Button(btn_row, text="🚩", font=self.app.font_medium,
                                 bg=T["surface2"], fg=T["text"],
                                 relief="flat", width=3, cursor="hand2",
                                 command=self._lap)
        self.btn_lap.pack(side="left", padx=10)

        self.btn_start = tk.Button(btn_row, text="▶", font=self.app.font_medium,
                                   bg=T["accent"], fg=T["tab_text_act"],
                                   relief="flat", width=3, cursor="hand2",
                                   command=self._toggle)
        self.btn_start.pack(side="left", padx=10)

        self.btn_stop = tk.Button(btn_row, text="⏹", font=self.app.font_medium,
                                  bg=T["danger"], fg="#ffffff",
                                  relief="flat", width=3, cursor="hand2",
                                  command=self._stop)
        self.btn_stop.pack(side="left", padx=10)

        # Laps
        lap_outer = tk.Frame(self, bg=T["bg"])
        lap_outer.pack(fill="both", expand=True, padx=40, pady=5)

        lap_hdr = tk.Frame(lap_outer, bg=T["bg"])
        lap_hdr.pack(fill="x")
        tk.Label(lap_hdr, text="Lap", font=self.app.font_label,
                 fg=T["subtext"], bg=T["bg"], width=6).pack(side="left")
        tk.Label(lap_hdr, text="Lap Time", font=self.app.font_label,
                 fg=T["subtext"], bg=T["bg"], width=14).pack(side="left")
        tk.Label(lap_hdr, text="Total", font=self.app.font_label,
                 fg=T["subtext"], bg=T["bg"], width=14).pack(side="left")

        lap_canvas = tk.Canvas(lap_outer, bg=T["bg"], highlightthickness=0, height=150)
        lap_sb = ttk.Scrollbar(lap_outer, orient="vertical", command=lap_canvas.yview)
        self.lap_frame = tk.Frame(lap_canvas, bg=T["bg"])
        self.lap_frame.bind("<Configure>",
                            lambda e: lap_canvas.configure(scrollregion=lap_canvas.bbox("all")))
        lap_canvas.create_window((0, 0), window=self.lap_frame, anchor="nw")
        lap_canvas.configure(yscrollcommand=lap_sb.set)
        lap_canvas.pack(side="left", fill="both", expand=True)
        lap_sb.pack(side="right", fill="y")

        self._draw_arc(0)

    def _toggle(self):
        if self._running:
            self._running = False
            self._elapsed += time.time() - self._start_time
            self.btn_start.config(text="▶")
        else:
            self._running = True
            self._start_time = time.time()
            self.btn_start.config(text="⏸")
            self._tick()

    def _stop(self):
        if self._running:
            self._elapsed += time.time() - self._start_time
        self._running = False
        self._elapsed = 0.0
        self._laps.clear()
        self.btn_start.config(text="▶")
        self._draw_arc(0)
        for w in self.lap_frame.winfo_children():
            w.destroy()

    def _lap(self):
        if not self._running and self._elapsed == 0:
            return
        current = self._elapsed + (time.time() - self._start_time if self._running else 0)
        lap_num = len(self._laps) + 1
        last = self._laps[-1]["total"] if self._laps else 0
        lap_time = current - last
        self._laps.append({"num": lap_num, "lap": lap_time, "total": current})
        self._update_lap_list()

    def _update_lap_list(self):
        T = self.app.theme
        for w in self.lap_frame.winfo_children():
            w.destroy()
        for lap in reversed(self._laps):
            row = tk.Frame(self.lap_frame, bg=T["bg"])
            row.pack(fill="x", pady=1)
            tk.Label(row, text=f"#{lap['num']}", font=self.app.font_body,
                     fg=T["subtext"], bg=T["bg"], width=6).pack(side="left")
            tk.Label(row, text=self._fmt(lap["lap"]), font=self.app.font_body,
                     fg=T["text"], bg=T["bg"], width=14).pack(side="left")
            tk.Label(row, text=self._fmt(lap["total"]), font=self.app.font_body,
                     fg=T["accent"], bg=T["bg"], width=14).pack(side="left")

    def _fmt(self, secs):
        m = int(secs) // 60
        s = int(secs) % 60
        cs = int((secs - int(secs)) * 100)
        return f"{m:02d}:{s:02d}.{cs:02d}"

    def _tick(self):
        if not self._running:
            return
        elapsed = self._elapsed + (time.time() - self._start_time)
        self._draw_arc(elapsed)
        self.after(30, self._tick)

    def _draw_arc(self, secs):
        T = self.app.theme
        c = self.canvas
        c.delete("all")
        S = self.ARC_SIZE
        cx = cy = S // 2
        r = S // 2 - 28

        # Background ring
        c.create_oval(cx-r, cy-r, cx+r, cy+r,
                      outline=T["border"], width=10, fill=T["bg"])

        # Rotating progress arc (full rotation = 60s)
        frac = (secs % 60) / 60
        if frac > 0:
            extent = frac * 359.9
            c.create_arc(cx-r, cy-r, cx+r, cy+r,
                         start=90, extent=-extent,
                         outline=T["accent"], width=10,
                         style="arc")

        # Tick marks drawn INSIDE the ring border
        r_inner = r - 14
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            r1 = r_inner - 8 if i % 5 == 0 else r_inner - 4
            r2 = r_inner
            c.create_line(
                cx + r1 * math.cos(angle), cy + r1 * math.sin(angle),
                cx + r2 * math.cos(angle), cy + r2 * math.sin(angle),
                fill=T["border"], width=2 if i % 5 == 0 else 1)

        # Time text inside circle — fixed 36pt so it never overflows
        txt = self._fmt(secs)
        # Also show MM:SS.cc on two lines for clarity
        m = int(secs) // 60
        s = int(secs) % 60
        cs = int((secs - int(secs)) * 100)
        line1 = f"{m:02d}:{s:02d}"
        line2 = f".{cs:02d}"
        c.create_text(cx, cy - 10, text=line1,
                      font=("Courier New", 38, "bold"), fill=T["text"])
        c.create_text(cx, cy + 32, text=line2,
                      font=("Courier New", 22, "bold"), fill=T["subtext"])

        # Lap indicator dot on the ring
        if self._laps:
            angle = math.radians(((self._laps[-1]["total"] % 60) / 60) * 360 - 90)
            dx = cx + r * math.cos(angle)
            dy = cy + r * math.sin(angle)
            c.create_oval(dx-6, dy-6, dx+6, dy+6,
                          fill=T["accent"], outline=T["bg"], width=2)

    def on_show(self): pass

    def apply_theme(self, T):
        super().apply_theme(T)
        self.canvas.configure(bg=T["bg"])
        elapsed = self._elapsed + (time.time() - self._start_time if self._running else 0)
        self._draw_arc(elapsed)
        self.btn_start.configure(bg=T["accent"], fg=T["tab_text_act"])
        self.btn_stop.configure(bg=T["danger"], fg="#ffffff")
        self.btn_lap.configure(bg=T["surface2"], fg=T["text"])


# ═════════════════════════════════════════════════════════════════════════════
# OTHERS PANEL  –  Focus & Productivity Tools
# ═════════════════════════════════════════════════════════════════════════════
class OthersPanel(BasePanel):
    """Hub panel: shows cards for 6 tools; clicking a card opens its sub-panel."""

    TOOLS = [
        {
            "id":    "pomodoro",
            "icon":  "🍅",
            "title": "Pomodoro Timer",
            "sub":   "25 min work · 5 min break",
            "desc":  "Focused work sessions followed by short breaks to boost productivity.",
        },
        {
            "id":    "breathing",
            "icon":  "🌬",
            "title": "Breathing Exercise",
            "sub":   "Inhale · Hold · Exhale",
            "desc":  "Guided breathing cycles to reduce stress and improve concentration.",
        },
        {
            "id":    "flowtime",
            "icon":  "🌊",
            "title": "Flowtime Tracker",
            "sub":   "Track your focus streaks",
            "desc":  "Measures continuous work duration so you see exactly how long you stay focused.",
        },
        {
            "id":    "rule5217",
            "icon":  "⚡",
            "title": "52 / 17 Rule",
            "sub":   "52 min work · 17 min break",
            "desc":  "Work intensely for 52 minutes, then fully rest for 17 — proven for efficiency.",
        },
        {
            "id":    "focus90",
            "icon":  "🧠",
            "title": "90-Min Focus",
            "sub":   "Deep work cycle",
            "desc":  "One full ultradian rhythm session for deep, uninterrupted creative work.",
        },
        {
            "id":    "method333",
            "icon":  "📋",
            "title": "3-3-3 Method",
            "sub":   "3h · 3 tasks · 3 maintenance",
            "desc":  "3 hours deep work, 3 urgent tasks, 3 maintenance items — daily clarity.",
        },
    ]

    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._active_tool = None
        self._tool_panel  = None
        self._build_hub()

    # ── Hub (card grid) ───────────────────────────────────────────────────────
    def _build_hub(self):
        T = self.app.theme
        self.hub = tk.Frame(self, bg=T["bg"])
        self.hub.pack(fill="both", expand=True)

        hdr = tk.Frame(self.hub, bg=T["bg"])
        hdr.pack(fill="x", padx=30, pady=(18, 6))
        tk.Label(hdr, text="Focus & Productivity", font=self.app.font_title,
                 fg=T["text"], bg=T["bg"]).pack(side="left")

        tk.Label(self.hub,
                 text="Choose a technique to get started",
                 font=self.app.font_body, fg=T["subtext"], bg=T["bg"]).pack(anchor="w", padx=30)

        grid = tk.Frame(self.hub, bg=T["bg"])
        grid.pack(padx=24, pady=14, fill="both", expand=True)

        cols = 3
        for i, tool in enumerate(self.TOOLS):
            row, col = divmod(i, cols)
            card = self._make_card(grid, tool, T)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        for c in range(cols):
            grid.columnconfigure(c, weight=1)

        self.hub_grid = grid

    def _make_card(self, parent, tool, T):
        card = tk.Frame(parent, bg=T["card"],
                        highlightbackground=T["border"], highlightthickness=1,
                        cursor="hand2")
        card.bind("<Button-1>", lambda e, tid=tool["id"]: self._open_tool(tid))

        icon_lbl = tk.Label(card, text=tool["icon"], font=("Helvetica", 28),
                            bg=T["card"], fg=T["accent"])
        icon_lbl.pack(anchor="w", padx=16, pady=(14, 2))
        icon_lbl.bind("<Button-1>", lambda e, tid=tool["id"]: self._open_tool(tid))

        title_lbl = tk.Label(card, text=tool["title"], font=self.app.font_title,
                             fg=T["text"], bg=T["card"], anchor="w")
        title_lbl.pack(fill="x", padx=16)
        title_lbl.bind("<Button-1>", lambda e, tid=tool["id"]: self._open_tool(tid))

        sub_lbl = tk.Label(card, text=tool["sub"], font=self.app.font_label,
                           fg=T["accent"], bg=T["card"], anchor="w")
        sub_lbl.pack(fill="x", padx=16)
        sub_lbl.bind("<Button-1>", lambda e, tid=tool["id"]: self._open_tool(tid))

        desc_lbl = tk.Label(card, text=tool["desc"], font=self.app.font_small,
                            fg=T["subtext"], bg=T["card"], wraplength=240,
                            justify="left", anchor="w")
        desc_lbl.pack(fill="x", padx=16, pady=(4, 14))
        desc_lbl.bind("<Button-1>", lambda e, tid=tool["id"]: self._open_tool(tid))

        open_btn = tk.Button(card, text="Open →", font=self.app.font_small,
                             bg=T["accent"], fg=T["tab_text_act"],
                             relief="flat", padx=10, pady=4, cursor="hand2",
                             command=lambda tid=tool["id"]: self._open_tool(tid))
        open_btn.pack(anchor="e", padx=16, pady=(0, 14))
        return card

    # ── Open a tool sub-panel ─────────────────────────────────────────────────
    def _open_tool(self, tool_id):
        self.hub.pack_forget()
        if self._tool_panel:
            self._tool_panel.destroy()

        T = self.app.theme
        cls_map = {
            "pomodoro":  PomodoroPanel,
            "breathing": BreathingPanel,
            "flowtime":  FlowtimePanel,
            "rule5217":  Rule5217Panel,
            "focus90":   Focus90Panel,
            "method333": Method333Panel,
        }
        cls = cls_map.get(tool_id)
        if cls:
            self._tool_panel = cls(self, self.app,
                                   back_cb=self._back_to_hub)
            self._tool_panel.pack(fill="both", expand=True)
        self._active_tool = tool_id

    def _back_to_hub(self):
        if self._tool_panel:
            self._tool_panel.pack_forget()
        self.hub.pack(fill="both", expand=True)
        self._active_tool = None

    def on_show(self): pass

    def apply_theme(self, T):
        self.configure(bg=T["bg"])
        self.hub.configure(bg=T["bg"])
        # Rebuild hub cards with new theme
        for w in self.hub_grid.winfo_children():
            w.destroy()
        cols = 3
        for i, tool in enumerate(self.TOOLS):
            row, col = divmod(i, cols)
            card = self._make_card(self.hub_grid, tool, T)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        if self._tool_panel:
            self._tool_panel.apply_theme(T)


# ─── Shared back-button base ──────────────────────────────────────────────────
class ToolPanel(tk.Frame):
    """Base for every tool sub-panel."""
    def __init__(self, parent, app, back_cb, title, icon):
        T = app.theme
        super().__init__(parent, bg=T["bg"])
        self.app     = app
        self.back_cb = back_cb
        self.T       = T
        self._build_header(title, icon, T)

    def _build_header(self, title, icon, T):
        hdr = tk.Frame(self, bg=T["bg"])
        hdr.pack(fill="x", padx=24, pady=(14, 4))
        tk.Button(hdr, text="← Back", font=self.app.font_small,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  padx=10, pady=4, cursor="hand2",
                  command=self.back_cb).pack(side="left")
        tk.Label(hdr, text=f"{icon}  {title}", font=self.app.font_title,
                 fg=T["text"], bg=T["bg"]).pack(side="left", padx=14)

    def apply_theme(self, T):
        self.T = T
        self.configure(bg=T["bg"])


# ═════════════════════════════════════════════════════════════════════════════
# 1. POMODORO TIMER
# ═════════════════════════════════════════════════════════════════════════════
class PomodoroPanel(ToolPanel):
    WORK_SECS  = 25 * 60
    BREAK_SECS =  5 * 60
    ARC        = 340

    def __init__(self, parent, app, back_cb):
        super().__init__(parent, app, back_cb, "Pomodoro Timer", "🍅")
        self._running   = False
        self._remaining = self.WORK_SECS
        self._total     = self.WORK_SECS
        self._session   = "Work"
        self._rounds    = 0
        self._build()

    def _build(self):
        T = self.app.theme
        center = tk.Frame(self, bg=T["bg"])
        center.pack(expand=True)

        self.session_lbl = tk.Label(center, text="🍅  WORK SESSION",
                                    font=self.app.font_title, fg=T["accent"], bg=T["bg"])
        self.session_lbl.pack(pady=(8, 2))

        self.rounds_lbl = tk.Label(center, text="Round 1",
                                   font=self.app.font_label, fg=T["subtext"], bg=T["bg"])
        self.rounds_lbl.pack()

        self.canvas = tk.Canvas(center, width=self.ARC, height=self.ARC,
                                bg=T["bg"], highlightthickness=0)
        self.canvas.pack(pady=8)

        btn_row = tk.Frame(center, bg=T["bg"])
        btn_row.pack(pady=10)
        self.btn_start = tk.Button(btn_row, text="▶", font=self.app.font_medium,
                                   bg=T["accent"], fg=T["tab_text_act"],
                                   relief="flat", width=3, cursor="hand2",
                                   command=self._toggle)
        self.btn_start.pack(side="left", padx=8)
        tk.Button(btn_row, text="↺", font=self.app.font_medium,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  width=3, cursor="hand2", command=self._reset).pack(side="left", padx=8)

        self._draw(self._remaining, 1.0)

    def _toggle(self):
        if self._running:
            self._running = False
            self.btn_start.config(text="▶")
        else:
            self._running = True
            self.btn_start.config(text="⏸")
            self._tick()

    def _reset(self):
        self._running = False
        self._remaining = self.WORK_SECS
        self._total     = self.WORK_SECS
        self._session   = "Work"
        self._rounds    = 0
        self.btn_start.config(text="▶")
        self.session_lbl.config(text="🍅  WORK SESSION")
        self.rounds_lbl.config(text="Round 1")
        self._draw(self._remaining, 1.0)

    def _tick(self):
        if not self._running: return
        if self._remaining <= 0:
            self._running = False
            self.btn_start.config(text="▶")
            self.app.ring_alarm(f"{self._session} done!", "Soft Chime")
            self._next_session()
            return
        frac = self._remaining / self._total
        self._draw(self._remaining, frac)
        self._remaining -= 1
        self.after(1000, self._tick)

    def _next_session(self):
        if self._session == "Work":
            self._rounds += 1
            self._session   = "Break"
            self._remaining = self.BREAK_SECS
            self._total     = self.BREAK_SECS
            self.session_lbl.config(text="☕  BREAK TIME")
        else:
            self._session   = "Work"
            self._remaining = self.WORK_SECS
            self._total     = self.WORK_SECS
            self.session_lbl.config(text="🍅  WORK SESSION")
        self.rounds_lbl.config(text=f"Round {self._rounds + 1}")
        self._draw(self._remaining, 1.0)

    def _draw(self, secs, frac):
        T = self.app.theme
        c = self.canvas
        c.delete("all")
        S = self.ARC; cx = cy = S // 2; r = S // 2 - 28
        color = T["accent"] if self._session == "Work" else T["success"]
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=T["border"], width=10, fill=T["bg"])
        if frac > 0:
            c.create_arc(cx-r, cy-r, cx+r, cy+r, start=90,
                         extent=-frac*359.9, outline=color, width=10, style="arc")
        m, s = secs // 60, secs % 60
        c.create_text(cx, cy - 10, text=f"{m:02d}:{s:02d}",
                      font=("Courier New", 40, "bold"), fill=T["text"])
        c.create_text(cx, cy + 32, text=self._session.upper(),
                      font=("Helvetica", 11, "bold"), fill=color)

    def apply_theme(self, T):
        super().apply_theme(T)
        self.canvas.configure(bg=T["bg"])
        self._draw(self._remaining, self._remaining / max(self._total, 1))


# ═════════════════════════════════════════════════════════════════════════════
# 2. BREATHING EXERCISE
# ═════════════════════════════════════════════════════════════════════════════
class BreathingPanel(ToolPanel):
    CYCLES = [
        ("Inhale",  4, "#00e5c8"),
        ("Hold",    4, "#f59e0b"),
        ("Exhale",  6, "#6366f1"),
        ("Hold",    2, "#f59e0b"),
    ]
    ARC = 320

    def __init__(self, parent, app, back_cb):
        super().__init__(parent, app, back_cb, "Breathing Exercise", "🌬")
        self._running    = False
        self._cycle_idx  = 0
        self._step_rem   = 0
        self._total_breaths = 0
        self._build()

    def _build(self):
        T = self.app.theme
        center = tk.Frame(self, bg=T["bg"])
        center.pack(expand=True)

        self.phase_lbl = tk.Label(center, text="Press Start to begin",
                                  font=self.app.font_title, fg=T["accent"], bg=T["bg"])
        self.phase_lbl.pack(pady=(8, 2))

        self.breath_lbl = tk.Label(center, text="Breaths completed: 0",
                                   font=self.app.font_label, fg=T["subtext"], bg=T["bg"])
        self.breath_lbl.pack()

        self.canvas = tk.Canvas(center, width=self.ARC, height=self.ARC,
                                bg=T["bg"], highlightthickness=0)
        self.canvas.pack(pady=8)

        # Pattern selector
        pattern_row = tk.Frame(center, bg=T["bg"])
        pattern_row.pack(pady=4)
        tk.Label(pattern_row, text="Pattern:", font=self.app.font_small,
                 fg=T["subtext"], bg=T["bg"]).pack(side="left", padx=(0, 6))
        self.pattern_var = tk.StringVar(value="Box Breathing (4-4-4-4)")
        patterns = ["Box Breathing (4-4-4-4)", "4-7-8 Relaxing", "2-4 Simple Calm"]
        pat_cb = ttk.Combobox(pattern_row, textvariable=self.pattern_var,
                              values=patterns, state="readonly",
                              font=self.app.font_small, width=22)
        pat_cb.pack(side="left")

        btn_row = tk.Frame(center, bg=T["bg"])
        btn_row.pack(pady=10)
        self.btn_start = tk.Button(btn_row, text="▶ Start", font=self.app.font_body,
                                   bg=T["accent"], fg=T["tab_text_act"],
                                   relief="flat", padx=18, pady=6, cursor="hand2",
                                   command=self._toggle)
        self.btn_start.pack(side="left", padx=8)
        tk.Button(btn_row, text="↺ Reset", font=self.app.font_body,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  padx=14, pady=6, cursor="hand2", command=self._reset).pack(side="left", padx=8)

        self._draw_circle(0, "#444444", "–")

    def _get_cycles(self):
        p = self.pattern_var.get()
        if "4-7-8" in p:
            return [("Inhale",4,"#00e5c8"),("Hold",7,"#f59e0b"),("Exhale",8,"#6366f1")]
        elif "2-4" in p:
            return [("Inhale",2,"#00e5c8"),("Exhale",4,"#6366f1")]
        else:  # Box
            return [("Inhale",4,"#00e5c8"),("Hold",4,"#f59e0b"),
                    ("Exhale",4,"#6366f1"),("Hold",4,"#f59e0b")]

    def _toggle(self):
        if self._running:
            self._running = False
            self.btn_start.config(text="▶ Start")
        else:
            cycles = self._get_cycles()
            self._cycle_idx = 0
            name, dur, color = cycles[0]
            self._step_rem = dur
            self._running  = True
            self.btn_start.config(text="⏸ Pause")
            self._tick()

    def _reset(self):
        self._running = False
        self._total_breaths = 0
        self.btn_start.config(text="▶ Start")
        self.phase_lbl.config(text="Press Start to begin")
        self.breath_lbl.config(text="Breaths completed: 0")
        self._draw_circle(0, "#444444", "–")

    def _tick(self):
        if not self._running: return
        cycles = self._get_cycles()
        name, dur, color = cycles[self._cycle_idx]
        frac = self._step_rem / dur
        self.phase_lbl.config(text=name.upper(), fg=color)
        self._draw_circle(frac, color, str(self._step_rem))
        self._step_rem -= 1
        if self._step_rem < 0:
            self._cycle_idx = (self._cycle_idx + 1) % len(cycles)
            if self._cycle_idx == 0:
                self._total_breaths += 1
                self.breath_lbl.config(text=f"Breaths completed: {self._total_breaths}")
            next_name, next_dur, _ = cycles[self._cycle_idx]
            self._step_rem = next_dur
        self.after(1000, self._tick)

    def _draw_circle(self, frac, color, count_txt):
        T = self.app.theme
        c = self.canvas; c.delete("all")
        S = self.ARC; cx = cy = S // 2; r = S // 2 - 28
        # Animated expanding/contracting circle feel
        inner_r = int(r * 0.35 + r * 0.45 * frac)
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=T["border"], width=10, fill=T["bg"])
        c.create_oval(cx-inner_r, cy-inner_r, cx+inner_r, cy+inner_r,
                      fill=color, outline="", stipple="")
        if frac > 0:
            c.create_arc(cx-r, cy-r, cx+r, cy+r, start=90,
                         extent=-frac*359.9, outline=color, width=10, style="arc")
        c.create_text(cx, cy, text=count_txt,
                      font=("Courier New", 48, "bold"), fill="white")

    def apply_theme(self, T):
        super().apply_theme(T)
        self.canvas.configure(bg=T["bg"])


# ═════════════════════════════════════════════════════════════════════════════
# 3. FLOWTIME TRACKER
# ═════════════════════════════════════════════════════════════════════════════
class FlowtimePanel(ToolPanel):
    def __init__(self, parent, app, back_cb):
        super().__init__(parent, app, back_cb, "Flowtime Tracker", "🌊")
        self._running    = False
        self._start_time = None
        self._elapsed    = 0.0
        self._sessions   = []
        self._task_var   = None
        self._build()

    def _build(self):
        T = self.app.theme
        main = tk.Frame(self, bg=T["bg"])
        main.pack(expand=True, fill="both", padx=40)

        # Task label entry
        task_row = tk.Frame(main, bg=T["bg"])
        task_row.pack(pady=(10, 4))
        tk.Label(task_row, text="Task:", font=self.app.font_body,
                 fg=T["text"], bg=T["bg"]).pack(side="left", padx=(0, 8))
        self._task_var = tk.StringVar(value="Deep Work")
        tk.Entry(task_row, textvariable=self._task_var, font=self.app.font_body,
                 bg=T["surface2"], fg=T["text"], relief="flat",
                 insertbackground=T["accent"], bd=4, width=24).pack(side="left")

        # Big elapsed display
        self.big_lbl = tk.Label(main, text="00:00:00",
                                font=("Courier New", 54, "bold"),
                                fg=T["accent"], bg=T["bg"])
        self.big_lbl.pack(pady=(14, 2))

        self.status_lbl = tk.Label(main, text="Not started",
                                   font=self.app.font_body, fg=T["subtext"], bg=T["bg"])
        self.status_lbl.pack()

        # Streak bar (last 8 sessions)
        tk.Label(main, text="Recent Sessions", font=self.app.font_label,
                 fg=T["subtext"], bg=T["bg"]).pack(anchor="w", pady=(12, 2))
        self.streak_frame = tk.Frame(main, bg=T["bg"])
        self.streak_frame.pack(fill="x", pady=(0, 8))

        # Buttons
        btn_row = tk.Frame(main, bg=T["bg"])
        btn_row.pack(pady=8)
        self.btn_toggle = tk.Button(btn_row, text="▶ Start Focus",
                                    font=self.app.font_body,
                                    bg=T["accent"], fg=T["tab_text_act"],
                                    relief="flat", padx=16, pady=8, cursor="hand2",
                                    command=self._toggle)
        self.btn_toggle.pack(side="left", padx=8)
        tk.Button(btn_row, text="⏹ End & Log", font=self.app.font_body,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  padx=14, pady=8, cursor="hand2",
                  command=self._end_session).pack(side="left", padx=8)

        # Session log
        tk.Label(main, text="Session Log", font=self.app.font_label,
                 fg=T["subtext"], bg=T["bg"]).pack(anchor="w", pady=(10, 2))
        self.log_frame = tk.Frame(main, bg=T["bg"])
        self.log_frame.pack(fill="both", expand=True)

    def _toggle(self):
        T = self.app.theme
        if self._running:
            self._elapsed += time.time() - self._start_time
            self._running = False
            self.btn_toggle.config(text="▶ Resume", bg=T["success"])
            self.status_lbl.config(text="Paused")
        else:
            self._running = True
            self._start_time = time.time()
            self.btn_toggle.config(text="⏸ Pause", bg=T["accent"])
            self.status_lbl.config(text=f"Flowing on: {self._task_var.get()}")
            self._tick()

    def _tick(self):
        if not self._running: return
        elapsed = self._elapsed + (time.time() - self._start_time)
        h = int(elapsed) // 3600
        m = (int(elapsed) % 3600) // 60
        s = int(elapsed) % 60
        self.big_lbl.config(text=f"{h:02d}:{m:02d}:{s:02d}")
        self.after(1000, self._tick)

    def _end_session(self):
        if self._running:
            self._elapsed += time.time() - self._start_time
            self._running = False
        if self._elapsed < 1:
            return
        self._sessions.append({
            "task": self._task_var.get(),
            "secs": self._elapsed,
        })
        self._elapsed = 0.0
        self.btn_toggle.config(text="▶ Start Focus", bg=self.app.theme["accent"])
        self.big_lbl.config(text="00:00:00")
        self.status_lbl.config(text="Session logged!")
        self._rebuild_log()
        self._rebuild_streak()

    def _rebuild_streak(self):
        T = self.app.theme
        for w in self.streak_frame.winfo_children():
            w.destroy()
        recent = self._sessions[-8:]
        for s in recent:
            mins = int(s["secs"]) // 60
            h = min(60, mins)
            bar = tk.Frame(self.streak_frame, bg=T["accent"],
                           width=max(8, h), height=24)
            bar.pack(side="left", padx=2)
            bar.pack_propagate(False)

    def _rebuild_log(self):
        T = self.app.theme
        for w in self.log_frame.winfo_children():
            w.destroy()
        for s in reversed(self._sessions[-6:]):
            m = int(s["secs"]) // 60
            sec = int(s["secs"]) % 60
            row = tk.Frame(self.log_frame, bg=T["surface2"])
            row.pack(fill="x", pady=2, ipady=4)
            tk.Label(row, text=s["task"], font=self.app.font_body,
                     fg=T["text"], bg=T["surface2"]).pack(side="left", padx=10)
            tk.Label(row, text=f"{m}m {sec}s", font=self.app.font_body,
                     fg=T["accent"], bg=T["surface2"]).pack(side="right", padx=10)

    def apply_theme(self, T):
        super().apply_theme(T)


# ═════════════════════════════════════════════════════════════════════════════
# 4. 52 / 17 RULE TIMER
# ═════════════════════════════════════════════════════════════════════════════
class Rule5217Panel(ToolPanel):
    WORK_SECS  = 52 * 60
    BREAK_SECS = 17 * 60
    ARC        = 340

    def __init__(self, parent, app, back_cb):
        super().__init__(parent, app, back_cb, "52 / 17 Rule", "⚡")
        self._running   = False
        self._remaining = self.WORK_SECS
        self._total     = self.WORK_SECS
        self._session   = "Work"
        self._rounds    = 0
        self._build()

    def _build(self):
        T = self.app.theme
        center = tk.Frame(self, bg=T["bg"])
        center.pack(expand=True)

        tk.Label(center,
                 text="Work intensely for 52 min · Rest fully for 17 min",
                 font=self.app.font_small, fg=T["subtext"], bg=T["bg"]).pack(pady=(4, 2))

        self.session_lbl = tk.Label(center, text="⚡  WORK — 52 MIN",
                                    font=self.app.font_title, fg=T["accent"], bg=T["bg"])
        self.session_lbl.pack(pady=(4, 2))

        self.rounds_lbl = tk.Label(center, text="Cycle 1",
                                   font=self.app.font_label, fg=T["subtext"], bg=T["bg"])
        self.rounds_lbl.pack()

        self.canvas = tk.Canvas(center, width=self.ARC, height=self.ARC,
                                bg=T["bg"], highlightthickness=0)
        self.canvas.pack(pady=8)

        btn_row = tk.Frame(center, bg=T["bg"])
        btn_row.pack(pady=10)
        self.btn_start = tk.Button(btn_row, text="▶", font=self.app.font_medium,
                                   bg=T["accent"], fg=T["tab_text_act"],
                                   relief="flat", width=3, cursor="hand2",
                                   command=self._toggle)
        self.btn_start.pack(side="left", padx=8)
        tk.Button(btn_row, text="↺", font=self.app.font_medium,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  width=3, cursor="hand2", command=self._reset).pack(side="left", padx=8)

        self._draw(self._remaining, 1.0)

    def _toggle(self):
        if self._running:
            self._running = False; self.btn_start.config(text="▶")
        else:
            self._running = True;  self.btn_start.config(text="⏸"); self._tick()

    def _reset(self):
        self._running = False; self._remaining = self.WORK_SECS
        self._total   = self.WORK_SECS; self._session = "Work"; self._rounds = 0
        self.btn_start.config(text="▶")
        self.session_lbl.config(text="⚡  WORK — 52 MIN")
        self.rounds_lbl.config(text="Cycle 1")
        self._draw(self._remaining, 1.0)

    def _tick(self):
        if not self._running: return
        if self._remaining <= 0:
            self._running = False; self.btn_start.config(text="▶")
            self.app.ring_alarm(f"{self._session} session done!", "Urgent Alert")
            if self._session == "Work":
                self._rounds += 1; self._session = "Break"
                self._remaining = self.BREAK_SECS; self._total = self.BREAK_SECS
                self.session_lbl.config(text="☕  BREAK — 17 MIN")
            else:
                self._session = "Work"
                self._remaining = self.WORK_SECS; self._total = self.WORK_SECS
                self.session_lbl.config(text="⚡  WORK — 52 MIN")
            self.rounds_lbl.config(text=f"Cycle {self._rounds + 1}")
            self._draw(self._remaining, 1.0); return
        self._draw(self._remaining, self._remaining / self._total)
        self._remaining -= 1
        self.after(1000, self._tick)

    def _draw(self, secs, frac):
        T = self.app.theme; c = self.canvas; c.delete("all")
        S = self.ARC; cx = cy = S // 2; r = S // 2 - 28
        color = T["accent"] if self._session == "Work" else T["success"]
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=T["border"], width=10, fill=T["bg"])
        if frac > 0:
            c.create_arc(cx-r, cy-r, cx+r, cy+r, start=90,
                         extent=-frac*359.9, outline=color, width=10, style="arc")
        h = secs // 3600; m = (secs % 3600) // 60; s = secs % 60
        time_txt = f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
        c.create_text(cx, cy - 10, text=time_txt,
                      font=("Courier New", 40, "bold"), fill=T["text"])
        c.create_text(cx, cy + 34, text=self._session.upper(),
                      font=("Helvetica", 11, "bold"), fill=color)

    def apply_theme(self, T):
        super().apply_theme(T)
        self.canvas.configure(bg=T["bg"])
        self._draw(self._remaining, self._remaining / max(self._total, 1))


# ═════════════════════════════════════════════════════════════════════════════
# 5. 90-MINUTE FOCUS SESSION
# ═════════════════════════════════════════════════════════════════════════════
class Focus90Panel(ToolPanel):
    TOTAL_SECS = 90 * 60
    ARC        = 340

    def __init__(self, parent, app, back_cb):
        super().__init__(parent, app, back_cb, "90-Min Focus", "🧠")
        self._running   = False
        self._remaining = self.TOTAL_SECS
        self._build()

    def _build(self):
        T = self.app.theme
        center = tk.Frame(self, bg=T["bg"])
        center.pack(expand=True)

        tk.Label(center,
                 text="One full ultradian rhythm — deep, uninterrupted creative work",
                 font=self.app.font_small, fg=T["subtext"], bg=T["bg"],
                 wraplength=420).pack(pady=(4, 8))

        self.canvas = tk.Canvas(center, width=self.ARC, height=self.ARC,
                                bg=T["bg"], highlightthickness=0)
        self.canvas.pack(pady=4)

        # Milestone markers
        milestone_frame = tk.Frame(center, bg=T["bg"])
        milestone_frame.pack(pady=4)
        for mins, label in [(30,"Warm-up\ndone"),(60,"Peak\nflow"),(90,"Deep\nwork ✓")]:
            f = tk.Frame(milestone_frame, bg=T["bg"])
            f.pack(side="left", padx=14)
            tk.Label(f, text=f"{mins}m", font=("Courier New", 13, "bold"),
                     fg=T["accent"], bg=T["bg"]).pack()
            tk.Label(f, text=label, font=self.app.font_label,
                     fg=T["subtext"], bg=T["bg"], justify="center").pack()

        btn_row = tk.Frame(center, bg=T["bg"])
        btn_row.pack(pady=10)
        self.btn_start = tk.Button(btn_row, text="▶", font=self.app.font_medium,
                                   bg=T["accent"], fg=T["tab_text_act"],
                                   relief="flat", width=3, cursor="hand2",
                                   command=self._toggle)
        self.btn_start.pack(side="left", padx=8)
        tk.Button(btn_row, text="↺", font=self.app.font_medium,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  width=3, cursor="hand2", command=self._reset).pack(side="left", padx=8)

        self._draw(self._remaining, 1.0)

    def _toggle(self):
        if self._running:
            self._running = False; self.btn_start.config(text="▶")
        else:
            self._running = True;  self.btn_start.config(text="⏸"); self._tick()

    def _reset(self):
        self._running = False; self._remaining = self.TOTAL_SECS
        self.btn_start.config(text="▶"); self._draw(self._remaining, 1.0)

    def _tick(self):
        if not self._running: return
        if self._remaining <= 0:
            self._running = False; self.btn_start.config(text="▶")
            self.app.ring_alarm("90-Min session complete!", "Classic Bell")
            self._draw(0, 0); return
        self._draw(self._remaining, self._remaining / self.TOTAL_SECS)
        self._remaining -= 1
        self.after(1000, self._tick)

    def _draw(self, secs, frac):
        T = self.app.theme; c = self.canvas; c.delete("all")
        S = self.ARC; cx = cy = S // 2; r = S // 2 - 28
        # three-segment background hint
        for seg, col in [(1.0,"#1a2a1a"),(2/3,"#1a1a2a"),(1/3,"#2a1a1a")]:
            sr = int(r * seg)
            c.create_oval(cx-sr, cy-sr, cx+sr, cy+sr,
                          outline=col, width=1, fill="")
        c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=T["border"], width=10, fill=T["bg"])
        if frac > 0:
            c.create_arc(cx-r, cy-r, cx+r, cy+r, start=90,
                         extent=-frac*359.9, outline=T["accent"], width=10, style="arc")
        # milestone dots
        for pct in [1/3, 2/3]:
            angle = math.radians(pct * 360 - 90)
            dx = cx + r * math.cos(angle)
            dy = cy + r * math.sin(angle)
            achieved = frac <= (1 - pct)
            col = T["success"] if achieved else T["border"]
            c.create_oval(dx-5, dy-5, dx+5, dy+5, fill=col, outline="")
        m = secs // 60; s = secs % 60
        c.create_text(cx, cy - 10, text=f"{m:02d}:{s:02d}",
                      font=("Courier New", 40, "bold"), fill=T["text"])
        elapsed_m = (self.TOTAL_SECS - secs) // 60
        c.create_text(cx, cy + 34, text=f"{elapsed_m} min elapsed",
                      font=("Helvetica", 10), fill=T["subtext"])

    def apply_theme(self, T):
        super().apply_theme(T)
        self.canvas.configure(bg=T["bg"])
        self._draw(self._remaining, self._remaining / self.TOTAL_SECS)


# ═════════════════════════════════════════════════════════════════════════════
# 6. 3-3-3 METHOD
# ═════════════════════════════════════════════════════════════════════════════
class Method333Panel(ToolPanel):
    def __init__(self, parent, app, back_cb):
        super().__init__(parent, app, back_cb, "3-3-3 Method", "📋")
        self._running    = False
        self._phase      = 0   # 0=deep work, 1=urgent tasks, 2=maintenance
        self._remaining  = 3 * 3600
        self._build()

    PHASES = [
        ("🧠  3 Hours Deep Work",   3*3600, "Focus on your single most important project."),
        ("⚡  3 Urgent Tasks",       None,  "Complete 3 time-sensitive tasks back-to-back."),
        ("🔧  3 Maintenance Items",  None,  "Handle 3 small chores or admin items."),
    ]

    def _build(self):
        T = self.app.theme
        main = tk.Frame(self, bg=T["bg"])
        main.pack(expand=True, fill="both", padx=40)

        tk.Label(main,
                 text="A daily productivity framework for clarity and momentum",
                 font=self.app.font_small, fg=T["subtext"], bg=T["bg"]).pack(pady=(4, 12))

        # ── Phase 1: Deep Work Timer ──────────────────────────────────────
        sec1 = self._section(main, "🧠  3 Hours — Deep Work", T)
        tk.Label(sec1, text="Focus on your single most important project for 3 uninterrupted hours.",
                 font=self.app.font_small, fg=T["subtext"], bg=T["surface2"],
                 wraplength=500, justify="left").pack(anchor="w", padx=12, pady=(0, 6))

        timer_row = tk.Frame(sec1, bg=T["surface2"])
        timer_row.pack(fill="x", padx=12, pady=(0, 10))
        self.deep_lbl = tk.Label(timer_row, text="03:00:00",
                                 font=("Courier New", 32, "bold"),
                                 fg=T["accent"], bg=T["surface2"])
        self.deep_lbl.pack(side="left", padx=(0, 16))
        self.btn_deep = tk.Button(timer_row, text="▶ Start",
                                  font=self.app.font_small,
                                  bg=T["accent"], fg=T["tab_text_act"],
                                  relief="flat", padx=10, pady=4, cursor="hand2",
                                  command=self._toggle_deep)
        self.btn_deep.pack(side="left", padx=4)
        tk.Button(timer_row, text="↺", font=self.app.font_small,
                  bg=T["surface"], fg=T["text"], relief="flat",
                  padx=8, pady=4, cursor="hand2",
                  command=self._reset_deep).pack(side="left", padx=4)

        # ── Phase 2: Urgent Tasks ─────────────────────────────────────────
        sec2 = self._section(main, "⚡  3 Urgent Tasks", T)
        tk.Label(sec2, text="Tick off 3 time-sensitive tasks. Check each when done.",
                 font=self.app.font_small, fg=T["subtext"], bg=T["surface2"],
                 wraplength=500).pack(anchor="w", padx=12, pady=(0, 6))
        self.urgent_vars = []
        self.urgent_entries = []
        for i in range(3):
            row = tk.Frame(sec2, bg=T["surface2"])
            row.pack(fill="x", padx=12, pady=2)
            var = tk.BooleanVar()
            cb = tk.Checkbutton(row, variable=var, bg=T["surface2"],
                                fg=T["accent"], selectcolor=T["surface"],
                                activebackground=T["surface2"], cursor="hand2")
            cb.pack(side="left")
            ent = tk.Entry(row, font=self.app.font_body, bg=T["surface"],
                           fg=T["text"], relief="flat", bd=3,
                           insertbackground=T["accent"],
                           placeholder_text=f"Urgent task {i+1}")
            ent.insert(0, f"Urgent task {i+1}")
            ent.pack(side="left", fill="x", expand=True, padx=4)
            self.urgent_vars.append(var)
            self.urgent_entries.append(ent)
        tk.Frame(sec2, bg=T["surface2"], height=8).pack()

        # ── Phase 3: Maintenance Items ────────────────────────────────────
        sec3 = self._section(main, "🔧  3 Maintenance Items", T)
        tk.Label(sec3, text="Knock out 3 small chores or admin items to keep things tidy.",
                 font=self.app.font_small, fg=T["subtext"], bg=T["surface2"],
                 wraplength=500).pack(anchor="w", padx=12, pady=(0, 6))
        self.maint_vars = []
        self.maint_entries = []
        for i in range(3):
            row = tk.Frame(sec3, bg=T["surface2"])
            row.pack(fill="x", padx=12, pady=2)
            var = tk.BooleanVar()
            cb = tk.Checkbutton(row, variable=var, bg=T["surface2"],
                                fg=T["accent"], selectcolor=T["surface"],
                                activebackground=T["surface2"], cursor="hand2")
            cb.pack(side="left")
            ent = tk.Entry(row, font=self.app.font_body, bg=T["surface"],
                           fg=T["text"], relief="flat", bd=3,
                           insertbackground=T["accent"])
            ent.insert(0, f"Maintenance item {i+1}")
            ent.pack(side="left", fill="x", expand=True, padx=4)
            self.maint_vars.append(var)
            self.maint_entries.append(ent)

        # Reset all
        tk.Button(main, text="↺  Reset All", font=self.app.font_body,
                  bg=T["surface2"], fg=T["text"], relief="flat",
                  padx=14, pady=6, cursor="hand2",
                  command=self._reset_all).pack(pady=12)

        # Internal timer state
        self._deep_running   = False
        self._deep_remaining = 3 * 3600
        self._deep_start     = None
        self._deep_elapsed   = 0.0

    def _section(self, parent, title, T):
        frame = tk.Frame(parent, bg=T["surface2"],
                         highlightbackground=T["border"], highlightthickness=1)
        frame.pack(fill="x", pady=6)
        tk.Label(frame, text=title, font=self.app.font_title,
                 fg=T["text"], bg=T["surface2"]).pack(anchor="w", padx=12, pady=(10, 4))
        return frame

    def _toggle_deep(self):
        T = self.app.theme
        if self._deep_running:
            self._deep_elapsed += time.time() - self._deep_start
            self._deep_running = False
            self.btn_deep.config(text="▶ Resume", bg=T["success"])
        else:
            self._deep_start   = time.time()
            self._deep_running = True
            self.btn_deep.config(text="⏸ Pause", bg=T["accent"])
            self._tick_deep()

    def _tick_deep(self):
        if not self._deep_running: return
        elapsed = self._deep_elapsed + (time.time() - self._deep_start)
        remaining = max(0, 3 * 3600 - int(elapsed))
        h = remaining // 3600; m = (remaining % 3600) // 60; s = remaining % 60
        self.deep_lbl.config(text=f"{h:02d}:{m:02d}:{s:02d}")
        if remaining <= 0:
            self._deep_running = False
            self.btn_deep.config(text="✓ Done!")
            self.app.ring_alarm("Deep work block complete!", "Soft Chime")
            return
        self.after(1000, self._tick_deep)

    def _reset_deep(self):
        self._deep_running = False; self._deep_elapsed = 0.0
        self.deep_lbl.config(text="03:00:00")
        self.btn_deep.config(text="▶ Start", bg=self.app.theme["accent"])

    def _reset_all(self):
        self._reset_deep()
        for v, e, default in zip(
            self.urgent_vars + self.maint_vars,
            self.urgent_entries + self.maint_entries,
            [f"Urgent task {i+1}" for i in range(3)] +
            [f"Maintenance item {i+1}" for i in range(3)]
        ):
            v.set(False)
            e.delete(0, "end")
            e.insert(0, default)

    def apply_theme(self, T):
        super().apply_theme(T)


# ─── Entry point ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Check for pytz
    try:
        import pytz
    except ImportError:
        import subprocess, sys
        print("Installing pytz...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pytz"])
        import pytz

    app = AnantaApp()
    app.mainloop()
