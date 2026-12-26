import queue
import threading

from overdraw.shared.errors import log_exception

POLL_MILLISECONDS = 40


class MainThread:
    """Leva chamadas de outras threads para a thread do Tk, a única que pode mexer nas janelas."""

    def __init__(self, root):
        self._root = root
        self._calls = queue.Queue()
        self._poll()

    def post(self, function, *args):
        self._calls.put((function, args))

    def run_in_background(self, work, on_done, on_error):
        def run():
            try:
                result = work()
            except Exception:
                log_exception()
                self.post(on_error)
                return
            self.post(on_done, result)

        threading.Thread(target=run, daemon=True).start()

    def _poll(self):
        try:
            while True:
                function, args = self._calls.get_nowait()
                try:
                    function(*args)
                except Exception:
                    log_exception()
        except queue.Empty:
            pass
        finally:
            # sempre reagenda: se o loop parar, o app fica vivo mas surdo ao atalho
            self._root.after(POLL_MILLISECONDS, self._poll)
