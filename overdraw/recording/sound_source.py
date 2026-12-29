"""O som do computador e o do microfone, lidos direto do Windows (WASAPI)."""
import ctypes
import time
from ctypes import wintypes
from dataclasses import dataclass

from overdraw.shared.com import ComObject, guid

RATE = 48000
CHANNELS = 2
BYTES_PER_SAMPLE = 2 * CHANNELS
BUFFER_SECONDS = 2
CHECK_DEVICE_SECONDS = 1

SHARED_MODE = 0
LOOPBACK = 0x00020000
CONVERT_FORMAT = 0x80000000 | 0x08000000  # o Windows entrega sempre no formato pedido
SILENT_PACKET = 0x2
PLAYBACK, MICROPHONE = 0, 1
MULTIMEDIA = 1
ANY_CONTEXT = 0x17
PCM = 1
UNITS_PER_SECOND = 10_000_000  # o Windows conta o tempo de 100 em 100 nanossegundos

# posição de cada função na tabela do objeto COM
GET_DEFAULT_ENDPOINT = 4
ACTIVATE, GET_ID = 3, 5
INITIALIZE, START, STOP, GET_SERVICE = 3, 10, 11, 14
GET_BUFFER, RELEASE_BUFFER, GET_NEXT_PACKET_SIZE = 3, 4, 5


class WaveFormat(ctypes.Structure):
    _pack_ = 1
    _layout_ = "ms"
    _fields_ = [("wFormatTag", wintypes.WORD), ("nChannels", wintypes.WORD), ("nSamplesPerSec", wintypes.DWORD),
                ("nAvgBytesPerSec", wintypes.DWORD), ("nBlockAlign", wintypes.WORD),
                ("wBitsPerSample", wintypes.WORD), ("cbSize", wintypes.WORD)]


DEVICE_ENUMERATOR = guid("BCDE0395-E52F-467C-8E3D-C4579291692E")
I_DEVICE_ENUMERATOR = guid("A95664D2-9614-4F35-A746-DE8DB63617E6")
I_AUDIO_CLIENT = guid("1CB9AD4C-DBFA-4C32-B178-C2F568A703B2")
I_CAPTURE_CLIENT = guid("C8ADBD64-E71E-48A0-A4DE-185C395CD317")

ole32 = ctypes.OleDLL("ole32")
ole32.CoTaskMemFree.argtypes = [ctypes.c_void_p]
ole32.CoTaskMemFree.restype = None


@dataclass(frozen=True)
class SoundKind:
    direction: int
    flags: int


COMPUTER_SOUND = SoundKind(PLAYBACK, LOOPBACK | CONVERT_FORMAT)
VOICE = SoundKind(MICROPHONE, CONVERT_FORMAT)


class SoundSource:
    """Abrir, ler e fechar têm que ser na mesma thread. Se o aparelho padrão mudar, passa para o novo."""

    def __init__(self, kind):
        self._kind = kind
        self._enumerator = self._client = self._capture = self._device_id = None
        self._checked_at = 0
        self.was_found = False

    def __enter__(self):
        ole32.CoInitializeEx(None, 0)
        pointer = ctypes.c_void_p()
        ole32.CoCreateInstance(DEVICE_ENUMERATOR, None, ANY_CONTEXT, I_DEVICE_ENUMERATOR, ctypes.byref(pointer))
        self._enumerator = ComObject(pointer)
        self._follow_default_device()
        return self

    def __exit__(self, *error):
        self._close_device()
        self._enumerator.release()
        ole32.CoUninitialize()

    def read(self):
        """O que chegou desde a última leitura: [(instante no relógio perf_counter, bytes)]."""
        self._follow_default_device()
        packets = []
        try:
            while self._capture is not None and self._has_packet():
                packets.append(self._read_packet())
        except OSError:  # o aparelho sumiu, como um fone desconectado
            self._close_device()
        return packets

    def _follow_default_device(self):
        now = time.perf_counter()
        if self._checked_at and now - self._checked_at < CHECK_DEVICE_SECONDS:
            return
        self._checked_at = now
        try:
            device = self._enumerator.get(GET_DEFAULT_ENDPOINT, ctypes.c_int(self._kind.direction), ctypes.c_int(MULTIMEDIA))
        except OSError:  # computador sem esse aparelho
            self._close_device()
            return
        try:
            device_id = _read_id(device)
            if device_id != self._device_id:
                self._close_device()
                self._open_device(device)
                self._device_id = device_id
        except OSError:
            self._close_device()
        finally:
            device.release()

    def _open_device(self, device):
        self._client = device.get(ACTIVATE, ctypes.byref(I_AUDIO_CLIENT), ctypes.c_uint32(ANY_CONTEXT), None)
        sound_format = WaveFormat(PCM, CHANNELS, RATE, RATE * BYTES_PER_SAMPLE, BYTES_PER_SAMPLE, 16, 0)
        self._client.call(INITIALIZE, ctypes.c_int(SHARED_MODE), ctypes.c_uint32(self._kind.flags),
                          ctypes.c_int64(BUFFER_SECONDS * UNITS_PER_SECOND), ctypes.c_int64(0),
                          ctypes.byref(sound_format), None)
        self._capture = self._client.get(GET_SERVICE, ctypes.byref(I_CAPTURE_CLIENT))
        self._client.call(START)
        self.was_found = True

    def _close_device(self):
        for part in (self._capture, self._client):
            if part is not None:
                part.release()
        self._capture = self._client = self._device_id = None

    def _has_packet(self):
        size = ctypes.c_uint32()
        self._capture.call(GET_NEXT_PACKET_SIZE, ctypes.byref(size))
        return size.value > 0

    def _read_packet(self):
        data, samples, flags = ctypes.c_void_p(), ctypes.c_uint32(), ctypes.c_uint32()
        position, played_at = ctypes.c_uint64(), ctypes.c_uint64()
        self._capture.call(GET_BUFFER, ctypes.byref(data), ctypes.byref(samples), ctypes.byref(flags),
                           ctypes.byref(position), ctypes.byref(played_at))
        size = samples.value * BYTES_PER_SAMPLE
        content = bytes(size) if flags.value & SILENT_PACKET else ctypes.string_at(data, size)
        self._capture.call(RELEASE_BUFFER, samples)
        return played_at.value / UNITS_PER_SECOND, content


def _read_id(device):
    text = ctypes.c_wchar_p()
    device.call(GET_ID, ctypes.byref(text))
    device_id = text.value
    ole32.CoTaskMemFree(text)
    return device_id
