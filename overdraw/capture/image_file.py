import os
import time

from overdraw.config import SAVE_DIR


def save_image(image):
    os.makedirs(SAVE_DIR, exist_ok=True)
    path = os.path.join(SAVE_DIR, time.strftime("overdraw_%Y%m%d_%H%M%S.png"))
    image.save(path)
    return path
