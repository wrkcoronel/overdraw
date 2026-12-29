"""Ícones no traço do ícone do programa: caneta meio torta, linhas abertas e uma cor só."""
import re

from PIL import Image, ImageDraw

from overdraw.shared.theme import INK, INK_SELECTED, PAPER

GRID = 24  # os desenhos usam um quadro de 24 x 24
STROKE = 2
SMOOTH = 8  # desenha maior e reduz, para a borda sair lisa
CURVE_STEPS = 16
DROP = ((0, -5.6), (4.4, -4), (5.4, 0.6), (3.6, 4.8), (-0.6, 5.6), (-4.8, 3.8), (-5.6, -0.8), (-3.8, -4.6))

STROKES = {
    "selecionar": "M6 4.2 L18.4 11 L12.8 12.6 L10.2 18.6 Z M13.6 14 L17.6 19.4",
    "caneta": "M5 19.4 L6.6 14.4 L16 4.6 L19.4 7.8 L10 17.6 Z M14 7 L17 10 M12.8 20.2 Q15.6 18.4 19.6 19.6",
    "marca-texto": "M8.4 12.2 L14.6 4.4 L19.6 8.6 L13.2 16 Z M8.4 12.2 L7.2 16.4 L13.2 16 M4.4 20 L15.6 19.7",
    "linha": "M5 19 L19 5.2",
    "seta": "M5 19.2 L18.6 5.6 M10.6 5.4 L18.8 5.2 L18.6 13.4",
    "retangulo": "M8 5.6 L19.6 5.2 L19.3 18.4 L4.6 18.8 L4.8 8.6",
    "elipse": "M9 5.6 Q15.4 3.6 18.8 8.4 Q21 14.6 15.4 18.4 Q8.6 20.6 5.2 15.4 Q3.4 11.4 5.8 8",
    "losango": "M10 6 L12.2 4 L20 11.8 L12 20 L4 12.2 L7.4 8.6",
    "triangulo": "M10.4 7.4 L12.2 4.6 L20 18.8 L4 19.2 L8.4 11",
    "texto": "M5 7.8 L5.2 5 L18.8 4.8 L18.9 7.6 M12 5 L11.8 19 M9.4 19.2 L14.4 19",
    "borracha": "M4.8 14.4 L13 5.2 L19.4 10.8 L11.6 19 L8.4 18.8 Z M9 9.8 L15.4 15.2 M14.8 19.6 L19.8 19.4",
    "laser": "M4.8 19.6 L13.2 11 M15.8 3.8 L15.9 6.6 M20.2 8.6 L17.4 8.7 M19.2 4.6 L17.6 6.2 "
             "M11.2 5 L12.8 6.4 M19 13 L17.4 11.6",
    "embacar": "M8.4 5 L4.6 5.2 L4.4 19 L8.4 18.9",
    "conta-gotas": "M5 19.4 L5.8 15.8 L13 8.6 L15.8 11.4 L8.6 18.4 Z M11.6 7.2 L17.2 12.8 "
                   "M14.2 8 Q17 3.6 19.4 5.2 Q20.6 7.6 16.4 10.2",
    "capturar": "M4.6 9.4 L4.4 4.6 L9.4 4.4 M19.4 14.8 L19.6 19.4 L14.8 19.6 "
                "M8.6 12.2 Q9.4 8.2 13 8.6 Q16.4 9.6 15.2 13.2 Q13.2 16.4 10 15",
    "preencher": "M2.8 11.6 L11 4 L19 12.2 L10.4 20 Z M4.4 12 L17.6 12 M5 13.2 L16.6 13.2 M6 14.4 L15.4 14.4 "
                 "M7.4 15.6 L14 15.6 M8.6 16.8 L12.8 16.8 M9.8 18 L11.4 18 M8 1.8 L11 4.6 "
                 "M21 15.6 Q18.8 19 21 20 Q23 19 21 15.6 M21 17.6 L21 19",
    "desfazer": "M8.4 4.8 L4.6 8.8 L8.8 12.6 M5 8.8 Q18.6 6.6 19 13.6 Q18.6 19 11.6 18.8",
    "refazer": "M15.6 4.8 L19.4 8.8 L15.2 12.6 M19 8.8 Q5.4 6.6 5 13.6 Q5.4 19 12.4 18.8",
    "cronometro": "M9.6 3.8 L14.4 3.6 M10 6.8 Q5 8.4 5.2 13.6 Q6.2 20 12.2 20 Q18.6 19.4 18.8 13.2 "
                  "Q18.4 7.6 13 6.6 M12 10 L12.1 13.8 L14.6 15",
    "temporizador": "M6 4.4 L18 4.2 M6.2 19.8 L18 19.6 M7.6 4.6 Q7.4 9.4 12 12 Q16.4 14.8 16.4 19.4 "
                    "M16.4 4.6 Q16.4 9 13.6 11 M10.4 13 Q7.6 15 7.6 19.4",
    "gravar": "M8 5 L19.8 4.8 L19.6 19 L4.4 19.2 L4.6 8 M12.2 8.8 Q15.6 9 15.2 12.2 Q14.6 15.4 11.6 15.2 "
              "Q8.6 14.6 9 11.6 Q9.6 9 12.2 8.8 M11.4 11.6 L12.8 12.6",
    "mover": "M7 9 L7.1 9.2 M12 9 L12.1 9.2 M17 9 L17.1 9.2 M7 15 L7.1 15.2 M12 15 L12.1 15.2 M17 15 L17.1 15.2",
    "esconder": "M5 14.2 L19 13.8",
    "fundo": "M8 4.8 L20 4.6 L19.8 15.8 L4.4 16 L4.2 7 M9 19.8 L15.4 19.6 M12 16.2 L12 19.4",
    "ajuda": "M8.4 9 Q8.8 4.6 12.6 4.8 Q16.4 5.4 15.6 8.8 Q14.8 11.2 12.2 12.4 L12 14.8 M12 19 L12.1 19.2",
    "mais": "M12 6.4 L12.2 17.8 M6.2 12.2 L17.8 12",
}
PIXELS = {"embacar": [(11, 4), (19, 4), (15, 8), (11, 12), (19, 12), (15, 16), (19, 16)]}
PIXEL_SIZE = 3
SELECTED_RADIUS = 7


