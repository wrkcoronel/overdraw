from array import array
from functools import reduce

from overdraw.recording.sound_track import SoundTrack

LOUDEST = 32767


class Mixer:
    """Junta as fontes escolhidas em uma trilha só, cada uma no seu instante."""

    def __init__(self, sources, started_at):
        self._sources = sources
        self._tracks = [SoundTrack(started_at) for _ in sources]
        self._waiting = [bytearray() for _ in sources]

    def read(self, now):
        """O próximo trecho que todas as fontes já entregaram."""
        for source, track, waiting in zip(self._sources, self._tracks, self._waiting):
            waiting += track.place(source.read(), now)
        return self._take_ready()

    def finish(self, now):
        content = self.read(now)
        for track, waiting in zip(self._tracks, self._waiting):
            waiting += track.finish(now)
        return content + self._take_ready()

    def _take_ready(self):
        size = min(len(waiting) for waiting in self._waiting)
        pieces = [bytes(waiting[:size]) for waiting in self._waiting]
        for waiting in self._waiting:
            del waiting[:size]
        return reduce(mix, pieces)


def mix(first, second):
    """Soma dois sons de 16 bits. O que passa do volume máximo fica no máximo, sem estalar."""
    if not any(first):
        return second
    if not any(second):
        return first
    mixed = (max(-LOUDEST, min(LOUDEST, a + b)) for a, b in zip(array("h", first), array("h", second)))
    return array("h", mixed).tobytes()
