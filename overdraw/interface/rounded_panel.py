import ctypes
import tkinter as tk

from overdraw.shared.theme import INK, INK_LINE

RADIUS = 14


class RoundedPanel(tk.Frame):
    """Quadro de cantos redondos. O Tk só faz quadro reto, então o Windows recorta."""

    def __init__(self, parent):
        super().__init__(parent, bg=INK, padx=10, pady=10)
        self._outline = tk.Canvas(self, bg=INK, highlightthickness=0)
        self._outline.place(x=0, y=0, relwidth=1, relheight=1, bordermode="outside")
        self.bind("<Configure>", lambda event: self._round(event.width, event.height))

    def _round(self, width, height):
        region = ctypes.windll.gdi32.CreateRoundRectRgn(0, 0, width + 1, height + 1, RADIUS * 2, RADIUS * 2)
        ctypes.windll.user32.SetWindowRgn(self.winfo_id(), region, True)  # a região passa a ser do Windows
        self._outline.delete("all")
        right, bottom, side = width - 1, height - 1, RADIUS * 2
        self._outline.create_line(RADIUS, 0, right - RADIUS, 0, fill=INK_LINE)
        self._outline.create_line(RADIUS, bottom, right - RADIUS, bottom, fill=INK_LINE)
        self._outline.create_line(0, RADIUS, 0, bottom - RADIUS, fill=INK_LINE)
        self._outline.create_line(right, RADIUS, right, bottom - RADIUS, fill=INK_LINE)
        far_x, far_y = right - side, bottom - side
        for x, y, start in ((0, 0, 90), (far_x, 0, 0), (0, far_y, 180), (far_x, far_y, 270)):
            self._outline.create_arc(x, y, x + side, y + side, start=start, extent=90, style="arc", outline=INK_LINE)
