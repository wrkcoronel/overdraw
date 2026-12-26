import tkinter as tk

from overdraw.capture.screen import active_monitor
from overdraw.shared.theme import ACTIVE, BORDER, BUTTON, FONT, HOVER, PANEL, TEXT, floating_window, text_button


class UpdateWindow:
    """Janelinha no canto da tela. Não é modal, para o atalho continuar funcionando."""

    def __init__(self, root, is_drawing_open):
        self._root = root
        self._is_drawing_open = is_drawing_open
        self._window = None
        self._bar = None

    @property
    def is_open(self):
        return self._window is not None

    def show(self, message, *buttons, has_progress=False):
        self.close()
        self._window = floating_window(self._root, bg=PANEL, padx=16, pady=14, highlightthickness=1,
                                       highlightbackground=BORDER)
        self._window.withdraw()
        tk.Label(self._window, text="Atualização", bg=PANEL, fg=TEXT, font=(FONT, 11, "bold")).pack(anchor="w")
        tk.Label(self._window, text=message, bg=PANEL, fg=TEXT, font=(FONT, 10), justify="left",
                 wraplength=300).pack(anchor="w", pady=(4, 12))
        if has_progress:
            self._add_bar()
        self._add_buttons(buttons)
        self.reveal()

    def set_progress(self, progress):
        self._bar.place(relwidth=progress)

    def reveal(self):
        """Com o desenho aberto, a janelinha espera ele fechar."""
        if not self.is_open or self._is_drawing_open():
            return
        self._window.update_idletasks()
        _, _, right, bottom = active_monitor()
        left = right - self._window.winfo_reqwidth() - 20
        top = bottom - self._window.winfo_reqheight() - 70
        self._window.geometry(f"+{left}+{top}")
        self._window.deiconify()
        self._window.lift()

    def hide(self):
        self._window.withdraw()

    def close(self):
        if self.is_open:
            self._window.destroy()
            self._window = self._bar = None

    def _add_bar(self):
        track = tk.Frame(self._window, bg=BUTTON, width=300, height=6)
        track.pack(fill="x", pady=(0, 12))
        self._bar = tk.Frame(track, bg=ACTIVE)
        self._bar.place(x=0, y=0, relheight=1, relwidth=0)

    def _add_buttons(self, buttons):
        row = tk.Frame(self._window, bg=PANEL)
        row.pack(fill="x")
        for index, (text, command) in enumerate(buttons):
            is_main = index == 0 and len(buttons) > 1
            button = text_button(row, text, command, ACTIVE if is_main else BUTTON, padx=14, width=11,
                                 activebackground=HOVER)
            button.pack(side="left", expand=True, fill="x", padx=2)
