from overdraw.drawing.gestures import Pointer
from overdraw.drawing.tools import tool_for_key

SHIFT = 0x1
CONTROL = 0x4
ALT = 0x20000
ARROWS = {"Left": (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1)}
FAST_NUDGE = 10


def to_pointer(event):
    return Pointer(event.x, event.y, bool(event.state & SHIFT), bool(event.state & ALT))


def bind_mouse(canvas, app):
    canvas.bind("<ButtonPress-1>", lambda event: app.on_press(to_pointer(event)))
    canvas.bind("<B1-Motion>", lambda event: app.on_drag(to_pointer(event)))
    canvas.bind("<ButtonRelease-1>", lambda event: app.on_release(to_pointer(event)))
    canvas.bind("<Motion>", lambda event: app.on_motion(event.x, event.y))
    canvas.bind("<Leave>", lambda event: app.loupe.hide())


def bind_keyboard(root, canvas, app):
    """Liga os atalhos. Enquanto há texto sendo escrito, os que mexem no desenho não valem."""
    text = app.drawing.text
    canvas.bind("<Key>", text.on_key)

    def bind(keys, command, while_typing=False):
        def run(event):
            if while_typing or not text.is_editing:
                command()
            return "break" if while_typing else None

        for key in keys:
            root.bind(f"<{key}>", run)

    def undo_or_redo(event):
        app.drawing.redo() if event.state & SHIFT else app.drawing.undo()
        return "break"

    for key in ("Control-z", "Control-Z"):  # maiúscula: Caps Lock ligado ou Shift
        root.bind(f"<{key}>", undo_or_redo)
    bind(("Control-y", "Control-Y"), app.drawing.redo, while_typing=True)
    bind(("Control-t", "Control-T"), app.timer.toggle, while_typing=True)
    bind(("Control-s",), app.save, while_typing=True)
    bind(("Control-q",), app.quit, while_typing=True)
    bind(("Tab",), app.toggle_sidebar, while_typing=True)
    bind(("Escape",), app.on_escape)
    bind(("Control-c",), app.copy)
    bind(("Control-C",), app.copy_screen)
    bind(("Control-x",), app.cut)
    bind(("Control-v",), app.paste)
    bind(("Control-d",), app.duplicate)
    bind(("Control-l", "Control-Delete"), app.drawing.clear)
    bind(("Delete", "BackSpace"), app.drawing.delete_selection)
    for key, (dx, dy) in ARROWS.items():
        root.bind(f"<{key}>", lambda event, dx=dx, dy=dy: _nudge(app.drawing, event, dx, dy))
    root.bind("<Key>", lambda event: _choose_tool(app, event))
    root.bind("<Control-MouseWheel>", lambda event: app.change_size(_steps(event)) or "break")
    root.bind("<Shift-MouseWheel>", lambda event: app.rotate(_steps(event)) or "break")


def _steps(event):
    return 1 if event.delta > 0 else -1


def _nudge(drawing, event, dx, dy):
    if drawing.text.is_editing or not drawing.selection.is_active:
        return None
    distance = FAST_NUDGE if event.state & SHIFT else 1
    drawing.nudge_selection(dx * distance, dy * distance)
    return "break"


def _choose_tool(app, event):
    if app.drawing.text.is_editing or event.state & (CONTROL | ALT):
        return
    tool = tool_for_key(event.keysym.lower())
    if tool:
        app.choose_tool(tool)
