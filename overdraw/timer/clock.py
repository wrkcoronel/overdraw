"""Contagem do cronômetro e do temporizador. Não sabe nada de janela."""
import math
import time

STOPWATCH = "up"
COUNTDOWN = "down"
PRESET_MINUTES = (1, 2, 5, 10, 15, 20, 30, 45, 60)
SHORTEST_SECONDS = 60.0


class Clock:
    def __init__(self):
        self.mode = STOPWATCH
        self.is_running = False
        self.is_over = False
        self._total = 300.0
        self._accumulated = 0.0
        self._started_at = 0.0

    def start(self, mode, total=None):
        if total is not None:
            self._total = float(total)
        self.mode = mode
        self.is_running = True
        self.reset()

    def reset(self):
        self._accumulated = 0.0
        self._started_at = time.monotonic()
        self.is_over = False

    def toggle(self):
        if self.is_running:
            self._accumulated = self.elapsed
            self.is_running = False
        else:
            self._resume()

    def adjust(self, seconds):
        self._total = max(SHORTEST_SECONDS, self._total + seconds)
        if self.is_over and self._total > self.elapsed:  # ganhou tempo: volta a contar
            self.is_over = False
            self._resume()

    def finish_if_due(self):
        """Devolve True só no momento em que o temporizador acaba."""
        if self.mode != COUNTDOWN or self.is_over or self.elapsed < self._total:
            return False
        self.is_over = True
        self.is_running = False
        self._accumulated = self._total
        return True

    @property
    def elapsed(self):
        running_for = time.monotonic() - self._started_at if self.is_running else 0.0
        return self._accumulated + running_for

    @property
    def seconds(self):
        """O que aparece no mostrador."""
        if self.mode == STOPWATCH:
            return int(self.elapsed)
        return 0 if self.is_over else math.ceil(self._total - self.elapsed)

    def _resume(self):
        self._started_at = time.monotonic()
        self.is_running = True


def format_seconds(seconds):
    hours, minutes, rest = seconds // 3600, seconds % 3600 // 60, seconds % 60
    return f"{hours}:{minutes:02d}:{rest:02d}" if hours else f"{minutes:02d}:{rest:02d}"


def preset_name(minutes):
    return f"{minutes} min" if minutes < 60 else "1 hora"
