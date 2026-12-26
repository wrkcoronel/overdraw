import ctypes
from ctypes import wintypes

from PIL import Image, ImageGrab

NEAREST_MONITOR = 2
TOPMOST = -1
SHOW_WINDOW = 0x0040


class MonitorInfo(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


def active_monitor():
    """(x0, y0, x1, y1) do monitor onde o mouse está."""
    user32 = ctypes.windll.user32
    user32.MonitorFromPoint.restype = wintypes.HANDLE
    user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
    user32.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MonitorInfo)]
    point = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(point))
    info = MonitorInfo()
    info.cbSize = ctypes.sizeof(MonitorInfo)
    user32.GetMonitorInfoW(user32.MonitorFromPoint(point, NEAREST_MONITOR), ctypes.byref(info))
    monitor = info.rcMonitor
    return monitor.left, monitor.top, monitor.right, monitor.bottom


def grab_screen(box):
    return ImageGrab.grab(bbox=box, all_screens=True).convert("RGB")


def hex_color(pixel):
    return "#%02x%02x%02x" % pixel


def window_handle(window):
    return ctypes.windll.user32.GetParent(window.winfo_id())


def cover(window, box):
    """Posição exata em pixels físicos, para vários monitores e escalas de tela."""
    x0, y0, x1, y1 = box
    ctypes.windll.user32.SetWindowPos(window_handle(window), TOPMOST, x0, y0, x1 - x0, y1 - y0, SHOW_WINDOW)


def pixelate(image, block):
    """Mosaico estilo TV: blocos quadrados, cada um com a cor média da área."""
    width, height = image.size
    block = max(2, min(int(block), max(2, min(width, height) // 2)))
    small_size = max(1, round(width / block)), max(1, round(height / block))
    small = image.convert("RGB").resize(small_size, Image.Resampling.BOX)
    return small.resize((width, height), Image.Resampling.NEAREST)
