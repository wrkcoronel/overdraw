import tkinter as tk

from overdraw.drawing.gestures import MARKER_STIPPLE
from overdraw.shared.theme import DANGER, FONT, SUCCESS


class Hints:
    """Avisos rápidos sobre o desenho: mensagens e a prévia do tamanho."""

    def __init__(self, canvas):
        self._canvas = canvas
        self._label_job = None
        self._preview_job = None

    def toast(self, message):
        label = tk.Label(self._canvas, text=message, bg=SUCCESS, fg="white", font=(FONT, 11, "bold"),
                         padx=14, pady=8)
        label.place(relx=0.5, y=24, anchor="n")
        self._canvas.after(2500, label.destroy)

    def label(self, message):
        """Mostra a mensagem ao lado do mouse."""
        canvas = self._canvas
        x, y = pointer_position(canvas)
        canvas.delete("sizelbl")
        canvas.create_text(x + 16, y + 22, text=message, anchor="nw", fill="white",
                           font=(FONT, 10, "bold"), tags=("sizelbl", "sizelbl_t"))
        x0, y0, x1, y1 = canvas.bbox("sizelbl_t")
        canvas.create_rectangle(x0 - 6, y0 - 3, x1 + 6, y1 + 3, fill="#232329", outline="", tags="sizelbl")
        canvas.tag_raise("sizelbl_t")
        if self._label_job:
            canvas.after_cancel(self._label_job)
        self._label_job = canvas.after(900, lambda: canvas.delete("sizelbl"))

    def size_preview(self, tools):
        canvas = self._canvas
        canvas.delete("preview")
        x, y = pointer_position(canvas)
        size = tools.size
        if tools.current == "text":
            canvas.create_text(x + 14, y, text="Aa", fill=tools.color, anchor="w", font=(FONT, size),
                               tags="preview")
        elif tools.current == "blur":
            canvas.create_rectangle(x - size, y - size, x + size, y + size, outline=DANGER, width=2,
                                    tags="preview")
        else:
            self._stroke_preview(tools, x, y, max(size / 2, 1))
        self.label(f"{tools.size_name}: {size}")
        if self._preview_job:
            canvas.after_cancel(self._preview_job)
        self._preview_job = canvas.after(700, lambda: canvas.delete("preview"))

    def _stroke_preview(self, tools, x, y, radius):
        style = {"outline": tools.color, "fill": tools.color}
        if tools.current == "eraser":
            style = {"outline": "#888888", "fill": ""}
        elif tools.current == "marker":
            style["stipple"] = MARKER_STIPPLE
        self._canvas.create_oval(x - radius, y - radius, x + radius, y + radius, tags="preview", **style)


def pointer_position(canvas):
    return canvas.winfo_pointerx() - canvas.winfo_rootx(), canvas.winfo_pointery() - canvas.winfo_rooty()
