"""Contas das formas. Só números: não sabe nada de tela."""
import math

ELLIPSE_POINTS = 96
SMALLEST_SIDE = 4


def shape_points(tool, start, end, proportional=False, from_center=False):
    x0, y0 = start
    x1, y1 = end
    if proportional and tool in ("line", "arrow"):
        x1, y1 = _snap_line(x0, y0, x1, y1)
    elif proportional:
        x1, y1 = _square_corner(x0, y0, x1, y1)
    if from_center:
        x0, y0 = 2 * x0 - x1, 2 * y0 - y1
    middle_x, middle_y = (x0 + x1) / 2, (y0 + y1) / 2
    if tool == "triangle":
        return [middle_x, y0, x1, y1, x0, y1]
    if tool == "diamond":
        return [middle_x, y0, x1, middle_y, middle_x, y1, x0, middle_y]
    return [x0, y0, x1, y1]


def _square_corner(x0, y0, x1, y1):
    side = max(abs(x1 - x0), abs(y1 - y0))
    return x0 + (side if x1 >= x0 else -side), y0 + (side if y1 >= y0 else -side)


def _snap_line(x0, y0, x1, y1):
    width, height = abs(x1 - x0), abs(y1 - y0)
    if width > 2 * height:
        return x1, y0
    if height > 2 * width:
        return x0, y1
    return _square_corner(x0, y0, x1, y1)


def arrow_head(width):
    return 6 + 3 * width, 8 + 3 * width, 3 + 1.5 * width


def rectangle_outline(x0, y0, x1, y1):
    return [x0, y0, x1, y0, x1, y1, x0, y1]


def ellipse_outline(x0, y0, x1, y1):
    center_x, center_y = (x0 + x1) / 2, (y0 + y1) / 2
    radius_x, radius_y = abs(x1 - x0) / 2, abs(y1 - y0) / 2
    points = []
    for index in range(ELLIPSE_POINTS):
        angle = 2 * math.pi * index / ELLIPSE_POINTS
        points += [center_x + radius_x * math.cos(angle), center_y + radius_y * math.sin(angle)]
    return points


def average_point(points):
    """Média dos vértices: não muda quando a forma gira em torno dela."""
    count = len(points) // 2
    return sum(points[0::2]) / count, sum(points[1::2]) / count


def bounds(points):
    xs, ys = points[0::2], points[1::2]
    return min(xs), min(ys), max(xs), max(ys)


def angle_to(center, x, y):
    return math.degrees(math.atan2(y - center[1], x - center[0]))


def rotate(points, center, degrees):
    angle = math.radians(degrees)
    cosine, sine = math.cos(angle), math.sin(angle)
    rotated = []
    for x, y in zip(points[0::2], points[1::2]):
        dx, dy = x - center[0], y - center[1]
        rotated += [center[0] + dx * cosine - dy * sine, center[1] + dx * sine + dy * cosine]
    return rotated


def stretch(points, side, dx, dy):
    """Estica os pontos puxando um lado ("n", "se"...) da caixa que os envolve."""
    x0, y0, x1, y1 = bounds(points)
    new_x0 = x0 + dx if "w" in side else x0
    new_x1 = x1 + dx if "e" in side else x1
    new_y0 = y0 + dy if "n" in side else y0
    new_y1 = y1 + dy if "s" in side else y1
    scale_x = _scale(x1 - x0, new_x1 - new_x0)
    scale_y = _scale(y1 - y0, new_y1 - new_y0)
    stretched = []
    for x, y in zip(points[0::2], points[1::2]):
        stretched += [new_x0 + (x - x0) * scale_x, new_y0 + (y - y0) * scale_y]
    return stretched


def _scale(old_length, new_length):
    if old_length < 1e-6:  # sem extensão nesse eixo, como uma linha horizontal
        return 1.0
    if abs(new_length) < SMALLEST_SIDE:
        new_length = SMALLEST_SIDE if new_length >= 0 else -SMALLEST_SIDE
    return new_length / old_length
