import tkinter as tk

from overdraw.drawing.tools import COLORS, SHAPES, TOOLS
from overdraw.interface.tooltip import Tooltip
from overdraw.shared.resources import resource_path
from overdraw.shared.theme import ACTIVE, BORDER, BUTTON, FONT, HOVER, MUTED, PANEL, TEXT

SHAPE_GROUP = "shape"
GRID = ("select", "pen", "marker", "line", "arrow", SHAPE_GROUP, "text", "eraser", "laser", "blur",
        "picker", "snip")
COLUMNS = 4
POSITION = {"x": 12, "y": 12, "anchor": "nw"}


class Sidebar:
    """Painel com as ferramentas, as cores e as ações."""

    def __init__(self, canvas, tools, commands):
        self._canvas = canvas
        self._tools = tools
        self._commands = commands
        self._icons = {}
        self._blank = tk.PhotoImage(width=1, height=1)
        self._is_visible = True
        self._panel = tk.Frame(canvas, bg=PANEL, padx=10, pady=10, highlightthickness=1,
                               highlightbackground=BORDER)
        self._panel.place(**POSITION)
        self._tooltip = Tooltip(canvas, self._panel)
        self._add_tools()
        self._add_separator()
        self._add_colors()
        self._add_options()
        self._add_separator()
        self._add_actions()
        self.refresh()

    def toggle(self):
        self._is_visible = not self._is_visible
        self.restore()

    def restore(self):
        if self._is_visible:
            self._panel.place(**POSITION)
        else:
            self.conceal()

    def conceal(self):
        """Esconde só até o próximo restore(), como durante um print."""
        self._panel.place_forget()

    def refresh(self):
        tools = self._tools
        for tool, button in self._tool_buttons.items():
            is_current = tools.is_shape if tool == SHAPE_GROUP else tool == tools.current
            button.configure(bg=ACTIVE if is_current else BUTTON)
        self._tool_buttons[SHAPE_GROUP].configure(image=self._icon(TOOLS[tools.last_shape].icon))
        for tool, button in self._shape_buttons.items():
            button.configure(bg=ACTIVE if tool == tools.current else BUTTON)
        self._fill_button.configure(bg=ACTIVE if tools.fill else BUTTON)
        for color, button in self._color_buttons.items():
            edge = _color_edge(color, is_current=color == tools.color)
            button.configure(highlightbackground=edge, highlightcolor=edge)
        self._refresh_options()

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
        grid = tk.Frame(self._panel, bg=PANEL)
        grid.pack()
        self._tool_buttons = {}
        for index, tool in enumerate(GRID):
            button = self._tool_button(grid, tool)
            button.grid(row=index // COLUMNS, column=index % COLUMNS, padx=3, pady=2)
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
            button = self._color_button(row, color, lambda color=color: self._commands["choose_color"](color))
            button.configure(activebackground=color, highlightcolor=color)
            self._color_buttons[color] = button
        other = self._color_button(row, BUTTON, self._commands["pick_color"])
        other.configure(text="+", compound="center", fg=TEXT, activebackground=ACTIVE, font=(FONT, 9, "bold"))
        self._tooltip.attach(other, "Outra cor…")

    def _color_button(self, row, color, command):
        button = tk.Button(row, image=self._blank, width=12, height=12, bg=color, relief="flat", bd=0,
                           highlightthickness=2, highlightbackground=color, cursor="hand2", takefocus=0,
                           command=command)
        button.pack(side="left", padx=1)
        return button

    def _add_options(self):
        self._options = tk.Frame(self._panel, bg=PANEL)
        self._options.pack(fill="x")
        self._shape_row = tk.Frame(self._options, bg=PANEL)
        self._shape_buttons = {}
        for tool in SHAPES:
            details = TOOLS[tool]
            button = self._icon_button(self._shape_row, details.icon,
                                       lambda tool=tool: self._commands["choose_tool"](tool),
                                       f"{details.name}   {details.key.upper()}", 28, 28)
            button.pack(side="left", padx=2)
            self._shape_buttons[tool] = button
        self._fill_button = self._icon_button(self._shape_row, "preencher", self._commands["toggle_fill"],
                                              "Preencher formas", 28, 28)
        self._fill_button.pack(side="left", padx=2)
        self._size_label = tk.Label(self._options, text="", bg=PANEL, fg=MUTED, font=(FONT, 8, "bold"),
                                    anchor="w")

    def _add_actions(self):
        row = self._row()
        for icon, command, text in (
            ("desfazer", "undo", "Desfazer   Ctrl+Z"),
            ("refazer", "redo", "Refazer   Ctrl+Y"),
            ("cronometro", "toggle_timer", "Cronômetro   Ctrl+T"),
            ("temporizador", "open_countdown_menu", "Temporizador"),
            ("quadro-verde", "open_background_menu", "Fundo"),
            ("ajuda", "open_help", "Ajuda e atalhos"),
        ):
            button = self._icon_button(row, icon, self._commands[command], text, 26, 28)
            if command.endswith("_menu"):
                button.configure(command=lambda command=command, button=button: self._open_menu(command, button))
            button.pack(side="left", padx=1)

    def _open_menu(self, command, button):
        x = button.winfo_rootx() + button.winfo_width() + 6
        self._commands[command](x, button.winfo_rooty())

    def _row(self):
        row = tk.Frame(self._panel, bg=PANEL)
        row.pack()
        return row

    def _add_separator(self):
        tk.Frame(self._panel, bg=BORDER, height=1).pack(fill="x", pady=8)

    def _icon_button(self, parent, icon, command, text, width=34, height=30):
        button = tk.Button(parent, image=self._icon(icon), command=command, width=width, height=height,
                           bg=BUTTON, activebackground=ACTIVE, relief="flat", bd=0, highlightthickness=0,
                           cursor="hand2", takefocus=0)
        button.bind("<Enter>", lambda event: _swap_background(button, BUTTON, HOVER))
        button.bind("<Leave>", lambda event: _swap_background(button, HOVER, BUTTON))
        self._tooltip.attach(button, text)
        return button

    def _icon(self, name):
        if name not in self._icons:
            self._icons[name] = tk.PhotoImage(file=resource_path("ui", "png", f"{name}.png"))
        return self._icons[name]


def _swap_background(button, old, new):
    if button.cget("bg") == old:
        button.configure(bg=new)


def _color_edge(color, is_current):
    if is_current:
        return "white"
    return BORDER if color == "#1e1e1e" else color  # o preto some no painel
