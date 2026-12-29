import tkinter as tk

from PIL import ImageTk

from overdraw.drawing.tools import COLORS, SHAPES, TOOLS
from overdraw.interface.icons import draw_color, draw_icon
from overdraw.interface.placement import keep_inside
from overdraw.interface.rounded_panel import RoundedPanel
from overdraw.interface.tooltip import Tooltip
from overdraw.shared.theme import FONT, INK, INK_HOVER, INK_LINE, PAPER_MUTED

SHAPE_GROUP = "shape"
GRID = ("select", "pen", "marker", "line", "arrow", SHAPE_GROUP, "text", "eraser", "laser", "blur",
        "picker", "snip")
COLUMNS = 4
INITIAL_POSITION = (12, 12)
TOOL_SIZE = (36, 34)
SHAPE_SIZE = (28, 28)
COLOR_SIZE = (18, 20)
ACTION_SIZE = (22, 28)
HANDLE_SIZE = (22, 14)
ICON = 24
SMALL_ICON = 20


class Sidebar:
    """Painel com as ferramentas, as cores e as ações."""

    def __init__(self, canvas, tools, commands):
        self._canvas = canvas
        self._tools = tools
        self._commands = commands
        self._images = {}
        self._is_visible = True
        self._panel = RoundedPanel(canvas)
        self._position = INITIAL_POSITION
        self._drag_from = (0, 0)
        self._tooltip = Tooltip(canvas, self._panel)
        self._add_handle()
        self._add_tools()
        self._add_separator()
        self._add_colors()
        self._add_options()
        self._add_separator()
        self._add_actions()
        self.refresh()
        self._place()
        self._panel.bind("<Configure>", lambda event: self.restore(), add="+")  # ao crescer, não sai da tela

    @property
    def is_visible(self):
        return self._is_visible

    def show(self):
        self._is_visible = True
        self._place()

    def hide(self):
        self._is_visible = False
        self.conceal()

    def restore(self):
        if self._is_visible:
            self._place()

    def conceal(self):
        """Esconde só até o próximo restore(), como durante um print."""
        self._panel.place_forget()

    def refresh(self):
        tools = self._tools
        for tool, button in self._tool_buttons.items():
            is_current = tools.is_shape if tool == SHAPE_GROUP else tool == tools.current
            icon = TOOLS[tools.last_shape if tool == SHAPE_GROUP else tool].icon
            button.configure(image=self._icon(icon, TOOL_SIZE, is_current))
        for tool, button in self._shape_buttons.items():
            button.configure(image=self._icon(TOOLS[tool].icon, SHAPE_SIZE, tool == tools.current))
        self._fill_button.configure(image=self._icon("preencher", SHAPE_SIZE, tools.fill, ICON))
        for color, button in self._color_buttons.items():
            button.configure(image=self._color(color, color == tools.color))
        self._refresh_options()

    def show_recording(self, is_recording):
        self._record_button.configure(image=self._icon("gravar", ACTION_SIZE, is_recording))

    def _place(self):
        """Fica onde foi deixada, ou o mais perto disso que couber neste monitor."""
        self._canvas.update_idletasks()
        x, y = keep_inside(self._position, (self._panel.winfo_reqwidth(), self._panel.winfo_reqheight()),
                           (self._canvas.winfo_width(), self._canvas.winfo_height()))
        self._panel.place(x=x, y=y, anchor="nw")

    def _add_handle(self):
        bar = tk.Frame(self._panel, bg=INK, cursor="fleur")
        bar.pack(fill="x", pady=(0, 6))
        grip = tk.Label(bar, image=self._icon("mover", HANDLE_SIZE), bg=INK)
        hide = self._icon_button(bar, "esconder", self._commands["toggle_sidebar"], "Esconder   Tab", HANDLE_SIZE)
        hide.pack(side="right")
        grip.pack(expand=True)
        for part in (bar, grip):
            part.bind("<ButtonPress-1>", self._on_press)
            part.bind("<B1-Motion>", self._on_drag)
        self._tooltip.attach(grip, "Arraste para mover")

    def _on_press(self, event):
        self._drag_from = (event.x_root - self._panel.winfo_x(), event.y_root - self._panel.winfo_y())

    def _on_drag(self, event):
        wanted = (event.x_root - self._drag_from[0], event.y_root - self._drag_from[1])
        self._position = keep_inside(wanted, (self._panel.winfo_width(), self._panel.winfo_height()),
                                     (self._canvas.winfo_width(), self._canvas.winfo_height()))
        self._place()

    def _refresh_options(self):
        """Mostra só o que a ferramenta atual usa."""
        tools = self._tools
        self._size_label.configure(text=f"{tools.size_name.upper()}  ·  {tools.size}")
        self._shape_row.pack_forget()
        self._size_label.pack_forget()
        if tools.is_shape:
            self._shape_row.pack(pady=(8, 0))
        if tools.has_size:
            self._size_label.pack(fill="x", pady=(8, 0))
        is_empty = not tools.is_shape and not tools.has_size
        self._options.pack_propagate(not is_empty)
        if is_empty:  # quadro sem nada dentro não encolhe sozinho
            self._options.configure(height=1)

    def _add_tools(self):
        grid = tk.Frame(self._panel, bg=INK)
        grid.pack()
        self._tool_buttons = {}
        for index, tool in enumerate(GRID):
            button = self._tool_button(grid, tool)
            button.grid(row=index // COLUMNS, column=index % COLUMNS, padx=2, pady=1)
            self._tool_buttons[tool] = button

    def _tool_button(self, parent, tool):
        choose = self._commands["choose_tool"]
        if tool == SHAPE_GROUP:
            return self._icon_button(parent, TOOLS["rect"].icon, lambda: choose(self._tools.last_shape),
                                     "Formas   R · D · O · G")
        details = TOOLS[tool]
        number = f" · {details.number}" if details.number else ""
        return self._icon_button(parent, details.icon, lambda: choose(tool),
                                 f"{details.name}   {details.key.upper()}{number}")

    def _add_colors(self):
        row = self._row()
        self._color_buttons = {}
        for color in COLORS:
            button = self._button(row, self._color(color), lambda color=color: self._commands["choose_color"](color))
            button.pack(side="left")
            self._color_buttons[color] = button
        other = self._icon_button(row, "mais", self._commands["pick_color"], "Outra cor…", COLOR_SIZE, 16)
        other.pack(side="left")

    def _add_options(self):
        self._options = tk.Frame(self._panel, bg=INK)
        self._options.pack(fill="x")
        self._shape_row = tk.Frame(self._options, bg=INK)
        self._shape_buttons = {}
        for tool in SHAPES:
            details = TOOLS[tool]
            button = self._icon_button(self._shape_row, details.icon,
                                       lambda tool=tool: self._commands["choose_tool"](tool),
                                       f"{details.name}   {details.key.upper()}", SHAPE_SIZE)
            button.pack(side="left", padx=2)
            self._shape_buttons[tool] = button
        self._fill_button = self._icon_button(self._shape_row, "preencher", self._commands["toggle_fill"],
                                              "Preencher formas", SHAPE_SIZE, ICON)
        self._fill_button.pack(side="left", padx=2)
        self._size_label = tk.Label(self._options, text="", bg=INK, fg=PAPER_MUTED, font=(FONT, 8, "bold"),
                                    anchor="w")

    def _add_actions(self):
        row = self._row()
        for icon, command, text in (
            ("desfazer", "undo", "Desfazer   Ctrl+Z"),
            ("refazer", "redo", "Refazer   Ctrl+Y"),
            ("cronometro", "toggle_timer", "Cronômetro   Ctrl+T"),
            ("temporizador", "open_countdown_menu", "Temporizador"),
            ("gravar", "toggle_recording", "Gravar tela"),
            ("fundo", "open_background_menu", "Fundo"),
            ("ajuda", "open_help", "Ajuda e atalhos"),
        ):
            button = self._icon_button(row, icon, self._commands[command], text, ACTION_SIZE)
            if command.endswith("_menu"):
                button.configure(command=lambda command=command, button=button: self._open_menu(command, button))
            button.pack(side="left", padx=1)
            if command == "toggle_recording":
                self._record_button = button

    def _open_menu(self, command, button):
        x = button.winfo_rootx() + button.winfo_width() + 6
        self._commands[command](x, button.winfo_rooty())

    def _row(self):
        row = tk.Frame(self._panel, bg=INK)
        row.pack()
        return row

    def _add_separator(self):
        tk.Frame(self._panel, bg=INK_LINE, height=1).pack(fill="x", pady=8)

    def _icon_button(self, parent, icon, command, text, button_size=TOOL_SIZE, size=None):
        button = self._button(parent, self._icon(icon, button_size, size=size), command)
        self._tooltip.attach(button, text)
        return button

    def _button(self, parent, image, command):
        button = tk.Button(parent, image=image, command=command, bg=INK, activebackground=INK_HOVER,
                           relief="flat", bd=0, highlightthickness=0, cursor="hand2", takefocus=0)
        button.bind("<Enter>", lambda event: button.configure(bg=INK_HOVER))
        button.bind("<Leave>", lambda event: button.configure(bg=INK))
        return button

    def _icon(self, name, button_size, is_selected=False, size=None):
        size = size or (ICON if button_size == TOOL_SIZE else SMALL_ICON)
        return self._image((name, button_size, is_selected, size),
                           lambda: draw_icon(name, *button_size, is_selected, size))

    def _color(self, color, is_selected=False):
        return self._image((color, is_selected), lambda: draw_color(color, *COLOR_SIZE, is_selected))

    def _image(self, key, draw):
        """Guarda a imagem: o Tk apaga a que ninguém segura."""
        if key not in self._images:
            self._images[key] = ImageTk.PhotoImage(draw())
        return self._images[key]
