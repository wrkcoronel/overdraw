from overdraw.drawing.tools import DEFAULT_RANGE, SIZE_RANGES
from overdraw.drawing.geometry import arrow_head

BOX_COLOR = "#5b5bd6"
BOX_TAG = "selbox"
HIT_RADIUS = 5


class Selection:
    """A forma selecionada e a caixa com as alças de girar e de redimensionar."""

    def __init__(self, canvas, board):
        self._canvas = canvas
        self._board = board
        self.item = None
        self._rotation_handle = None
        self._resize_handles = []

    @property
    def is_active(self):
        return self._board.exists(self.item)

    def select_at(self, x, y):
        hits = [item for item in self._board.near(x, y, HIT_RADIUS) if self._board.kind(item) != "blur"]
        self.select(hits[-1] if hits else None)

    def select(self, item):
        self.item = item
        self.redraw()

    def forget(self):
        self.item = None

    def clear(self):
        self.forget()
        self.redraw()

    def erase_box(self):
        self._canvas.delete(BOX_TAG)

    def recolor(self, color):
        if self._board.kind(self.item) in ("line", "text"):
            self._board.configure(self.item, fill=color)
            return
        changes = {"outline": color}
        if self._board.options(self.item).get("fill"):
            changes["fill"] = color
        self._board.configure(self.item, **changes)

    def grow(self, steps):
        """Muda o tamanho do texto ou a espessura do traço. Devolve o que mostrar na tela."""
        options = self._board.options(self.item)
        if self._board.kind(self.item) == "text":
            family, size = options["font"][0], options["font"][1]
            size = SIZE_RANGES["text"].move(size, steps)
            self._board.configure(self.item, font=(family, size))
            message = f"Texto: {size}"
        else:
            size_range = SIZE_RANGES["marker"] if options.get("stipple") else DEFAULT_RANGE
            width = size_range.move(float(options.get("width", 1)), steps)
            changes = {"width": width}
            if options.get("arrow"):
                changes["arrowshape"] = arrow_head(width)
            self._board.configure(self.item, **changes)
            message = f"Espessura: {width:g}"
        self.redraw()
        return message

    def resize_side_at(self, x, y):
        if self.is_active:
            for side, handle_x, handle_y in self._resize_handles:
                if abs(x - handle_x) <= 8 and abs(y - handle_y) <= 8:
                    return side
        return None

    def is_rotation_handle(self, x, y):
        if not (self._rotation_handle and self.is_active):
            return False
        handle_x, handle_y = self._rotation_handle
        return (x - handle_x) ** 2 + (y - handle_y) ** 2 <= 12 ** 2

    def redraw(self):
        self.erase_box()
        self._rotation_handle = None
        self._resize_handles = []
        if not self.is_active:
            return
        x0, y0, x1, y1 = self._board.box(self.item)
        box = (x0 - 4, y0 - 4, x1 + 4, y1 + 4)
        self._canvas.create_rectangle(*box, outline=BOX_COLOR, dash=(4, 3), width=1, tags=BOX_TAG)
        self._draw_rotation_handle(*box)
        if self._board.kind(self.item) != "text":  # texto muda de tamanho com Ctrl+scroll
            self._draw_resize_handles(*box)

    def _draw_rotation_handle(self, x0, y0, x1, y1):
        x = (x0 + x1) / 2
        fits_above = y0 - 30 >= 8
        edge, y = (y0, y0 - 26) if fits_above else (y1, y1 + 26)
        self._canvas.create_line(x, edge, x, y, fill=BOX_COLOR, tags=BOX_TAG)
        self._canvas.create_oval(x - 7, y - 7, x + 7, y + 7, fill=BOX_COLOR, outline="white", width=2,
                                 tags=BOX_TAG)
        self._rotation_handle = (x, y)

    def _draw_resize_handles(self, x0, y0, x1, y1):
        middle_x, middle_y = (x0 + x1) / 2, (y0 + y1) / 2
        self._resize_handles = [
            ("nw", x0, y0), ("n", middle_x, y0), ("ne", x1, y0), ("e", x1, middle_y),
            ("se", x1, y1), ("s", middle_x, y1), ("sw", x0, y1), ("w", x0, middle_y),
        ]
        for _, x, y in self._resize_handles:
            self._canvas.create_rectangle(x - 5, y - 5, x + 5, y + 5, fill="white", outline=BOX_COLOR,
                                          width=2, tags=BOX_TAG)
