class History:
    """Sequência de estados do desenho, para desfazer e refazer."""

    def __init__(self):
        self.reset()

    def reset(self):
        self._states = [[]]
        self._index = 0

    @property
    def current(self):
        return self._states[self._index]

    def record(self, state):
        self._states = self._states[: self._index + 1]
        self._states.append(state)
        self._index += 1

    def undo(self):
        """Devolve o estado anterior, ou None se não houver."""
        if self._index == 0:
            return None
        self._index -= 1
        return self.current

    def redo(self):
        if self._index == len(self._states) - 1:
            return None
        self._index += 1
        return self.current
