import ctypes
import io
import time
from ctypes import wintypes

BITMAP = 8  # CF_DIB
UNICODE_TEXT = 13  # CF_UNICODETEXT
BMP_FILE_HEADER = 14
MOVEABLE = 0x0002


def copy_image(image, owner=None):
    """Copia a imagem para a área de transferência, sem salvar arquivo."""
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, "BMP")
    return _copy(BITMAP, buffer.getvalue()[BMP_FILE_HEADER:], owner)


def copy_text(text, owner=None):
    return _copy(UNICODE_TEXT, text.replace("\n", "\r\n").encode("utf-16-le") + b"\0\0", owner)


def _copy(data_format, data, owner):
    user32, kernel32 = _windows_functions()
    if not _open(user32, owner):
        return False
    try:
        user32.EmptyClipboard()
        handle = kernel32.GlobalAlloc(MOVEABLE, len(data))
        if not handle:
            return False
        ctypes.memmove(kernel32.GlobalLock(handle), data, len(data))
        kernel32.GlobalUnlock(handle)
        if not user32.SetClipboardData(data_format, handle):
            kernel32.GlobalFree(handle)
            return False
        return True
    finally:
        user32.CloseClipboard()


def _open(user32, owner):
    for _ in range(10):  # outro programa pode estar com a área de transferência aberta
        if user32.OpenClipboard(owner):
            return True
        time.sleep(0.05)
    return False


def _windows_functions():
    user32, kernel32 = ctypes.windll.user32, ctypes.windll.kernel32
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    return user32, kernel32
