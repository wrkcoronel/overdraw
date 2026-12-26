import os
import time
import traceback


def log_exception():
    """Grava o erro atual em %LOCALAPPDATA%\\Overdraw\\erro.log. Nunca levanta erro."""
    try:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        folder = os.path.join(base, "Overdraw")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "erro.log"), "a", encoding="utf-8") as file:
            file.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n" + traceback.format_exc() + "\n")
    except Exception:
        pass
