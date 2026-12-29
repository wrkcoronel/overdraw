import os
import subprocess
import time
import tkinter as tk

from overdraw.capture.screen import active_monitor
from overdraw.recording.sound_source import COMPUTER_SOUND, VOICE
from overdraw.shared.theme import DANGER, FONT, INK, INK_HOVER, INK_LINE, PAPER, PAPER_MUTED, floating_window, text_button
from overdraw.shared.window_style import give_keyboard_back, hide_from_capture
from overdraw.timer.clock import format_seconds

TICK_MILLISECONDS = 250
OPEN_MILLISECONDS = 12_000
MARGIN = 20
ABOVE_TASKBAR = 70
SOUNDS = ((COMPUTER_SOUND, "Som do computador"), (VOICE, "Microfone (sua voz)"))


class RecordingWindow:
    """Janelinha da gravação: pergunta os sons, mostra o tempo e, no fim, onde o vídeo ficou."""

    def __init__(self, root, on_stop, close_drawing):
        self._root = root
        self._on_stop = on_stop
        self._close_drawing = close_drawing
        self._window = None
        self._job = None
        self._drag_from = (0, 0)
        self._is_asking = False
        self._choices = {sound: tk.BooleanVar(root, True) for sound, _ in SOUNDS}  # lembra a última escolha

    def toggle_question(self, on_start):
        if self._is_asking:
            self.close()
            return
        frame = self._open()
        self._is_asking = True
        tk.Label(frame, text="Gravar a tela com", bg=INK, fg=PAPER, font=(FONT, 10, "bold")).pack(anchor="w")
        for sound, name in SOUNDS:
            tk.Checkbutton(frame, text=name, variable=self._choices[sound], bg=INK, fg=PAPER, selectcolor=INK_HOVER,
                           activebackground=INK, activeforeground=PAPER, font=(FONT, 10), bd=0,
                           highlightthickness=0, cursor="hand2", takefocus=0).pack(anchor="w", pady=(4, 0))
        tk.Label(frame, text="Sem marcar nada, sai só a imagem", bg=INK, fg=PAPER_MUTED,
                 font=(FONT, 8)).pack(anchor="w", pady=(4, 8))
        row = tk.Frame(frame, bg=INK)
        row.pack(anchor="e")
        self._add_button(row, "Começar", lambda: self._start(on_start))
        self._add_button(row, "Cancelar", self.close)
        self._place()

    def _start(self, on_start):
        self.close()
        on_start([sound for sound, _ in SOUNDS if self._choices[sound].get()])

    def show_recording(self):
        row = self._open()
        started_at = time.monotonic()
        dot = tk.Label(row, text="●", bg=INK, fg=DANGER, font=(FONT, 12), cursor="fleur")
        clock = tk.Label(row, text="00:00", bg=INK, fg=PAPER, font=(FONT, 12, "bold"), width=6, cursor="fleur")
        dot.pack(side="left")
        clock.pack(side="left", padx=(4, 8))
        for part in (row, dot, clock):
            part.bind("<ButtonPress-1>", self._on_press)
            part.bind("<B1-Motion>", self._on_drag)
        self._add_button(row, "Parar", self._on_stop)
        self._place()

        def tick():
            clock.configure(text=format_seconds(int(time.monotonic() - started_at)))
            self._job = self._root.after(TICK_MILLISECONDS, tick)

        tick()

    def show_saving(self):
        self._show_message("Salvando o vídeo...")

    def show_saved(self, path, problem):
        message = f"Vídeo salvo em {path}"
        if problem is not None:
            message += f"\n{problem}"
        self._show_message(message, ("Abrir vídeo", lambda: self._open_outside(os.startfile, path)),
                           ("Abrir pasta", lambda: self._open_outside(subprocess.Popen,
                                                                      ["explorer", "/select,", path])))
        self._job = self._root.after(OPEN_MILLISECONDS, self.close)

    def show_failure(self):
        self._show_message("Não consegui gravar a tela.\nDetalhes em %LOCALAPPDATA%\\Overdraw\\erro.log")

    def raise_above_drawing(self):
        if self._window is not None:
            self._window.lift()
            self._window.attributes("-topmost", True)

    def close(self):
        self._is_asking = False
        if self._job is not None:
            self._root.after_cancel(self._job)
            self._job = None
        if self._window is not None:
            self._window.destroy()
            self._window = None

    def _open_outside(self, open_program, target):
        self._close_drawing()  # senão o programa abriria atrás dele
        open_program(target)

    def _show_message(self, message, *buttons):
        frame = self._open()
        tk.Label(frame, text=message, bg=INK, fg=PAPER, font=(FONT, 10), justify="left",
                 wraplength=340).pack(anchor="w")
        row = tk.Frame(frame, bg=INK)
        row.pack(anchor="e", pady=(8, 0))
        for text, command in buttons:
            self._add_button(row, text, lambda command=command: (self.close(), command()))
        if buttons:
            self._add_button(row, "Fechar", self.close)
        self._place()

    def _open(self):
        self.close()
        self._window = floating_window(self._root, bg=INK_LINE)
        frame = tk.Frame(self._window, bg=INK, padx=12, pady=8)
        frame.pack(padx=1, pady=1)
        return frame

    def _add_button(self, parent, text, command):
        text_button(parent, text, command, INK_HOVER, padx=10, activebackground=INK_LINE).pack(side="left", padx=2)

    def _place(self):
        self._window.update_idletasks()
        _, _, right, bottom = active_monitor()
        left = right - self._window.winfo_reqwidth() - MARGIN
        top = bottom - self._window.winfo_reqheight() - ABOVE_TASKBAR
        self._window.geometry(f"+{left}+{top}")
        self._window.bind("<ButtonRelease-1>", lambda event: give_keyboard_back(self._root, self.raise_above_drawing))
        hide_from_capture(self._window)

    def _on_press(self, event):
        self._drag_from = (event.x_root - self._window.winfo_x(), event.y_root - self._window.winfo_y())

    def _on_drag(self, event):
        self._window.geometry(f"+{event.x_root - self._drag_from[0]}+{event.y_root - self._drag_from[1]}")
