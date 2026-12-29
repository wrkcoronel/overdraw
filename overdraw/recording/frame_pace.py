FRAMES_PER_SECOND = 30
MOST_AHEAD = 1  # em quadros


def next_frame_number(seconds, last):
    """O lugar do quadro no vídeo, ou None se ele sobra.

    Os quadros não chegam em intervalos exatos. Quando dois caem no mesmo lugar, o segundo vai para o seguinte.
    """
    exact = seconds * FRAMES_PER_SECOND
    number = max(round(exact), last + 1)
    return number if number - exact <= MOST_AHEAD else None
