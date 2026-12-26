"""O que é uma versão publicada e quando ela é mais nova."""
import re
from dataclasses import dataclass
from urllib.parse import urlparse

INSTALLER_NAME = "Overdraw-Setup.exe"


@dataclass(frozen=True)
class Release:
    version: str
    page_url: str
    installer_url: str
    sha256: str


def parse_release(report):
    """Devolve None se a versão ainda não tiver um instalador que dê para conferir."""
    version = report["tag_name"].removeprefix("v")
    if not re.fullmatch(r"\d+(\.\d+)*", version):
        return None
    for asset in report.get("assets", []):
        method, _, sha256 = (asset.get("digest") or "").partition(":")
        url = asset.get("browser_download_url", "")
        if asset.get("name") == INSTALLER_NAME and method == "sha256" and _is_from_github(url):
            return Release(version, report["html_url"], url, sha256.lower())
    return None


def is_newer(version, current):
    return _numbers(version) > _numbers(current)


def _numbers(version):
    return tuple(int(part) for part in version.split("."))


def _is_from_github(url):
    address = urlparse(url)
    host = address.hostname or ""
    return address.scheme == "https" and (host == "github.com" or host.endswith(".githubusercontent.com"))
