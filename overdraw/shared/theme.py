"""Visual do Windows 11, no tema escuro."""
import tkinter as tk

FONT = "Segoe UI"
PANEL = "#202020"
BUTTON = "#2d2d2d"
HOVER = "#3a3a3a"
ACTIVE = "#0078d4"
BORDER = "#454545"
TEXT = "#ffffff"
MUTED = "#a0a0a0"
SUCCESS = "#2f9e44"
DANGER = "#e03131"


def dark_menu(parent):
    return tk.Menu(parent, tearoff=0, bg=PANEL, fg=TEXT, activebackground=ACTIVE,
                   activeforeground="white", bd=0, font=(FONT, 10))


def text_button(parent, text, command, color=BUTTON, **options):
    return tk.Button(parent, text=text, command=command, bg=color, fg=TEXT, relief="flat", bd=0,
                     activeforeground="white", pady=4, font=(FONT, 10), cursor="hand2", takefocus=0,
                     **options)


def floating_window(parent, **options):
    """Janela sem borda, sempre no topo."""
    window = tk.Toplevel(parent)
    window.overrideredirect(True)
    window.attributes("-topmost", True)
    window.configure(**options)
    return window
