import tkinter as tk
from tkinter import messagebox
import threading
import time
import math
import data
import notifier

BG       = "#000000"
GREEN    = "#00ff88"
GOLD     = "#ffd700"
RED      = "#ff4466"
GRAY     = "#222222"
GRAY2    = "#444444"
GRAY3    = "#666666"
WHITE    = "#ffffff"
POPUP_BG = "#0d0d0d"
INPUT_BG = "#1a1a1a"

def lerp_hex(c1, c2, t):
    r1,g1,b1 = int(c1[1:3],16),int(c1[3:5],16),int(c1[5:7],16)
    r2,g2,b2 = int(c2[1:3],16),int(c2[3:5],16),int(c2[5:7],16)
    return f"#{int(r1+(r2-r1)*t):02x}{int(g1+(g2-g1)*t):02x}{int(b1+(b2-b1)*t):02x}"

# ── In-app notification bar ───────────────────────────────────────────────────
class NotifBar(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg="#111111", pady=14)
        self._label = tk.Label(self, text="", bg="#111111", fg=WHITE,
                               font=("Consolas", 13, "bold"))
        self._label.pack()
        self._sub = tk.Label(self, text="", bg="#111111", fg=GRAY3,
                             font=("Consolas", 10))
        self._sub.pack()
        self._job = None

    def show(self, title, sub=""):
        self._label.config(text=title)
        self._sub.config(text=sub)
        self.place(relx=0.5, rely=0.08, anchor="n", relwidth=0.4)
        self.lift()
        if self._job:
            self.after_cancel(self._job)
        self._job = self.after(3000, self._hide)

    def _hide(self):
        self.place_forget()


