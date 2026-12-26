from PIL import ImageTk


class Background:
    """O que fica atrás do desenho: a tela capturada ou uma cor lisa."""

    def __init__(self, canvas):
        self._canvas = canvas
        self._item = canvas.create_image(0, 0, anchor="nw", tags="bg")
        self._photo = None
        self._color = None
        self.capture = None

    @property
    def is_capture(self):
        return self._color is None and self.capture is not None

    def show_capture(self, image):
        self.capture = image
        self._photo = ImageTk.PhotoImage(image)
        self._canvas.itemconfigure(self._item, image=self._photo)
        self.set_color(self._color)

    def set_color(self, color):
        """Sem cor (None), mostra a tela capturada."""
        self._color = color
        if self.is_capture:
            self._canvas.itemconfigure(self._item, state="normal")
            self._canvas.configure(bg="black")
        else:
            self._canvas.itemconfigure(self._item, state="hidden")
            self._canvas.configure(bg=color or "#ffffff")