def draw_icon(name, width, height, is_selected=False, size=GRID):
    """Ícone no meio de um botão."""
    image, pen = _new_image(width, height, is_selected)
    scale = size / GRID
    left, top = (width - size) // 2, (height - size) // 2
    for points in _to_lines(STROKES[name]):
        _draw_line(pen, [(left + x * scale, top + y * scale) for x, y in points], STROKE * scale)
    for x, y in PIXELS.get(name, ()):
        box = (left + x * scale, top + y * scale, left + (x + PIXEL_SIZE) * scale, top + (y + PIXEL_SIZE) * scale)
        pen.rectangle([value * SMOOTH for value in box[:2]] + [value * SMOOTH - 1 for value in box[2:]], fill=PAPER)
    return _reduce(image, width, height)


def draw_color(color, width, height, is_selected=False):
    """A cor como um pingo de tinta."""
    image, pen = _new_image(width, height, is_selected)
    if color == "#1e1e1e":  # o preto some no painel
        pen.polygon(_drop(width, height, 1), fill=PAPER)
        pen.polygon(_drop(width, height, 0.8), fill=INK)
    pen.polygon(_drop(width, height, 0.8 if color == "#1e1e1e" else 1), fill=color)
    return _reduce(image, width, height)


def _new_image(width, height, is_selected):
    size = (width * SMOOTH, height * SMOOTH)
    image = Image.new("RGBA", size)
    pen = ImageDraw.Draw(image)
    if is_selected:
        pen.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), SELECTED_RADIUS * SMOOTH, fill=INK_SELECTED)
    return image, pen


def _reduce(image, width, height):
    return image.resize((width, height), Image.BOX)


def _drop(width, height, scale):
    corners = [(width / 2 + x * scale, height / 2 + y * scale) for x, y in DROP]
    points = []
    for index, corner in enumerate(corners):  # curva passando pelo meio de cada lado
        before, after = _middle(corners[index - 1], corner), _middle(corner, corners[(index + 1) % len(corners)])
        points += _curve(before, corner, after)
    return [(x * SMOOTH, y * SMOOTH) for x, y in points]


def _middle(a, b):
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2


def _draw_line(pen, points, width):
    points = [(x * SMOOTH, y * SMOOTH) for x, y in points]
    pen.line(points, fill=PAPER, width=round(width * SMOOTH))
    radius = width * SMOOTH / 2
    for x, y in points:
        pen.ellipse((x - radius, y - radius, x + radius, y + radius), fill=PAPER)


def _to_lines(path):
    """Lê o desenho: M começa um traço, L faz reta, Q faz curva e Z fecha."""
    lines = []
    for command, numbers in re.findall(r"([MLQZ])([^MLQZ]*)", path):
        values = [float(value) for value in numbers.split()]
        if command == "M":
            lines.append([tuple(values)])
        elif command == "L":
            lines[-1].append(tuple(values))
        elif command == "Q":
            lines[-1] += _curve(lines[-1][-1], tuple(values[:2]), tuple(values[2:]))
        else:
            lines[-1].append(lines[-1][0])
    return lines


def _curve(start, control, end):
    points = []
    for step in range(1, CURVE_STEPS + 1):
        t = step / CURVE_STEPS
        points.append(tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c
                            for a, b, c in zip(start, control, end)))
    return points
