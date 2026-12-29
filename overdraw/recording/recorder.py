import os
import threading
import time
from contextlib import ExitStack

from overdraw.config import VIDEO_DIR
from overdraw.recording.sound_source import COMPUTER_SOUND, VOICE, SoundSource
from overdraw.shared.errors import log_exception

FINISH_SECONDS = 15
NOT_FOUND = {
    COMPUTER_SOUND: "Saiu sem o som do computador: não achei a saída de som.",
    VOICE: "Saiu sem a sua voz: não achei o microfone, ou o Windows não deixou usar.",
}
INTERRUPTED = "A gravação parou antes da hora. O vídeo vai só até ali."


class Recorder:
    """Grava um monitor e os sons escolhidos em outra thread."""

    def __init__(self, main_thread, on_finished):
        self._main_thread = main_thread
        self._on_finished = on_finished
        self._stop = threading.Event()
        self._thread = None

    @property
    def is_recording(self):
        return self._thread is not None

    def start(self, box, sounds):
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, args=(box, sounds), daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()

    def stop_and_wait(self):
        """Para antes de o programa sair, senão o fim do vídeo se perde."""
        self.stop()
        if self._thread is not None:
            self._thread.join(FINISH_SECONDS)

    def _run(self, box, sounds):
        path, problem = None, None
        try:
            os.makedirs(VIDEO_DIR, exist_ok=True)
            path = os.path.join(VIDEO_DIR, time.strftime("overdraw_%Y%m%d_%H%M%S.mp4"))
            problem = _record(path, box, sounds, self._stop)
        except Exception:  # o que já foi gravado continua valendo
            log_exception()
            problem = INTERRUPTED
            if path is None or not os.path.exists(path):
                path = None
        self._main_thread.post(self._finish, path, problem)

    def _finish(self, path, problem):
        self._thread = None
        self._on_finished(path, problem)


def _record(path, box, sounds, stop):
    """Devolve o que faltou na gravação, ou None."""
    from overdraw.recording.mixer import Mixer
    from overdraw.recording.screen_video import open_screen  # só carrega o vídeo quando alguém grava
    from overdraw.recording.video_file import VideoFile

    left, top, right, bottom = box
    with open_screen(box) as screen, ExitStack() as opened:
        sources = [opened.enter_context(SoundSource(sound)) for sound in sounds]
        video = VideoFile(path, right - left, bottom - top, has_sound=bool(sources))
        try:
            started_at = time.perf_counter()
            mixer = Mixer(sources, started_at) if sources else None
            for frame in screen.decode(video=0):
                now = time.perf_counter()
                video.add_frame(frame, now - started_at)
                if mixer is not None:
                    video.add_sound(mixer.read(now))
                if stop.is_set():
                    break
            if mixer is not None:
                video.add_sound(mixer.finish(time.perf_counter()))
        finally:
            video.close()
        missing = [NOT_FOUND[sound] for sound, source in zip(sounds, sources) if not source.was_found]
        return "\n".join(missing) or None
