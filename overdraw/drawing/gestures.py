"""O que cada ferramenta faz ao apertar, arrastar e soltar o mouse."""
from dataclasses import dataclass

from overdraw.drawing.geometry import arrow_head, shape_points
from overdraw.drawing.transform import MoveDrag, ResizeDrag, RotateDrag
from overdraw.shared.theme import DANGER

MARKER_STIPPLE = "gray25"  # gray12 (leve), gray25 ou gray50 (forte)
SHAPE_KINDS = {"line": "line", "arrow": "line", "rect": "rect", "ellipse": "oval",
               "triangle": "poly", "diamond": "poly"}
SNIP_COLOR = "#5b5bd6"


@dataclass(frozen=True)
class Pointer:
    x: int
    y: int
    shift: bool = False
    alt: bool = False


class Gesture:
    def __init__(self, drawing):
        self._drawing = drawing

    def press(self, pointer):
        pass

    def drag(self, pointer):
        pass

    def release(self, pointer):
        pass


class Freehand(Gesture):
    def press(self, pointer):
        tools = self._drawing.tools
        x, y = pointer.x, pointer.y
        self._points = [x, y, x + 0.01, y + 0.01]
        style = {"capstyle": "round"}
        if tools.current == "marker":
            style = {"capstyle": "butt", "stipple": MARKER_STIPPLE}
        self._item = self._drawing.board.add("line", self._points, fill=tools.color, width=tools.size,
                                             joinstyle="round", smooth=True, **style)

    def drag(self, pointer):
        self._points += [pointer.x, pointer.y]
        self._drawing.board.place(self._item, self._points)

    def release(self, pointer):
        self._drawing.checkpoint()


class Shape(Gesture):
    def press(self, pointer):
        self._tool = self._drawing.tools.current
        self._start = (pointer.x, pointer.y)
        points = shape_points(self._tool, self._start, self._start)
        self._item = self._drawing.board.add(SHAPE_KINDS[self._tool], points, **self._style())

    def drag(self, pointer):
        points = shape_points(self._tool, self._start, (pointer.x, pointer.y), pointer.shift, pointer.alt)
        self._drawing.board.place(self._item, points)

    def release(self, pointer):
        is_click = abs(pointer.x - self._start[0]) < 3 and abs(pointer.y - self._start[1]) < 3
        if is_click:
            self._drawing.board.remove(self._item)
        else:
            self._drawing.checkpoint()

    def _style(self):
        tools = self._drawing.tools
        if self._tool == "line":
            return {"fill": tools.color, "width": tools.size, "capstyle": "round"}
        if self._tool == "arrow":
            return {"fill": tools.color, "width": tools.size, "capstyle": "round", "arrow": "last",
                    "arrowshape": arrow_head(tools.size)}
        style = {"outline": tools.color, "width": tools.size, "fill": tools.color if tools.fill else ""}
        if self._tool in ("triangle", "diamond"):
            style["joinstyle"] = "round"
        return style


class Select(Gesture):
    def press(self, pointer):
        self._action = self._action_at(pointer.x, pointer.y)

    def drag(self, pointer):
        if self._drawing.selection.is_active:
            self._action.drag(pointer)

    def release(self, pointer):
        if self._action.has_changed:
            self._drawing.checkpoint()

    def _action_at(self, x, y):
        board, selection = self._drawing.board, self._drawing.selection
        side = selection.resize_side_at(x, y)
        if side:
            return ResizeDrag(board, selection, side, x, y)
        if selection.is_rotation_handle(x, y):
            return RotateDrag(board, selection, x, y)
        selection.select_at(x, y)
        return MoveDrag(board, selection, x, y)


class Eraser(Gesture):
    def press(self, pointer):
        self._has_erased = False
        self.drag(pointer)

    def drag(self, pointer):
        board = self._drawing.board
        for item in board.near(pointer.x, pointer.y, max(self._drawing.tools.size / 2, 3)):
            board.remove(item)
            self._has_erased = True

    def release(self, pointer):
        if self._has_erased:
            self._drawing.checkpoint()


class Text(Gesture):
    def press(self, pointer):
        tools = self._drawing.tools
        self._drawing.text.start(pointer.x, pointer.y, tools.color, tools.size)


class LaserPointer(Gesture):
    def __init__(self, drawing, laser):
        super().__init__(drawing)
        self._laser = laser

    def press(self, pointer):
        tools = self._drawing.tools
        self._laser.begin(pointer.x, pointer.y, tools.color, tools.size)

    def drag(self, pointer):
        self._laser.extend(pointer.x, pointer.y)

    def release(self, pointer):
        self._laser.end()


class Area(Gesture):
    """Arrasta um retângulo tracejado e entrega a área escolhida."""

    def __init__(self, drawing, canvas, color, on_area):
        super().__init__(drawing)
        self._canvas = canvas
        self._color = color
        self._on_area = on_area

    def press(self, pointer):
        self._start = (pointer.x, pointer.y)
        self._item = self._canvas.create_rectangle(*self._start, *self._start, outline=self._color,
                                                   width=2, dash=(5, 3), tags="area")

    def drag(self, pointer):
        self._canvas.coords(self._item, *self._start, pointer.x, pointer.y)

    def release(self, pointer):
        self._canvas.delete(self._item)
        x0, y0 = self._start
        left, right = sorted((x0, pointer.x))
        top, bottom = sorted((y0, pointer.y))
        self._on_area((left, top, right, bottom))


class Picker(Gesture):
    def __init__(self, drawing, on_pick):
        super().__init__(drawing)
        self._on_pick = on_pick

    def press(self, pointer):
        self._on_pick(pointer.x, pointer.y)


def create_gestures(drawing, canvas, laser, on_snip, on_blur, on_pick):
    freehand, shape = Freehand(drawing), Shape(drawing)
    gestures = {tool: shape for tool in SHAPE_KINDS}
    gestures.update({
        "pen": freehand,
        "marker": freehand,
        "select": Select(drawing),
        "eraser": Eraser(drawing),
        "text": Text(drawing),
        "laser": LaserPointer(drawing, laser),
        "snip": Area(drawing, canvas, SNIP_COLOR, on_snip),
        "blur": Area(drawing, canvas, DANGER, on_blur),
        "picker": Picker(drawing, on_pick),
    })
    return gestures