# ── Settings Popup ────────────────────────────────────────────────────────────
class SettingsPopup(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.on_save = on_save
        self.title("Settings")
        self.configure(bg=POPUP_BG)
        self.resizable(False, False)
        self.grab_set()
        d = data.load()
        self._focus_var = tk.StringVar(value=str(d["focus_days"]))
        self._task_rows = []
        self._build(d["sessions"])
        self._center(parent)

    def _center(self, parent):
        self.update_idletasks()
        px = parent.winfo_x() + parent.winfo_width()  // 2
        py = parent.winfo_y() + parent.winfo_height() // 2
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        self.geometry(f"+{px - w//2}+{py - h//2}")

    def _build(self, sessions):
        tk.Label(self, text="SETTINGS", bg=POPUP_BG, fg=WHITE,
                 font=("Consolas", 13, "bold")).pack(pady=(24, 16))

        row = tk.Frame(self, bg=POPUP_BG)
        row.pack(fill="x", padx=32, pady=4)
        tk.Label(row, text="Focus Days", bg=POPUP_BG, fg=GRAY3,
                 font=("Consolas", 11), width=14, anchor="w").pack(side="left")
        tk.Entry(row, textvariable=self._focus_var, bg=INPUT_BG, fg=GOLD,
                 font=("Consolas", 12), width=6, relief="flat",
                 insertbackground=GOLD).pack(side="left", ipady=4, padx=(8, 0))
        tk.Label(row, text="days", bg=POPUP_BG, fg=GRAY3,
                 font=("Consolas", 10)).pack(side="left", padx=(6, 0))

        tk.Frame(self, bg=GRAY, height=1).pack(fill="x", padx=32, pady=14)

        th = tk.Frame(self, bg=POPUP_BG)
        th.pack(fill="x", padx=32, pady=(0, 8))
        tk.Label(th, text="TASKS", bg=POPUP_BG, fg=GRAY3,
                 font=("Consolas", 10)).pack(side="left")
        tk.Button(th, text="+ Add", bg=GRAY, fg=WHITE,
                  font=("Consolas", 10), relief="flat",
                  padx=10, pady=2, cursor="hand2",
                  command=self._add_row).pack(side="right")

        self._rows_frame = tk.Frame(self, bg=POPUP_BG)
        self._rows_frame.pack(fill="x", padx=32)

        for s in sessions:
            self._add_row(s["label"], s["minutes"])

        tk.Frame(self, bg=GRAY, height=1).pack(fill="x", padx=32, pady=14)

        btn_row = tk.Frame(self, bg=POPUP_BG)
        btn_row.pack(pady=(0, 24))
        tk.Button(btn_row, text="SAVE", bg=GREEN, fg=BG,
                  font=("Consolas", 12, "bold"), relief="flat",
                  padx=24, pady=8, cursor="hand2",
                  command=self._save).pack(side="left", padx=6)
        tk.Button(btn_row, text="CANCEL", bg=GRAY, fg=GRAY3,
                  font=("Consolas", 12), relief="flat",
                  padx=24, pady=8, cursor="hand2",
                  command=self.destroy).pack(side="left", padx=6)

    def _add_row(self, label="", minutes=60):
        lv = tk.StringVar(value=label)
        mv = tk.StringVar(value=str(minutes))
        row = tk.Frame(self._rows_frame, bg=POPUP_BG)
        row.pack(fill="x", pady=3)
        tk.Entry(row, textvariable=lv, bg=INPUT_BG, fg=WHITE,
                 font=("Consolas", 11), width=18, relief="flat",
                 insertbackground=WHITE).pack(side="left", ipady=5)
        tk.Entry(row, textvariable=mv, bg=INPUT_BG, fg=GREEN,
                 font=("Consolas", 11), width=6, relief="flat",
                 insertbackground=GREEN).pack(side="left", padx=(8, 0), ipady=5)
        tk.Label(row, text="min", bg=POPUP_BG, fg=GRAY3,
                 font=("Consolas", 10)).pack(side="left", padx=(6, 0))
        entry = (lv, mv, row)
        self._task_rows.append(entry)
        tk.Button(row, text="x", bg=POPUP_BG, fg=RED,
                  font=("Consolas", 11), relief="flat", cursor="hand2", bd=0,
                  activebackground=POPUP_BG, activeforeground=RED,
                  command=lambda e=entry: self._delete_row(e)
                  ).pack(side="left", padx=(10, 0))

    def _delete_row(self, entry):
        if len(self._task_rows) <= 1:
            messagebox.showwarning("Warning", "At least 1 task required.", parent=self)
            return
        _, _, row = entry
        row.destroy()
        self._task_rows.remove(entry)

    def _save(self):
        try:
            focus_days = int(self._focus_var.get())
            assert 1 <= focus_days <= 365
        except:
            messagebox.showerror("Invalid", "Focus days must be 1-365.", parent=self)
            return
        sessions = []
        for lv, mv, _ in self._task_rows:
            label = lv.get().strip()
            if not label:
                messagebox.showerror("Invalid", "Task name cannot be empty.", parent=self)
                return
            try:
                mins = int(mv.get())
                assert 1 <= mins <= 480
            except:
                messagebox.showerror("Invalid", f"'{label}': minutes must be 1-480.", parent=self)
                return
            sessions.append({"label": label, "minutes": mins})
        data.save_settings(focus_days, sessions)
        self.on_save()
        self.destroy()


# ── Main App ──────────────────────────────────────────────────────────────────
class FocusApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Protocol X")
        self.configure(bg=BG)
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda e: self.attributes("-fullscreen", False))
        self.bind("<F11>",    lambda e: self.attributes("-fullscreen", True))
        self.bind("<Configure>", lambda e: self._on_resize())

        self._running       = False
        self._remaining     = 0
        self._total         = 0
        self._session_index = 0
        self._pulse_dir     = 1
        self._pulse_alpha   = 0.3
        self._resize_job    = None
        self._card_widgets  = []

        self._build_ui()
        self._notif = NotifBar(self)
        self._refresh_all()

    def _build_ui(self):
        # Top bar
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=32, pady=(18, 0))

        self.title_label = tk.Label(top, text="", bg=BG, fg=GRAY3,
                                    font=("Consolas", 11))
        self.title_label.pack(side="left")

        tk.Button(top, text="Settings", bg=BG, fg=GRAY3,
                  font=("Consolas", 11), relief="flat", bd=0,
                  cursor="hand2", activebackground=BG, activeforeground=WHITE,
                  command=self._open_settings).pack(side="right")

        # Center container
        self.center = tk.Frame(self, bg=BG)
        self.center.pack(expand=True, fill="both")

        self.inner = tk.Frame(self.center, bg=BG)
        self.inner.place(relx=0.5, rely=0.5, anchor="center")

        self.cards_frame = tk.Frame(self.inner, bg=BG)
        self.cards_frame.pack(pady=(0, 20))

        self.ring_canvas = tk.Canvas(self.inner, bg=BG, highlightthickness=0)
        self.ring_canvas.pack()

        btn_frame = tk.Frame(self.inner, bg=BG)
        btn_frame.pack(pady=24)

        self.start_btn = tk.Button(
            btn_frame, text="START", bg=GREEN, fg=BG,
            font=("Consolas", 14, "bold"), relief="flat",
            padx=40, pady=12, cursor="hand2", bd=0,
            activebackground="#00cc66", activeforeground=BG,
            command=self._start)
        self.start_btn.pack(side="left", padx=8)

        self.stop_btn = tk.Button(
            btn_frame, text="STOP", bg=GRAY, fg=GRAY3,
            font=("Consolas", 14, "bold"), relief="flat",
            padx=40, pady=12, cursor="hand2", bd=0,
            state="disabled", command=self._stop)
        self.stop_btn.pack(side="left", padx=8)

        tk.Label(self, text="ESC  windowed   .   F11  fullscreen",
                 bg=BG, fg=GRAY2, font=("Consolas", 9)).pack(side="bottom", pady=10)

    def _on_resize(self):
        if self._resize_job:
            self.after_cancel(self._resize_job)
        self._resize_job = self.after(80, self._apply_resize)

    def _apply_resize(self):
        W = self.winfo_width()
        H = self.winfo_height()
        if W < 10 or H < 10:
            return

        ring = max(180, min(int(min(W, H) * 0.32), 340))
        self._ring_size  = ring
        self._ring_width = max(3, ring // 40)

        self.ring_canvas.config(width=ring, height=ring)

        cx = cy = ring // 2
        self.ring_canvas.delete("all")
        self._ring_time_id  = self.ring_canvas.create_text(
            cx, cy - int(ring * 0.07),
            text="", fill=GREEN,
            font=("Consolas", max(18, ring // 7), "bold"))
        self._ring_label_id = self.ring_canvas.create_text(
            cx, cy + int(ring * 0.1),
            text="READY", fill=GRAY3,
            font=("Consolas", max(9, ring // 22)))

        card_w = max(90, min(int(W * 0.10), 140))
        card_h = max(60, int(card_w * 0.65))
        self._card_w = card_w
        self._card_h = card_h

        for card in self._card_widgets:
            card.configure(width=card_w, height=card_h)

        if self._total > 0:
            fraction = self._remaining / self._total
            color = GREEN if fraction > 0.25 else (GOLD if fraction > 0.1 else RED)
            self._draw_ring(fraction, color)
            self._update_timer_display(self._remaining)
        else:
            self._draw_ring(1.0)
            sessions = data.get_sessions()
            if sessions:
                mins = sessions[self._session_index]["minutes"]
                h = mins // 60
                m = mins % 60
                self.ring_canvas.itemconfig(self._ring_time_id, text=f"{h:02}:{m:02}:00")

    def _rebuild_cards(self):
        for w in self.cards_frame.winfo_children():
            w.destroy()
        self._card_widgets = []
        for i, s in enumerate(data.get_sessions()):
            card = self._make_card(self.cards_frame, i, s)
            card.pack(side="left", padx=6)
            self._card_widgets.append(card)

    def _make_card(self, parent, index, session):
        mins = session["minutes"]
        time_str = f"{mins//60}h" if mins % 60 == 0 else f"{mins//60}h {mins%60}m"
        cw = getattr(self, "_card_w", 120)
        ch = getattr(self, "_card_h", 78)

        frame = tk.Frame(parent, bg=GRAY, cursor="hand2", highlightthickness=0)
        frame.configure(width=cw, height=ch)
        frame.pack_propagate(False)

        tk.Label(frame, text=session["label"], bg=GRAY, fg=WHITE,
                 font=("Consolas", 11, "bold")).pack(expand=True)
        tk.Label(frame, text=time_str, bg=GRAY, fg=GRAY3,
                 font=("Consolas", 9)).pack(pady=(0, 6))

        for w in [frame] + list(frame.winfo_children()):
            w.bind("<Button-1>", lambda e, i=index: self._select_session(i))
        return frame

    def _draw_ring(self, fraction, color=GREEN):
        c  = self.ring_canvas
        c.delete("ring")
        rs = getattr(self, "_ring_size",  260)
        rw = getattr(self, "_ring_width", 6)
        cx = cy = rs // 2
        pad = rw + 2
        x0, y0, x1, y1 = pad, pad, rs - pad, rs - pad

        c.create_arc(x0, y0, x1, y1, start=90, extent=360,
                     style="arc", outline=GRAY, width=rw, tags="ring")
        if fraction > 0:
            c.create_arc(x0, y0, x1, y1, start=90, extent=-360 * fraction,
                         style="arc", outline=color, width=rw, tags="ring")

    def _select_session(self, index):
        if self._running:
            return
        sessions = data.get_sessions()
        index = min(index, len(sessions) - 1)
        self._session_index = index
        mins = sessions[index]["minutes"]
        self._remaining = mins * 60
        self._total     = mins * 60

        for i, card in enumerate(self._card_widgets):
            sel = (i == index)
            bg  = BG if sel else GRAY
            card.configure(bg=bg,
                           highlightthickness=1 if sel else 0,
                           highlightbackground=GREEN)
            for w in card.winfo_children():
                w.configure(bg=bg)

        self._update_timer_display(self._remaining)
        self._draw_ring(1.0)
        self.ring_canvas.itemconfig(self._ring_label_id, text="READY", fill=GRAY3)

    def _refresh_stats(self):
        d     = data.get_today_progress()
        focus = d["focus_days"]
        self.title_label.config(text=f"PROTOCOL X  .  {focus} DAY CHALLENGE")

    def _refresh_all(self):
        self._rebuild_cards()
        self._refresh_stats()
        self.after(100, lambda: self._select_session(0))

    def _open_settings(self):
        if self._running:
            return
        SettingsPopup(self, on_save=self._refresh_all)

    def _start(self):
        if self._running:
            return
        self._running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(bg=RED, fg=WHITE, state="normal")
        self.ring_canvas.itemconfig(self._ring_label_id, text="FOCUSING", fill=GREEN)
        threading.Thread(target=self._run_timer, daemon=True).start()
        self._animate_pulse()

    def _stop(self):
        self._running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(bg=GRAY, fg=GRAY3, state="disabled")
        self._select_session(self._session_index)

    def _run_timer(self):
        while self._remaining > 0 and self._running:
            self.after(0, self._tick)
            time.sleep(1)
            self._remaining -= 1
        if self._running:
            self.after(0, self._on_complete)

    def _tick(self):
        self._update_timer_display(self._remaining)
        fraction = self._remaining / self._total if self._total else 0
        color = GREEN if fraction > 0.25 else (GOLD if fraction > 0.1 else RED)
        self._draw_ring(fraction, color)
        self.ring_canvas.itemconfig(self._ring_time_id, fill=color)

    def _update_timer_display(self, secs):
        h = secs // 3600
        m = (secs % 3600) // 60
        s = secs % 60
        self.ring_canvas.itemconfig(self._ring_time_id, text=f"{h:02}:{m:02}:{s:02}")

    def _animate_pulse(self):
        if not self._running:
            return
        self._pulse_alpha += self._pulse_dir * 0.06
        if self._pulse_alpha >= 1.0:
            self._pulse_alpha, self._pulse_dir = 1.0, -1
        elif self._pulse_alpha <= 0.3:
            self._pulse_alpha, self._pulse_dir = 0.3, 1
        self.ring_canvas.itemconfig(
            self._ring_label_id,
            fill=lerp_hex(GREEN, "#003322", 1 - self._pulse_alpha))
        self.after(50, self._animate_pulse)

    def _on_complete(self):
        self._running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(bg=GRAY, fg=GRAY3, state="disabled")
        session_name = data.get_sessions()[self._session_index]["label"]
        data.complete_session()
        notifier.notify("Session Complete", f"{session_name} done. Stay disciplined.")
        self._notif.show(f"{session_name} Complete", "Stay disciplined. Keep going.")
        self._draw_ring(1.0, GOLD)
        self.ring_canvas.itemconfig(self._ring_time_id, text="DONE", fill=GOLD)
        self.ring_canvas.itemconfig(self._ring_label_id, text="COMPLETE", fill=GOLD)
        self._refresh_stats()
        self.after(2500, lambda: self._select_session(self._session_index))


if __name__ == "__main__":
    app = FocusApp()
    app.mainloop()
