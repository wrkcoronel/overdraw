"""Ajustes de janela que o Tk não oferece."""
import ctypes
from ctypes import wintypes

from overdraw.capture.screen import window_handle

EXCLUDE_FROM_CAPTURE = 0x11

user32 = ctypes.WinDLL("user32")
user32.SetWindowDisplayAffinity.argtypes = [wintypes.HWND, wintypes.DWORD]


def give_keyboard_back(root, raise_window):
    """Depois de um clique em outra janela, devolve o teclado ao desenho aberto. Sem isto, Tab e Esc param."""
    if root.state() != "withdrawn":
        root.focus_force()
        raise_window()  # o desenho veio para a frente junto com o teclado


def hide_from_capture(window):
    """A janela aparece na tela, mas não nos prints nem na gravação."""
    window.update_idletasks()
    user32.SetWindowDisplayAffinity(window_handle(window), EXCLUDE_FROM_CAPTURE)
