import ctypes
import sys
import tkinter as tk
from tkinter import messagebox

from overdraw.app import Overdraw
from overdraw.config import HOTKEY
from overdraw.interface.hotkey import listen_hotkey

PER_MONITOR_DPI = 2


def main():
    ctypes.windll.shcore.SetProcessDpiAwareness(PER_MONITOR_DPI)
    root = tk.Tk()
    root.title("Overdraw")
    app = Overdraw(root)
    try:
        is_listening = listen_hotkey(HOTKEY, app.from_other_thread(app.toggle))
    except ValueError as error:
        messagebox.showerror("Overdraw", f"Atalho inválido: {error}")
        return
    if not is_listening:
        messagebox.showerror("Overdraw", f"Não consegui registrar o atalho {HOTKEY}.\n"
                                         "Ele já está em uso (talvez o Overdraw já esteja aberto).")
        return
    app.start_background_services()
    if "--show" in sys.argv:
        app.show()
    root.mainloop()


if __name__ == "__main__":
    main()
