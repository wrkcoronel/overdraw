"""Objetos COM, a forma como o Windows expõe som e vídeo."""
import ctypes
import uuid
from ctypes import wintypes

RELEASE = 2


def guid(text):
    return (ctypes.c_byte * 16).from_buffer_copy(uuid.UUID(text).bytes_le)


class ComObject:
    """Chama as funções de um objeto do Windows pela posição delas. Falha vira OSError."""

    def __init__(self, pointer):
        self._pointer = pointer

    def call(self, index, *args):
        table = ctypes.cast(self._pointer, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        types = [type(arg) if isinstance(arg, ctypes._SimpleCData) else ctypes.c_void_p for arg in args]
        return ctypes.WINFUNCTYPE(ctypes.HRESULT, ctypes.c_void_p, *types)(table[index])(self._pointer, *args)

    def get(self, index, *args):
        """Para as funções que devolvem outro objeto no último parâmetro."""
        found = ctypes.c_void_p()
        self.call(index, *args, ctypes.byref(found))
        return ComObject(found)

    def release(self):
        table = ctypes.cast(self._pointer, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        ctypes.WINFUNCTYPE(wintypes.ULONG, ctypes.c_void_p)(table[RELEASE])(self._pointer)
