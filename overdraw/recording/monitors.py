"""O número que a placa de vídeo dá a cada monitor."""
import ctypes
from ctypes import wintypes

from overdraw.shared.com import ComObject, guid

I_FACTORY = guid("770AAE78-F26F-4DBA-A829-253C83D1B387")
ENUM_ADAPTERS = ENUM_OUTPUTS = GET_DESCRIPTION = 7  # posição de cada função na tabela do objeto COM
MAIN_ADAPTER = 0
NOT_ROTATED = (0, 1)


class OutputDescription(ctypes.Structure):
    _fields_ = [("DeviceName", wintypes.WCHAR * 32), ("DesktopCoordinates", wintypes.RECT),
                ("AttachedToDesktop", wintypes.BOOL), ("Rotation", ctypes.c_int), ("Monitor", wintypes.HANDLE)]


def monitor_index(box):
    """Levanta OSError se o monitor é de outra placa ou está girado."""
    pointer = ctypes.c_void_p()
    ctypes.OleDLL("dxgi").CreateDXGIFactory1(ctypes.byref(I_FACTORY), ctypes.byref(pointer))
    factory = ComObject(pointer)
    try:
        adapter = factory.get(ENUM_ADAPTERS, ctypes.c_uint(MAIN_ADAPTER))
        try:
            return _find(adapter, tuple(box))
        finally:
            adapter.release()
    finally:
        factory.release()


def _find(adapter, box):
    index = 0
    while True:
        output = adapter.get(ENUM_OUTPUTS, ctypes.c_uint(index))  # OSError depois do último
        try:
            description = OutputDescription()
            output.call(GET_DESCRIPTION, ctypes.byref(description))
        finally:
            output.release()
        area = description.DesktopCoordinates
        if (area.left, area.top, area.right, area.bottom) == box and description.Rotation in NOT_ROTATED:
            return index
        index += 1
