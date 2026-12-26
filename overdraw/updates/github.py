import json
import urllib.request

from overdraw import REPOSITORY
from overdraw.updates.release import parse_release

LATEST_RELEASE_URL = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
HEADERS = {"User-Agent": "Overdraw"}
CHUNK = 1 << 17


def fetch_latest_release():
    request = urllib.request.Request(LATEST_RELEASE_URL, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=8) as response:
        return parse_release(json.load(response))


def read_chunks(url):
    """Baixa em partes: devolve (parte, quanto já veio, de 0 a 1)."""
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=30) as response:
        total, received = int(response.headers.get("Content-Length") or 0), 0
        while chunk := response.read(CHUNK):
            received += len(chunk)
            yield chunk, min(1.0, received / total) if total else 0.0
