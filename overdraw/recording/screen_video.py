import av

from overdraw.recording.frame_pace import FRAMES_PER_SECOND
from overdraw.recording.monitors import monitor_index


def open_screen(box):
    """As imagens do monitor, com o cursor do mouse, no ritmo do vídeo."""
    try:
        return _open_by_graphics_card(box)
    except (OSError, av.error.FFmpegError):  # monitor girado, em outra placa ou acesso remoto
        return _open_by_desktop(box)


def _open_by_graphics_card(box):
    source = f"ddagrab=output_idx={monitor_index(box)}:framerate={FRAMES_PER_SECOND}:draw_mouse=1"
    return av.open(f"{source},hwdownload,format=bgra", format="lavfi")


def _open_by_desktop(box):
    """Funciona em qualquer monitor, mas faz o cursor piscar na tela enquanto grava."""
    left, top, right, bottom = box
    return av.open("desktop", format="gdigrab", options={
        "framerate": str(FRAMES_PER_SECOND),
        "offset_x": str(left),
        "offset_y": str(top),
        "video_size": f"{right - left}x{bottom - top}",
        "draw_mouse": "1",
    })
