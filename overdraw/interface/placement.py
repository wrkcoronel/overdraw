def keep_inside(position, size, area):
    """A posição mais próxima da pedida em que a caixa cabe inteira na área."""
    return tuple(max(0, min(start, whole - length)) for start, length, whole in zip(position, size, area))
