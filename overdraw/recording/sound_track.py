from overdraw.recording.sound_source import BYTES_PER_SAMPLE, RATE

TOLERANCE = RATE // 50  # diferença menor que 20 ms é só imprecisão do relógio
SILENCE_AFTER = RATE
STILL_ARRIVING = RATE // 2


class SoundTrack:
    """Põe cada som no instante certo. O Windows não manda nada quando nada toca, então preenche com silêncio."""

    def __init__(self, started_at):
        self._started_at = started_at
        self.length = 0

    def place(self, packets, now):
        """Devolve os bytes que continuam a trilha."""
        pieces = [self._place_packet(played_at, content) for played_at, content in packets]
        if self._sample_at(now) - self.length > SILENCE_AFTER:
            pieces.append(self._silence_until(self._sample_at(now) - STILL_ARRIVING))
        return b"".join(pieces)

    def finish(self, now):
        return self._silence_until(self._sample_at(now))

    def _place_packet(self, played_at, content):
        start = self._sample_at(played_at)
        if start < 0:  # tocou antes de a gravação começar
            content = content[-start * BYTES_PER_SAMPLE:]
            start = 0
        silence = self._silence_until(start) if start - self.length > TOLERANCE else b""
        self.length += len(content) // BYTES_PER_SAMPLE
        return silence + content

    def _silence_until(self, sample):
        missing = max(0, sample - self.length)
        self.length += missing
        return bytes(missing * BYTES_PER_SAMPLE)

    def _sample_at(self, instant):
        return round((instant - self._started_at) * RATE)
