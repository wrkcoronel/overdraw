import tkinter as tk

from overdraw.shared.theme import FONT

CONTROL = 0x4


class TextEditor:
    """Texto escrito direto na tela: sem caixa, só o cursor piscando."""

    def __init__(self, canvas, on_commit):
        self._canvas = canvas
        self._on_commit = on_commit
        self._item = None
        self._position = (0, 0)
        self._color = None
        self._size = 0

    @property
    def is_editing(self):
        return self._item is not None

    def start(self, x, y, color, size):
        canvas = self._canvas
        self._position, self._color, self._size = (x + 4, y + 2), color, size
        self._item = canvas.create_text(*self._position, text="", fill=color, anchor="nw",
                                        font=(FONT, size), tags="textedit")
        canvas.configure(insertbackground=color, insertwidth=2, insertontime=550, insertofftime=350)
        canvas.focus_set()
        canvas.focus(self._item)
        canvas.icursor(self._item, 0)

    def resize(self, size):
        self._size = size
        self._canvas.itemconfigure(self._item, font=(FONT, size))

    def commit(self):
        if not self.is_editing:
            return
        text = self._content().rstrip()
        item, self._item = self._item, None
        self._canvas.focus("")
        self._canvas.delete(item)
        if text:
            self._on_commit(*self._position, text, self._color, (FONT, self._size))
        self._canvas.focus_set()

    def on_key(self, event):
        """Devolve "break" quando a tecla é do texto; as outras seguem para os atalhos."""
        if not self.is_editing:
            return None
        has_control = bool(event.state & CONTROL)
        key = event.keysym
        if key == "Escape" or (has_control and key in ("Return", "KP_Enter")):
            self.commit()
        elif key in ("Return", "KP_Enter"):
            self._insert("\n")
        elif has_control and key in ("v", "V"):
            self._paste()
        elif key in ("BackSpace", "Delete"):
            self._erase(key)
        elif key in ("Left", "Right", "Home", "End", "Up", "Down"):
            self._canvas.icursor(self._item, self._target(key))
        elif event.char and event.char >= " " and event.char != "\x7f":  # cobre AltGr e acentos
            self._insert(event.char)
        else:
            return None
        return "break"

    def _content(self):
        return self._canvas.itemcget(self._item, "text")

    def _cursor(self):
        return self._canvas.index(self._item, "insert")

    def _insert(self, text):
        self._canvas.insert(self._item, "insert", text)

    def _paste(self):
        try:
            self._insert(self._canvas.clipboard_get().replace("\r\n", "\n"))
        except tk.TclError:
            pass

    def _erase(self, key):
        cursor = self._cursor()
        if key == "BackSpace" and cursor > 0:
            self._canvas.dchars(self._item, cursor - 1)
        elif key == "Delete" and cursor < len(self._content()):
            self._canvas.dchars(self._item, cursor)

    def _target(self, key):
        text, cursor = self._content(), self._cursor()
        lines = text.split("\n")
        line = text[:cursor].count("\n")
        column = cursor - (text[:cursor].rfind("\n") + 1)

        def index_at(target_line, target_column):
            target_line = max(0, min(target_line, len(lines) - 1))
            before = sum(len(content) + 1 for content in lines[:target_line])
            return before + min(target_column, len(lines[target_line]))

        return {
            "Left": max(0, cursor - 1),
            "Right": min(len(text), cursor + 1),
            "Home": index_at(line, 0),
            "End": index_at(line, len(lines[line])),
            "Up": index_at(line - 1, column),
            "Down": index_at(line + 1, column),
        }[key]
