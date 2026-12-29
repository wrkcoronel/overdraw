from fractions import Fraction

import av
from av.video.frame import PictureType
from av.video.reformatter import ColorRange, Colorspace

from overdraw.recording.frame_pace import FRAMES_PER_SECOND, next_frame_number
from overdraw.recording.sound_source import BYTES_PER_SAMPLE, RATE

VIDEO_OPTIONS = {"preset": "veryfast", "crf": "23"}
SOUND_BITS_PER_SECOND = 160_000
READABLE_IF_INTERRUPTED = {"movflags": "+hybrid_fragmented"}
HD_COLORS = 1  # BT.709, o que os players esperam


class VideoFile:
    """MP4 com vídeo H.264 e, se pedido, som AAC."""

    def __init__(self, path, width, height, has_sound):
        self._file = av.open(path, "w", format="mp4", options=READABLE_IF_INTERRUPTED)
        self._video = self._file.add_stream("libx264", rate=FRAMES_PER_SECOND, options=VIDEO_OPTIONS)
        self._video.width, self._video.height = width // 2 * 2, height // 2 * 2  # o H.264 só aceita tamanho par
        self._video.pix_fmt = "yuv420p"
        context = self._video.codec_context
        context.colorspace = context.color_primaries = context.color_trc = HD_COLORS
        context.color_range = ColorRange.MPEG
        self._sound = None
        if has_sound:
            self._sound = self._file.add_stream("aac", rate=RATE, layout="stereo", bit_rate=SOUND_BITS_PER_SECOND)
        self._last_frame = -1
        self._samples = 0

    def add_frame(self, frame, seconds):
        number = next_frame_number(seconds, self._last_frame)
        if number is None:
            return
        self._last_frame = number
        frame = frame.reformat(self._video.width, self._video.height, "yuv420p", dst_colorspace=Colorspace.ITU709,
                               dst_color_range=ColorRange.MPEG)
        frame.pts, frame.time_base = number, Fraction(1, FRAMES_PER_SECOND)
        frame.pict_type = PictureType.NONE  # a captura marca todo quadro como completo, e o vídeo sairia enorme
        self._file.mux(self._video.encode(frame))

    def add_sound(self, content):
        if not content:
            return
        frame = av.AudioFrame("s16", "stereo", len(content) // BYTES_PER_SAMPLE)
        frame.planes[0].update(content)
        frame.sample_rate = RATE
        frame.pts, frame.time_base = self._samples, Fraction(1, RATE)
        self._samples += frame.samples
        self._file.mux(self._sound.encode(frame))

    def close(self):
        try:
            self._file.mux(self._video.encode(None))
            if self._samples:
                self._file.mux(self._sound.encode(None))
        finally:
            self._file.close()
