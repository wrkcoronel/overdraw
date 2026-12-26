"""Regras das ferramentas: quais existem, seus atalhos e tamanhos."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Tool:
    id: str
    name: str
    key: str
    icon: str
    number: str = ""


@dataclass(frozen=True)
class SizeRange:
    lowest: int
    highest: int
    step: int

    def move(self, size, steps):
        return max(self.lowest, min(self.highest, size + steps * self.step))


TOOLS = {tool.id: tool for tool in (
    Tool("select", "Selecionar / mover", "v", "selecionar", "1"),
    Tool("rect", "Retângulo", "r", "retangulo", "2"),
    Tool("diamond", "Losango", "d", "losango", "3"),
    Tool("ellipse", "Elipse", "o", "elipse", "4"),
    Tool("arrow", "Seta", "a", "seta", "5"),
    Tool("line", "Linha", "l", "linha", "6"),
    Tool("pen", "Caneta", "p", "caneta", "7"),
    Tool("text", "Texto", "t", "texto", "8"),
    Tool("eraser", "Borracha", "e", "borracha", "0"),
    Tool("laser", "Laser", "k", "laser"),
    Tool("triangle", "Triângulo", "g", "triangulo"),
    Tool("marker", "Marca-texto", "m", "marca-texto"),
    Tool("snip", "Print da área", "s", "capturar"),
    Tool("picker", "Conta-gotas", "i", "conta-gotas"),
    Tool("blur", "Embaçar (censurar)", "b", "embacar"),
)}
SHAPES = ("rect", "diamond", "ellipse", "triangle")
WITHOUT_SIZE = ("select", "snip", "picker")

COLORS = ("#e03131", "#f08c00", "#fcc419", "#2f9e44", "#1971c2", "#9c36b5", "#ffffff", "#1e1e1e")
DEFAULT_SIZE = 4
INITIAL_SIZES = {"marker": 16, "text": 24, "eraser": 12, "laser": 14, "blur": 12}
DEFAULT_RANGE = SizeRange(1, 80, 1)
SIZE_RANGES = {
    "text": SizeRange(8, 200, 2),
    "marker": SizeRange(2, 120, 2),
    "eraser": SizeRange(2, 200, 2),
    "laser": SizeRange(2, 120, 2),
    "blur": SizeRange(4, 60, 2),
}
SIZE_NAMES = {"text": "Tamanho do texto", "eraser": "Tamanho da borracha", "blur": "Tamanho do bloco"}

_BY_KEY = {tool.key: tool.id for tool in TOOLS.values()}
_BY_KEY.update({tool.number: tool.id for tool in TOOLS.values() if tool.number})
_BY_KEY["x"] = "pen"  # igual ao Excalidraw


def tool_for_key(key):
    return _BY_KEY.get(key)


class ToolBox:
    """A ferramenta em uso, com a cor, o preenchimento e o tamanho de cada uma."""

    def __init__(self):
        self.current = "pen"
        self.before_picker = "pen"
        self.last_shape = "rect"
        self.color = COLORS[0]
        self.fill = False
        self._sizes = {tool: INITIAL_SIZES.get(tool, DEFAULT_SIZE) for tool in TOOLS}

    def choose(self, tool):
        if tool == "picker" and self.current != "picker":
            self.before_picker = self.current
        if tool in SHAPES:
            self.last_shape = tool
        self.current = tool

    @property
    def is_shape(self):
        return self.current in SHAPES

    @property
    def has_size(self):
        return self.current not in WITHOUT_SIZE

    @property
    def size(self):
        return self._sizes[self.current]

    @property
    def size_name(self):
        return SIZE_NAMES.get(self.current, "Espessura")

    def change_size(self, steps):
        size_range = SIZE_RANGES.get(self.current, DEFAULT_RANGE)
        self._sizes[self.current] = size_range.move(self.size, steps)
