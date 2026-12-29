import ctypes
import tkinter as tk

from overdraw.capture.screen import active_monitor
from overdraw.shared.theme import DANGER, FONT, INK, INK_LINE, PAPER, PAPER_MUTED, dark_menu, floating_window
from overdraw.shared.window_style import give_keyboard_back
from overdraw.timer.clock import COUNTDOWN, PRESET_MINUTES, STOPWATCH, Clock, format_seconds, preset_name

TICK_MILLISECONDS = 200
BLINKS = 30  # cerca de 6 segundos piscando
DRAG_DISTANCE = 4
INFORMATION_SOUND = 0x40


class TimerWindow:
    """Janelinha do cronômetro. Fica no topo mesmo com o desenho fechado."""

    def __init__(self, root):
        self._root = root
        self._clock = Clock()
        self._window = None
        self._label = None
        self._job = None
        self._blinks = 0
        self._drag_from = (0, 0)
        self._was_dragged = False

    def toggle(self):
        if self._window is not None:
            self.close()
        else:
            self.open(STOPWATCH)

    def open(self, mode, total=None):
        self._clock.start(mode, total)
        self._blinks = 0
        if self._window is None:
            self._build()
        self._label.configure(bg=INK)
        self._tick()

    def close(self):
        self._root.after_cancel(self._job)
        self._window.destroy()
        self._job = self._window = self._label = None

    def raise_above_drawing(self):
        if self._window is not None:
            self._window.lift()
            self._window.attributes("-topmost", True)

    def _build(self):
        self._window = floating_window(self._root, bg=INK_LINE)
        self._label = tk.Label(self._window, text="00:00", bg=INK, fg=PAPER, font=(FONT, 28, "bold"),
                               padx=18, pady=6, cursor="fleur")
        self._label.pack(padx=1, pady=1)
        self._label.bind("<ButtonPress-1>", self._on_press)
        self._label.bind("<B1-Motion>", self._on_drag)
        self._label.bind("<ButtonRelease-1>", self._on_release)
        self._label.bind("<ButtonPress-3>", self._open_menu)
        self._window.update_idletasks()
        _, top, right, _ = active_monitor()
        self._window.geometry(f"+{right - self._window.winfo_reqwidth() - 24}+{top + 24}")
        self._window.bind("<ButtonRelease-1>", lambda event: self._give_keyboard_back())

    def _open_menu(self, event):
        menu = dark_menu(self._window)
        menu.add_command(label="Zerar", command=self._reset)
        menu.add_separator()
        menu.add_command(label="Cronômetro", command=lambda: self.open(STOPWATCH))
        presets = dark_menu(menu)
        add_presets(presets, self)
        menu.add_cascade(label="Temporizador", menu=presets)
        if self._clock.mode == COUNTDOWN:
            menu.add_command(label="+1 min", command=lambda: self._adjust(60))
            menu.add_command(label="−1 min", command=lambda: self._adjust(-60))
        menu.add_separator()
        menu.add_command(label="Fechar", command=self.close)
        menu.tk_popup(event.x_root, event.y_root)
        self._give_keyboard_back()

    def _give_keyboard_back(self):
        give_keyboard_back(self._root, self.raise_above_drawing)

    def _reset(self):
        self._clock.reset()
        self._refresh()

    def _adjust(self, seconds):
        self._clock.adjust(seconds)
        self._refresh()

    def _refresh(self):
        if not self._clock.is_over:
            self._blinks = 0
        self._tick()

    def _tick(self):
        if self._job:  # evita duas contagens em paralelo
            self._root.after_cancel(self._job)
        if self._clock.finish_if_due():
            self._blinks = BLINKS
            ctypes.windll.user32.MessageBeep(INFORMATION_SOUND)
        foreground, background = self._colors()
        self._label.configure(text=format_seconds(self._clock.seconds), fg=foreground, bg=background)
        self._job = self._root.after(TICK_MILLISECONDS, self._tick)

    def _colors(self):
        if not self._clock.is_over:
            return (PAPER if self._clock.is_running else PAPER_MUTED), INK
        if self._blinks > 0:
            self._blinks -= 1
            if self._blinks % 2:
                return "white", DANGER
        return "#ff6b6b", INK

    def _on_press(self, event):
        self._drag_from = (event.x_root, event.y_root)
        self._was_dragged = False

    def _on_drag(self, event):
        dx, dy = event.x_root - self._drag_from[0], event.y_root - self._drag_from[1]
        if not self._was_dragged and abs(dx) + abs(dy) < DRAG_DISTANCE:
            return
        self._was_dragged = True
        self._drag_from = (event.x_root, event.y_root)
        self._window.geometry(f"+{self._window.winfo_x() + dx}+{self._window.winfo_y() + dy}")

    def _on_release(self, event):
        if self._was_dragged:
            return
        if self._clock.is_over:
            self.open(COUNTDOWN)
            return
        self._clock.toggle()
        self._tick()


def add_presets(menu, timer):
    for minutes in PRESET_MINUTES:
        menu.add_command(label=preset_name(minutes),
                         command=lambda seconds=minutes * 60: timer.open(COUNTDOWN, seconds))
