from PIL import Image, ImageDraw, ImageTk

from overdraw.capture.screen import grab_screen, hex_color
from overdraw.drawing.hints import pointer_position
from overdraw.shared.theme import BORDER, FONT, PANEL, TEXT

PIXELS = 15  # lado, em pixels da tela, da área ampliada; use número ímpar
ZOOM = 10
DIAMETER = PIXELS * ZOOM
GAP = 26
LABEL_HEIGHT = 30
FRAME_MILLISECONDS = 16


class Loupe:
    """Lupa do conta-gotas: círculo com zoom ao lado do mouse e a cor do pixel central."""

    def __init__(self, canvas):
        self._canvas = canvas
        self._position = (0, 0)
        self._photo = None
        self._job = None

    def show(self):
        self._position = pointer_position(self._canvas)
        self._job = self._canvas.after_idle(self._draw)

    def follow(self, x, y):
        self._position = (x, y)
        if self._job is None:
            self._job = self._canvas.after(FRAME_MILLISECONDS, self._draw)

    def hide(self):
        if self._job is not None:
            self._canvas.after_cancel(self._job)
            self._job = None
        self._canvas.delete("loupe")
        self._photo = None

    def _draw(self):
        self._job = None
        canvas = self._canvas
        x, y = self._position
        half = PIXELS // 2
        screen_x, screen_y = canvas.winfo_rootx() + x, canvas.winfo_rooty() + y
        # a lupa fica afastada do mouse, então não aparece na própria captura
        image = grab_screen((screen_x - half, screen_y - half, screen_x + half + 1, screen_y + half + 1))
        color = hex_color(image.getpixel((half, half)))
        self._photo = ImageTk.PhotoImage(_magnified(image))
        canvas.delete("loupe")
        self._draw_circle(*self._corner(x, y), color)
        canvas.tag_raise("loupe")

    def _corner(self, x, y):
        fits_right = x + GAP + DIAMETER < self._canvas.winfo_width() - 4
        fits_below = y + GAP + DIAMETER + LABEL_HEIGHT < self._canvas.winfo_height() - 4
        left = x + GAP if fits_right else x - GAP - DIAMETER
        top = y + GAP if fits_below else y - GAP - DIAMETER - LABEL_HEIGHT
        return left, top

    def _draw_circle(self, left, top, color):
        canvas = self._canvas
        right, bottom, middle = left + DIAMETER, top + DIAMETER, left + DIAMETER / 2
        canvas.create_image(left, top, image=self._photo, anchor="nw", tags="loupe")
        canvas.create_oval(left, top, right, bottom, outline="#ffffff", width=3, tags="loupe")
        canvas.create_oval(left - 2, top - 2, right + 2, bottom + 2, outline=PANEL, width=1, tags="loupe")
        canvas.create_rectangle(middle - 52, bottom + 6, middle + 52, bottom + 28, fill=PANEL,
                                outline=BORDER, tags="loupe")
        canvas.create_rectangle(middle - 46, bottom + 11, middle - 32, bottom + 23, fill=color,
                                outline="#ffffff", tags="loupe")
        canvas.create_text(middle - 26, bottom + 17, text=color.upper(), anchor="w", fill=TEXT,
                           font=(FONT, 10, "bold"), tags="loupe")


def _magnified(image):
    big = image.resize((DIAMETER, DIAMETER), Image.Resampling.NEAREST).convert("RGBA")
    start = PIXELS // 2 * ZOOM
    end = start + ZOOM - 1
    pen = ImageDraw.Draw(big)
    pen.rectangle((start, start, end, end), outline="#000000", width=2)
    pen.rectangle((start + 2, start + 2, end - 2, end - 2), outline="#ffffff", width=1)
    mask = Image.new("L", (DIAMETER * 4, DIAMETER * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, DIAMETER * 4 - 1, DIAMETER * 4 - 1), fill=255)
    big.putalpha(mask.resize((DIAMETER, DIAMETER), Image.Resampling.LANCZOS))
    return big
