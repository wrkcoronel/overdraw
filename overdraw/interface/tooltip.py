import tkinter as tk

from overdraw.shared.theme import FONT, INK, INK_LINE, PAPER

DELAY_MILLISECONDS = 400
GAP = 6


class Tooltip:
    """Dica que aparece ao lado do painel quando o mouse para em um botão."""

    def __init__(self, canvas, panel):
        self._canvas = canvas
        self._panel = panel
        self._job = None
        self._label = None

    def attach(self, button, text):
        button.bind("<Enter>", lambda event: self._schedule(button, text), add="+")
        button.bind("<Leave>", lambda event: self._hide(), add="+")
        button.bind("<ButtonPress-1>", lambda event: self._hide(), add="+")

    def _schedule(self, button, text):
        self._hide()
        self._job = self._canvas.after(DELAY_MILLISECONDS, lambda: self._show(button, text))

    def _show(self, button, text):
        self._hide()
        self._label = tk.Label(self._canvas, text=text, bg=INK, fg=PAPER, font=(FONT, 9), padx=8, pady=3,
                               highlightthickness=1, highlightbackground=INK_LINE)
        x = self._panel.winfo_x() + self._panel.winfo_width() + GAP
        if x + self._label.winfo_reqwidth() > self._canvas.winfo_width():
            x = self._panel.winfo_x() - self._label.winfo_reqwidth() - GAP
        self._label.place(x=x, y=button.winfo_rooty() - self._canvas.winfo_rooty() + 2)

    def _hide(self):
        if self._job:
            self._canvas.after_cancel(self._job)
            self._job = None
        if self._label is not None:
            self._label.destroy()
            self._label = None
