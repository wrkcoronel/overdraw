from PIL import Image

from overdraw.config import HOTKEY
from overdraw.shared.errors import log_exception
from overdraw.shared.resources import resource_path

NAME = "Overdraw"


class Tray:
    """Ícone ao lado do relógio. Sem o pystray, o Overdraw segue só pelo atalho."""

    def __init__(self, commands, updater, is_recording):
        self._icon = None
        updater.on_found = self.refresh
        try:
            self._icon = self._create(commands, updater, is_recording)
            self._icon.run_detached()
        except Exception:
            log_exception()
            self._icon = None

    def notify(self, message):
        if self._icon is not None:
            try:
                self._icon.notify(message, NAME)
            except Exception:
                log_exception()

    def stop(self):
        if self._icon is not None:
            try:
                self._icon.stop()
            except Exception:
                log_exception()

    def refresh(self):
        if self._icon is not None:
            self._icon.update_menu()

    def _create(self, commands, updater, is_recording):
        import pystray

        def item(text, command, **options):
            return pystray.MenuItem(text, lambda *_: command(), **options)

        menu = pystray.Menu(
            item(f"Abrir/fechar desenho ({HOTKEY})", commands["toggle"], default=True),
            item("Tirar print da área", commands["snip"]),
            item(lambda _: "Parar gravação" if is_recording() else "Gravar tela", commands["record"]),
            item("Cronômetro", commands["stopwatch"]),
            item("Temporizador", commands["countdown"]),
            item(lambda _: f"Atualizar para {updater.available.version}" if updater.available else "Atualizar",
                 commands["update"], visible=lambda _: updater.available is not None),
            item("Sair", commands["quit"]),
        )
        return pystray.Icon(NAME, Image.open(resource_path("app", "overdraw.png")), NAME, menu)
