from overdraw.recording.recorder import Recorder
from overdraw.recording.recording_window import RecordingWindow


class Recording:
    """Liga o gravador à janelinha dele."""

    def __init__(self, root, main_thread, on_change, close_drawing):
        self._window = RecordingWindow(root, self.stop, close_drawing)
        self._recorder = Recorder(main_thread, self._on_finished)
        self._on_change = on_change
        self.raise_above_drawing = self._window.raise_above_drawing
        self.stop_and_wait = self._recorder.stop_and_wait

    @property
    def is_on(self):
        """Continua ligada até o vídeo terminar de salvar."""
        return self._recorder.is_recording

    def ask(self, on_start):
        """Pergunta quais sons entram. Pedir de novo com a pergunta aberta desiste dela."""
        self._window.toggle_question(on_start)

    def start(self, box, sounds):
        self._window.show_recording()
        self._recorder.start(box, sounds)
        self._on_change()

    def stop(self):
        if self.is_on:
            self._window.show_saving()
            self._recorder.stop()

    def _on_finished(self, path, problem):
        if path is None:
            self._window.show_failure()
        else:
            self._window.show_saved(path, problem)
        self._on_change()
