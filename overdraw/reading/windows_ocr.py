from PIL import Image, ImageOps
from winrt.windows.graphics.imaging import BitmapPixelFormat, SoftwareBitmap
from winrt.windows.media.ocr import OcrEngine
from winrt.windows.storage.streams import DataWriter

from overdraw.reading.text_cleanup import fix_digits, join_lines

ZOOM = 2  # letra de tela é pequena para o OCR
MARGIN = 10


def read_text(image):
    """Lê o texto da imagem com o OCR do próprio Windows, sem internet. Rode fora da thread do Tk."""
    result = _engine().recognize_async(_bitmap(image)).get()
    lines = []
    for line in result.lines:
        boxes = [word.bounding_rect for word in line.words]
        lines.append((line.text, boxes[0].x, boxes[-1].x + boxes[-1].width, boxes[0].width))
    return fix_digits(join_lines(lines))


def _engine():
    for language in OcrEngine.available_recognizer_languages:
        if language.language_tag.lower().startswith("pt"):  # o leitor em inglês erra os acentos
            return OcrEngine.try_create_from_language(language)
    engine = OcrEngine.try_create_from_user_profile_languages()
    if engine is None:
        raise RuntimeError("nenhum idioma com OCR instalado no Windows")
    return engine


def _bitmap(image):
    image = image.convert("RGB")
    image = ImageOps.expand(image, MARGIN, image.getpixel((0, 0)))
    scale = min(ZOOM, OcrEngine.max_image_dimension / max(image.size))
    size = [max(1, int(side * scale)) for side in image.size]
    image = image.resize(size, Image.Resampling.LANCZOS).convert("RGBA")
    writer = DataWriter()
    writer.write_bytes(image.tobytes("raw", "BGRA"))
    return SoftwareBitmap.create_copy_from_buffer(writer.detach_buffer(), BitmapPixelFormat.BGRA8, *size)
