import sys
import threading
import time
import webbrowser

from overdraw import VERSION
from overdraw.shared.errors import log_exception
from overdraw.updates.github import fetch_latest_release
from overdraw.updates.installer import (
    DownloadCanceled, discard_installer, discard_old_installers, download_installer, run_installer)
from overdraw.updates.release import is_newer

CHECK_SECONDS = 24 * 3600


class Updater:
    """Procura versão nova, oferece, baixa e instala. A rede fica fora da thread do Tk."""

    def __init__(self, window, main_thread, is_busy, quit_app):
        self._window = window
        self._main_thread = main_thread
        self._is_busy = is_busy
        self._quit_app = quit_app
        self._cancel = None
        self._installer = None
        self.available = None
        self.on_found = lambda: None

    def start_checking(self):
        threading.Thread(target=self._check_forever, daemon=True).start()

    def check(self):
        try:
            release = fetch_latest_release()
        except Exception:  # sem internet, tenta de novo na próxima
            return
        if release is not None and is_newer(release.version, VERSION):
            self._main_thread.post(self._offer, release)

    def update(self):
        if self._cancel is not None:  # já está baixando
            return
        if not getattr(sys, "frozen", False):
            self._open_page()
            return
        self._window.show("Baixando a atualização...", ("Cancelar", self.dismiss), has_progress=True)
        self._cancel = threading.Event()
        threading.Thread(target=self._download, args=(self.available, self._cancel), daemon=True).start()

    def dismiss(self):
        if self._cancel is not None:
            self._cancel.set()
            self._cancel = None
        if self._installer is not None:
            discard_installer(self._installer)
            self._installer = None
        self._window.close()

    def on_drawing_opened(self):
        """Devolve True se escondeu a janelinha, para ela não sair na captura."""
        if self._window.is_open:
            self._window.hide()
        return self._window.is_open

    def on_free(self):
        """Quando o desenho fecha ou a gravação termina. Instalar antes disso perderia o vídeo."""
        if self._is_busy():
            return
        self._window.reveal()
        if self._installer is not None:
            self._install()

    def _check_forever(self):
        discard_old_installers()
        while True:
            self.check()
            time.sleep(CHECK_SECONDS)

    def _offer(self, release):
        self.available = release
        self.on_found()
        if not self._window.is_open:
            self._window.show(f"Tem uma versão nova do Overdraw: {release.version}\nA sua é a {VERSION}.",
                              ("Atualizar", self.update), ("Depois", self.dismiss))

    def _download(self, release, cancel):
        def on_progress(progress):
            self._main_thread.post(self._on_progress, cancel, progress)

        try:
            path = download_installer(release, cancel.is_set, on_progress)
        except DownloadCanceled:
            return
        except Exception:
            log_exception()
            self._main_thread.post(self._on_failed, cancel)
            return
        self._main_thread.post(self._on_downloaded, cancel, path)

    def _on_progress(self, cancel, progress):
        if cancel is self._cancel:
            self._window.set_progress(progress)

    def _on_downloaded(self, cancel, path):
        if cancel is not self._cancel:
            discard_installer(path)
            return
        self._installer = path
        if not self._is_busy():
            self._install()

    def _on_failed(self, cancel):
        if cancel is self._cancel:
            self._show_failure()

    def _install(self):
        path, self._installer = self._installer, None
        try:
            run_installer(path)
        except OSError:
            log_exception()
            discard_installer(path)
            self._show_failure()
            return
        self._quit_app()

    def _show_failure(self):
        self._cancel = None
        self._window.show("Não consegui atualizar agora. Tente de novo mais tarde.",
                          ("Abrir página", self._open_page), ("Fechar", self.dismiss))

    def _open_page(self):
        self.dismiss()
        webbrowser.open(self.available.page_url)
