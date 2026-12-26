import time
from dataclasses import dataclass

VISIBLE_SECONDS = 1.0
FADE_SECONDS = 0.6
FADE_STIPPLES = ("gray75", "gray50", "gray25")
TICK_MILLISECONDS = 40


@dataclass
class Stroke:
    item: int
    points: list
    ended_at: float | None = None


class Laser:
    """Traços que somem sozinhos um pouco depois de soltar o mouse."""

    def __init__(self, canvas):
        self._canvas = canvas
        self._strokes = []
        self._current = None
        self._job = None

    def begin(self, x, y, color, width):
        points = [x, y, x + 0.01, y + 0.01]
        item = self._canvas.create_line(*points, fill=color, width=width, capstyle="round",
                                        joinstyle="round", smooth=True, tags="laser")
        self._current = Stroke(item, points)
        self._strokes.append(self._current)

    def extend(self, x, y):
        if self._current:
            self._current.points += [x, y]
            self._canvas.coords(self._current.item, *self._current.points)

    def end(self):
        if self._current:
            self._current.ended_at = time.time()
            self._current = None
            if self._job is None:
                self._tick()

    def clear(self):
        if self._job is not None:
            self._canvas.after_cancel(self._job)
            self._job = None
        self._strokes, self._current = [], None
        self._canvas.delete("laser")

    def _tick(self):
        self._strokes = [stroke for stroke in self._strokes if self._fade(stroke)]
        has_pending = any(stroke.ended_at is not None for stroke in self._strokes)
        self._job = self._canvas.after(TICK_MILLISECONDS, self._tick) if has_pending else None

    def _fade(self, stroke):
        """Clareia o traço em passos. Devolve False quando ele já sumiu."""
        if stroke.ended_at is None:
            return True
        fading_for = time.time() - stroke.ended_at - VISIBLE_SECONDS
        if fading_for >= FADE_SECONDS:
            self._canvas.delete(stroke.item)
            return False
        if fading_for > 0:
            step = min(2, int(fading_for / FADE_SECONDS * 3))
            self._canvas.itemconfigure(stroke.item, stipple=FADE_STIPPLES[step])
        return True
