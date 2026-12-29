import os
import tkinter as tk
import webbrowser
from tkinter import colorchooser

from overdraw import REPOSITORY
from overdraw.capture.screen import active_monitor, cover, grab_screen, hex_color, pixelate
from overdraw.capture.screenshots import Screenshots, wait_redraw
from overdraw.drawing.background import Background
from overdraw.drawing.drawing import Drawing
from overdraw.drawing.gestures import create_gestures
from overdraw.drawing.hints import Hints
from overdraw.drawing.laser import Laser
from overdraw.drawing.loupe import Loupe
from overdraw.drawing.transform import ROTATION_STEP
from overdraw.interface.keyboard import bind_keyboard, bind_mouse
from overdraw.interface.sidebar import Sidebar
from overdraw.interface.tray import Tray
from overdraw.recording.recording import Recording
from overdraw.shared.errors import log_exception
from overdraw.shared.main_thread import MainThread
from overdraw.shared.theme import dark_menu
from overdraw.timer.clock import COUNTDOWN
from overdraw.timer.timer_window import TimerWindow, add_presets
from overdraw.updates.update_window import UpdateWindow
from overdraw.updates.updater import Updater

HELP_URL = f"https://github.com/{REPOSITORY}#readme"
BACKGROUNDS = (("Tela capturada", None), ("Branco", "#ffffff"), ("Escuro", "#1e1e1e"), ("Verde", "#0b8f3c"))
CURSORS = {"select": "arrow", "text": "xterm", "picker": "target"}
SMALLEST_BLUR = 6
FIRST_TOOL = "laser"


