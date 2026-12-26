import tkinter as tk

from PIL import ImageTk

from overdraw.capture.image_file import save_image
from overdraw.capture.screen import active_monitor
from overdraw.shared.theme import ACTIVE, FONT, PANEL, TEXT, floating_window, text_button

OPEN_MILLISECONDS = 10_000
AFTER_MOUSE_MILLISECONDS = 4_000
LARGEST_THUMBNAIL = (320, 200)
COPIED = "Print copiado. Cole com Ctrl+V"
COPY_FAILED = "Não consegui copiar o print"


class SnipWindow:
    """Miniatura do print no canto da tela, como a do Windows."""

    def __init__(self, root, image, was_copied, copy_image, copy_text, read_text, main_thread):
        self._image = image
        self._copy_image = copy_image
        self._copy_text = copy_text
        self._read_text = read_text
        self._main_thread = main_thread
        self._is_reading = False
        self._window = floating_window(root, bg=PANEL, padx=10, pady=10)
        self._build(COPIED if was_copied else COPY_FAILED)
        self._place()
        self._job = self._window.after(OPEN_MILLISECONDS, self.close)
        self._window.bind("<Enter>", lambda event: self._window.after_cancel(self._job))
        self._window.bind("<Leave>", lambda event: self._close_later())

    def close(self):
        self._window.after_cancel(self._job)
        self._window.destroy()

    def _build(self, message):
        thumbnail = self._image.copy()
        thumbnail.thumbnail(LARGEST_THUMBNAIL)
        self._photo = ImageTk.PhotoImage(thumbnail)
        tk.Label(self._window, image=self._photo, bg=PANEL, bd=0).pack()
        self._status = tk.Label(self._window, text=message, bg=PANEL, fg=TEXT, font=(FONT, 10, "bold"),
                                wraplength=320)
        self._status.pack(pady=(8, 6))
        row = tk.Frame(self._window, bg=PANEL)
        row.pack(fill="x")
        for text, command in (("Copiar", self._copy), ("Copiar texto", self._start_reading),
                              ("Salvar PNG", self._save), ("Fechar", self.close)):
            button = text_button(row, text, command, padx=8, activebackground=ACTIVE)
            button.pack(side="left", expand=True, fill="x", padx=1)

    def _place(self):
        self._window.update_idletasks()
        _, _, right, bottom = active_monitor()
        left = right - self._window.winfo_reqwidth() - 20
        top = bottom - self._window.winfo_reqheight() - 70
        self._window.geometry(f"+{left}+{top}")

    def _close_later(self):
        self._window.after_cancel(self._job)
        self._job = self._window.after(AFTER_MOUSE_MILLISECONDS, self.close)

    def _say(self, message):
        self._status.configure(text=message)

    def _copy(self):
        self._say("Copiado" if self._copy_image(self._image) else COPY_FAILED)

    def _save(self):
        self._say(f"Salvo em {save_image(self._image)}")

    def _start_reading(self):
        if self._is_reading:
            return
        self._is_reading = True
        self._say("Lendo o texto...")
        self._main_thread.run_in_background(
            lambda: self._read_text(self._image), self._on_read, lambda: self._finish("Não consegui ler o texto"))

    def _on_read(self, text):
        if not self._window.winfo_exists():
            return
        if not text.strip():
            self._finish("Não achei texto no print")
        elif self._copy_text(text):
            self._finish("Texto copiado. Cole com Ctrl+V")
        else:
            self._finish("Não consegui copiar o texto")

    def _finish(self, message):
        self._is_reading = False
        if self._window.winfo_exists():
            self._say(message)
