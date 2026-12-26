import ctypes
import threading
import time
from ctypes import wintypes

from overdraw.shared.errors import log_exception

MODIFIERS = {"alt": 0x1, "ctrl": 0x2, "shift": 0x4, "win": 0x8}
NO_REPEAT = 0x4000
BEFORE_F1 = 0x6F
HOTKEY_MESSAGE = 0x0312
WAIT_SECONDS = 2


def parse_hotkey(text):
    modifiers, key = NO_REPEAT, None
    for part in text.lower().replace(" ", "").split("+"):
        if part in MODIFIERS:
            modifiers |= MODIFIERS[part]
        elif part.startswith("f") and part[1:].isdigit():
            key = BEFORE_F1 + int(part[1:])
        elif len(part) == 1:
            key = ord(part.upper())
        else:
            raise ValueError(f"Tecla desconhecida: {part}")
    if key is None:
        raise ValueError("Atalho sem tecla principal")
    return modifiers, key


def listen_hotkey(text, on_press):
    """Escuta o atalho em outra thread. Devolve False se outro programa já o usa."""
    modifiers, key = parse_hotkey(text)
    is_ready, registered = threading.Event(), []

    def run():
        user32 = ctypes.windll.user32
        if user32.RegisterHotKey(None, 1, modifiers, key):
            registered.append(True)
        is_ready.set()
        if registered:
            _read_messages(user32, on_press)

    threading.Thread(target=run, daemon=True).start()
    is_ready.wait(WAIT_SECONDS)
    return bool(registered)


def _read_messages(user32, on_press):
    message = wintypes.MSG()
    while True:
        result = user32.GetMessageW(ctypes.byref(message), None, 0, 0)
        if result == 0:  # WM_QUIT
            return
        if result == -1:  # não gira em falso: registra e tenta de novo
            log_exception()
            time.sleep(0.5)
        elif message.message == HOTKEY_MESSAGE:
            on_press()
