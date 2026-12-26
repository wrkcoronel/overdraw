import time

from overdraw.capture import clipboard
from overdraw.capture.image_file import save_image
from overdraw.capture.screen import grab_screen, window_handle
from overdraw.capture.snip_window import COPIED, COPY_FAILED, SnipWindow

SMALLEST_SNIP = 5
REDRAW_SECONDS = 0.05


class Screenshots:
    """Prints do desenho: a tela inteira ou uma área, sem a barra lateral."""

    def __init__(self, root, canvas, drawing, sidebar, main_thread):
        self._root = root
        self._canvas = canvas
        self._drawing = drawing
        self._sidebar = sidebar
        self._main_thread = main_thread
        self._snip_window = None

    def copy_screen(self):
        """Devolve a mensagem para mostrar na tela."""
        return COPIED if self._copy_image(self._grab()) else COPY_FAILED

    def save_screen(self):
        return f"Salvo em {save_image(self._grab())}"

    def snip(self, area, close_drawing):
        left, top, right, bottom = area
        if right - left < SMALLEST_SNIP or bottom - top < SMALLEST_SNIP:
            return
        image = self._grab(area)
        was_copied = self._copy_image(image)
        close_drawing()
        if self._snip_window is not None:
            self._snip_window.close()
        self._snip_window = SnipWindow(self._root, image, was_copied, self._copy_image, self.copy_text,
                                       _read_text, self._main_thread)

    def copy_text(self, text):
        return clipboard.copy_text(text, window_handle(self._root))

    def _copy_image(self, image):
        return clipboard.copy_image(image, window_handle(self._root))

    def _grab(self, area=None):
        self._drawing.text.commit()
        self._drawing.selection.erase_box()
        self._sidebar.conceal()
        wait_redraw(self._root)
        x, y = self._canvas.winfo_rootx(), self._canvas.winfo_rooty()
        width, height = self._canvas.winfo_width(), self._canvas.winfo_height()
        left, top, right, bottom = area or (0, 0, width, height)
        image = grab_screen((x + max(0, left), y + max(0, top), x + min(width, right), y + min(height, bottom)))
        self._sidebar.restore()
        return image


def wait_redraw(root):
    root.update()
    time.sleep(REDRAW_SECONDS)


def _read_text(image):
    from overdraw.reading.windows_ocr import read_text  # só carrega o OCR quando alguém usa

    return read_text(image)
