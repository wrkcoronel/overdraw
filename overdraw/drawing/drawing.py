from PIL import ImageTk

from overdraw.drawing.board import Board
from overdraw.drawing.history import History
from overdraw.drawing.selection import Selection
from overdraw.drawing.text_editor import TextEditor
from overdraw.drawing.tools import ToolBox
from overdraw.drawing.transform import Rotation

PASTE_OFFSET = 12
GROUP_CHANGES_MILLISECONDS = 500


class Drawing:
    """O desenho em si: formas, seleção, texto em edição e histórico."""

    def __init__(self, canvas):
        self._canvas = canvas
        self.tools = ToolBox()
        self.board = Board(canvas)
        self.selection = Selection(canvas, self.board)
        self.text = TextEditor(canvas, self._add_text)
        self._history = History()
        self._copied = None
        self._checkpoint_job = None

    def checkpoint(self):
        self._history.record(self.board.snapshot())

    def checkpoint_soon(self):
        """Agrupa vários passos do scroll ou das setas em um único desfazer."""
        if self._checkpoint_job:
            self._canvas.after_cancel(self._checkpoint_job)
        self._checkpoint_job = self._canvas.after(GROUP_CHANGES_MILLISECONDS, self._end_grouped_change)

    def undo(self):
        self.text.commit()
        self._restore(self._history.undo())

    def redo(self):
        self._restore(self._history.redo())

    def clear(self):
        self.text.commit()
        self._restore([])
        if self._history.current != []:
            self.checkpoint()

    def start_over(self):
        self.text.commit()
        self._restore([])
        self._history.reset()

    def recolor_selection(self):
        if self.tools.current == "select" and self.selection.is_active:
            self.selection.recolor(self.tools.color)
            self.checkpoint()

    def grow_selection(self, steps):
        message = self.selection.grow(steps)
        self.checkpoint_soon()
        return message

    def rotate_selection(self, degrees):
        Rotation(self.board, self.selection).turn(degrees)
        self.checkpoint_soon()

    def nudge_selection(self, dx, dy):
        self.board.move(self.selection.item, dx, dy)
        self.selection.redraw()
        self.checkpoint_soon()

    def delete_selection(self):
        if self.selection.is_active:
            self.board.remove(self.selection.item)
            self.selection.clear()
            self.checkpoint()

    def copy_selection(self):
        item = self.selection.item
        self._copied = (self.board.kind(item), self.board.points(item), self.board.options(item))

    @property
    def has_copy(self):
        return self._copied is not None

    def paste(self):
        kind, points, options = self._copied
        points = [value + PASTE_OFFSET for value in points]  # cada colagem anda um pouco
        self._copied = (kind, points, options)
        self.selection.select(self.board.add(kind, points, **options))
        self.checkpoint()

    def add_image(self, x, y, image):
        self.board.add("blur", [x, y], image=ImageTk.PhotoImage(image), anchor="nw")
        self.checkpoint()

    def _restore(self, state):
        if state is None:
            return
        self.selection.erase_box()
        self.selection.forget()
        self.board.restore(state)

    def _end_grouped_change(self):
        self._checkpoint_job = None
        self.checkpoint()

    def _add_text(self, x, y, text, color, font):
        self.board.add("text", [x, y], text=text, fill=color, anchor="nw", font=font)
        self.checkpoint()
