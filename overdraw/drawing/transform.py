"""Mudanças na forma selecionada: mover, redimensionar e girar."""
from overdraw.drawing import geometry

ROTATION_STEP = 15  # graus por passo (Shift+scroll e Shift ao girar)
OUTLINES = {"rect": (geometry.rectangle_outline, "miter"), "oval": (geometry.ellipse_outline, "round")}


class Rotation:
    def __init__(self, board, selection):
        self._board = board
        self._selection = selection
        self._turn_into_polygon()
        self._is_text = board.kind(selection.item) == "text"
        if self._is_text:
            self._center_text()
        self._points = board.points(selection.item)
        self._text_angle = float(board.options(selection.item).get("angle", 0))
        self.center = geometry.average_point(self._points)

    def turn(self, degrees):
        item = self._selection.item
        if self._is_text:  # o Tk gira o texto no sentido anti-horário
            self._board.configure(item, angle=self._text_angle - degrees)
        else:
            self._board.place(item, geometry.rotate(self._points, self.center, degrees))
        self._selection.redraw()

    def _turn_into_polygon(self):
        """Retângulo e elipse não giram no Tk: viram polígono no primeiro giro."""
        item = self._selection.item
        kind = self._board.kind(item)
        if kind not in OUTLINES:
            return
        outline, join_style = OUTLINES[kind]
        options = dict(self._board.options(item), joinstyle=join_style)
        points = outline(*self._board.points(item))
        self._selection.item = self._board.replace(item, "poly", points, **options)

    def _center_text(self):
        item = self._selection.item
        if self._board.options(item).get("anchor") == "center":
            return
        x0, y0, x1, y1 = self._board.box(item)
        self._board.configure(item, anchor="center")
        self._board.place(item, [(x0 + x1) / 2, (y0 + y1) / 2])


class RotateDrag:
    def __init__(self, board, selection, x, y):
        self._rotation = Rotation(board, selection)
        self._start_angle = geometry.angle_to(self._rotation.center, x, y)
        self.has_changed = False

    def drag(self, pointer):
        degrees = geometry.angle_to(self._rotation.center, pointer.x, pointer.y) - self._start_angle
        if pointer.shift:
            degrees = round(degrees / ROTATION_STEP) * ROTATION_STEP
        self._rotation.turn(degrees)
        self.has_changed = self.has_changed or abs(degrees) > 0.5


class ResizeDrag:
    def __init__(self, board, selection, side, x, y):
        self._board = board
        self._selection = selection
        self._side = side
        self._start = (x, y)
        self._points = board.points(selection.item)
        self.has_changed = False

    def drag(self, pointer):
        dx, dy = pointer.x - self._start[0], pointer.y - self._start[1]
        points = geometry.stretch(self._points, self._side, dx, dy)
        self._board.place(self._selection.item, points)
        self._selection.redraw()
        self.has_changed = self.has_changed or abs(dx) + abs(dy) > 2


class MoveDrag:
    def __init__(self, board, selection, x, y):
        self._board = board
        self._selection = selection
        self._start = self._last = (x, y)
        self.has_changed = False

    def drag(self, pointer):
        self._board.move(self._selection.item, pointer.x - self._last[0], pointer.y - self._last[1])
        self._selection.redraw()
        self._last = (pointer.x, pointer.y)
        distance = abs(pointer.x - self._start[0]) + abs(pointer.y - self._start[1])
        self.has_changed = self.has_changed or distance > 2