class Overdraw:
    """Monta as partes e liga umas às outras. As regras ficam em cada pasta."""

    def __init__(self, root):
        self._root = root
        root.withdraw()
        root.configure(bg="black")
        self._canvas = tk.Canvas(root, highlightthickness=0, bg="black", cursor="crosshair")
        self._canvas.pack(fill="both", expand=True)
        self._background = Background(self._canvas)
        self._hints = Hints(self._canvas)
        self._laser = Laser(self._canvas)
        self._tray = None
        self.main_thread = MainThread(root)
        self.loupe = Loupe(self._canvas)
        self.drawing = Drawing(self._canvas)
        self.timer = TimerWindow(root)
        self._recording = Recording(root, self.main_thread, self._on_recording_change, self.hide)
        self.updater = Updater(UpdateWindow(root, self._is_busy), self.main_thread, self._is_busy, self.quit)
        self._gestures = create_gestures(self.drawing, self._canvas, self._laser, self._finish_snip,
                                         self._finish_blur, self._pick_pixel)
        self._gesture = None
        self.sidebar = Sidebar(self._canvas, self.drawing.tools, self._sidebar_commands())
        self._screenshots = Screenshots(root, self._canvas, self.drawing, self.sidebar, self.main_thread)
        bind_mouse(self._canvas, self)
        bind_keyboard(root, self._canvas, self)

    def _sidebar_commands(self):
        return {
            "choose_tool": self.choose_tool,
            "choose_color": self.choose_color,
            "pick_color": self._pick_color,
            "toggle_fill": self._toggle_fill,
            "undo": self.drawing.undo,
            "redo": self.drawing.redo,
            "toggle_timer": self.timer.toggle,
            "open_countdown_menu": self._open_countdown_menu,
            "toggle_recording": self.toggle_recording,
            "toggle_sidebar": self.toggle_sidebar,
            "open_background_menu": self._open_background_menu,
            "open_help": self._open_help,
        }

    # abrir e fechar

    def start_background_services(self):
        commands = {
            "toggle": self.toggle,
            "snip": self.start_snip,
            "record": self.toggle_recording,
            "stopwatch": self.timer.toggle,
            "countdown": lambda: self.timer.open(COUNTDOWN),
            "update": self.updater.update,
            "quit": self.quit,
        }
        self._tray = Tray({name: self.from_other_thread(command) for name, command in commands.items()},
                          self.updater, lambda: self._recording.is_on)
        self.updater.start_checking()

    def from_other_thread(self, command):
        """Para o atalho e a bandeja: roda na thread do Tk e avisa se falhar."""
        return lambda: self.main_thread.post(self._run_safely, command)

    def toggle(self):
        if self._is_open():
            self.hide()
        else:
            self.show()

    def show(self):
        box = active_monitor()
        if self.updater.on_drawing_opened():
            wait_redraw(self._root)
        self._background.show_capture(grab_screen(box))
        self.drawing.start_over()
        self.choose_tool(FIRST_TOOL)
        x0, y0, x1, y1 = box
        self._root.overrideredirect(True)
        self._root.attributes("-topmost", True)
        self._root.geometry(f"{x1 - x0}x{y1 - y0}{x0:+d}{y0:+d}")
        self._root.deiconify()
        self._root.update_idletasks()
        cover(self._root, box)
        self._root.update()
        self.sidebar.show()
        self._root.focus_force()
        self._canvas.focus_set()
        self.timer.raise_above_drawing()  # depois do foco, que põe o desenho na frente
        self._recording.raise_above_drawing()

    def hide(self):
        self._close_drawing()
        self.updater.on_free()

    def toggle_sidebar(self):
        if self.sidebar.is_visible:
            self.sidebar.hide()
        else:
            self.sidebar.show()

    def toggle_recording(self):
        if self._recording.is_on:
            self._recording.stop()
        else:
            self._recording.ask(self._start_recording)

    def _start_recording(self, sounds):
        """O desenho é uma foto da tela, então fecha para gravar o que está acontecendo."""
        box = active_monitor()
        self._close_drawing()
        wait_redraw(self._root)
        self._recording.start(box, sounds)

    def _on_recording_change(self):
        self.sidebar.show_recording(self._recording.is_on)
        if self._tray is not None:
            self._tray.refresh()
        self.updater.on_free()

    def _close_drawing(self):
        self.drawing.text.commit()
        self._laser.clear()
        self._root.withdraw()

    def quit(self):
        self._recording.stop_and_wait()
        if self._tray is not None:
            self._tray.stop()
        self._root.destroy()
        os._exit(0)

    def _is_open(self):
        return self._root.state() != "withdrawn"

    def _is_busy(self):
        return self._is_open() or self._recording.is_on

    def _run_safely(self, command):
        try:
            command()
        except Exception:
            log_exception()
            self._tray.notify("Não consegui abrir o desenho. Detalhes em %LOCALAPPDATA%\\Overdraw\\erro.log")
            self._root.withdraw()

    # mouse

    def on_press(self, pointer):
        self.drawing.text.commit()
        self._canvas.focus_set()
        self._gesture = self._gestures[self.drawing.tools.current]
        self._gesture.press(pointer)

    def on_drag(self, pointer):
        if self._gesture is not None:
            self._gesture.drag(pointer)

    def on_release(self, pointer):
        gesture, self._gesture = self._gesture, None
        if gesture is not None:
            gesture.release(pointer)

    def on_motion(self, x, y):
        if self.drawing.tools.current == "picker":
            self.loupe.follow(x, y)

    def on_escape(self):
        """O primeiro Esc tira a seleção; sem seleção, fecha o desenho."""
        if self.drawing.selection.is_active:
            self.drawing.selection.clear()
        else:
            self.hide()

    # ferramentas

    def choose_tool(self, tool):
        self.drawing.text.commit()
        self.loupe.hide()
        self.drawing.tools.choose(tool)
        self.drawing.selection.forget()
        self._canvas.configure(cursor=CURSORS.get(tool, "crosshair"))
        if tool == "picker":
            self.loupe.show()
        self.sidebar.refresh()

    def choose_color(self, color):
        self.drawing.tools.color = color
        self.sidebar.refresh()
        self.drawing.recolor_selection()

    def change_size(self, steps):
        tools = self.drawing.tools
        if tools.current == "select":
            if self.drawing.selection.is_active:
                self._hints.label(self.drawing.grow_selection(steps))
            return
        if not tools.has_size:
            return
        tools.change_size(steps)
        if self.drawing.text.is_editing:
            self.drawing.text.resize(tools.size)
        self.sidebar.refresh()
        self._hints.size_preview(tools)

    def rotate(self, steps):
        if self.drawing.selection.is_active:
            self.drawing.rotate_selection(steps * ROTATION_STEP)

    def _toggle_fill(self):
        self.drawing.tools.fill = not self.drawing.tools.fill
        self.sidebar.refresh()

    def _pick_color(self):
        color = self._ask_color(color=self.drawing.tools.color)
        if color:
            self.choose_color(color)

    def _pick_background(self):
        color = self._ask_color()
        if color:
            self._background.set_color(color)

    def _ask_color(self, **options):
        self._root.attributes("-topmost", False)
        try:
            return colorchooser.askcolor(parent=self._root, **options)[1]
        finally:
            self._root.attributes("-topmost", True)
            self._root.focus_force()

    def _pick_pixel(self, x, y):
        """Conta-gotas: a cor do ponto vira a cor ativa e volta a ferramenta de antes."""
        screen_x, screen_y = self._canvas.winfo_rootx() + x, self._canvas.winfo_rooty() + y
        pixel = grab_screen((screen_x, screen_y, screen_x + 1, screen_y + 1)).getpixel((0, 0))
        color = hex_color(pixel)
        self.choose_tool(self.drawing.tools.before_picker)
        self.choose_color(color)
        self._screenshots.copy_text(color.upper())
        self._hints.toast(f"Cor {color.upper()} copiada")

    def _finish_blur(self, area):
        """Cola a captura pixelizada sobre a área. Não dá para mover: o conteúdo é daquela posição."""
        if not self._background.is_capture:
            self._hints.toast("Embaçar só funciona sobre a tela capturada (Fundo: Tela)")
            return
        capture = self._background.capture
        left, top = max(0, area[0]), max(0, area[1])
        right, bottom = min(capture.width, area[2]), min(capture.height, area[3])
        if right - left < SMALLEST_BLUR or bottom - top < SMALLEST_BLUR:
            return
        blurred = pixelate(capture.crop((left, top, right, bottom)), self.drawing.tools.size)
        self.drawing.add_image(left, top, blurred)

    # copiar, colar e salvar

    def copy(self):
        if self.drawing.selection.is_active:
            self.drawing.copy_selection()
            self._hints.toast("Forma copiada. Cole com Ctrl+V")
        else:
            self.copy_screen()

    def cut(self):
        if self.drawing.selection.is_active:
            self.drawing.copy_selection()
            self.drawing.delete_selection()

    def paste(self):
        if self.drawing.has_copy:
            self.choose_tool("select")
            self.drawing.paste()

    def duplicate(self):
        if self.drawing.selection.is_active:
            self.drawing.copy_selection()
            self.paste()

    def copy_screen(self):
        self._hints.toast(self._screenshots.copy_screen())

    def save(self):
        self._hints.toast(self._screenshots.save_screen())

    def start_snip(self):
        if not self._is_open():
            self.show()
        self.choose_tool("snip")

    def _finish_snip(self, area):
        self._screenshots.snip(area, self.hide)

    # menus

    def _open_countdown_menu(self, x, y):
        menu = dark_menu(self._root)
        add_presets(menu, self.timer)
        menu.tk_popup(x, y)

    def _open_background_menu(self, x, y):
        menu = dark_menu(self._root)
        for name, color in BACKGROUNDS:
            menu.add_command(label=name, command=lambda color=color: self._background.set_color(color))
        menu.add_separator()
        menu.add_command(label="Outra cor…", command=self._pick_background)
        menu.tk_popup(x, y)

    def _open_help(self):
        self.hide()
        webbrowser.open(HELP_URL)
