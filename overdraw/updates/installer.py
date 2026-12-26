import glob
import hashlib
import os
import shutil
import subprocess
import tempfile

from overdraw.updates.github import read_chunks
from overdraw.updates.release import INSTALLER_NAME

FOLDER_PREFIX = "overdraw_atualizacao_"
OPTIONS = ("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART")
DETACHED_PROCESS = 0x00000008
NEW_PROCESS_GROUP = 0x00000200


class DownloadCanceled(Exception):
    pass


def download_installer(release, is_canceled, on_progress):
    """Baixa o instalador, confere o SHA-256 e devolve o caminho dele."""
    path = os.path.join(tempfile.mkdtemp(prefix=FOLDER_PREFIX), INSTALLER_NAME)
    digest = hashlib.sha256()
    try:
        with open(path, "wb") as file:
            for chunk, progress in read_chunks(release.installer_url):
                if is_canceled():
                    raise DownloadCanceled
                file.write(chunk)
                digest.update(chunk)
                on_progress(progress)
        if digest.hexdigest() != release.sha256:
            raise ValueError("o SHA-256 do instalador não confere")
    except BaseException:
        discard_installer(path)
        raise
    return path


def run_installer(path):
    """Instala por cima em modo silencioso. O instalador abre a versão nova no fim."""
    # sem isto o Overdraw novo se acharia filho deste e usaria a pasta temporária do antigo
    environment = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    subprocess.Popen([path, *OPTIONS], env=environment, close_fds=True,
                     creationflags=DETACHED_PROCESS | NEW_PROCESS_GROUP)


def discard_installer(path):
    shutil.rmtree(os.path.dirname(path), ignore_errors=True)


def discard_old_installers():
    for path in glob.glob(os.path.join(tempfile.gettempdir(), FOLDER_PREFIX + "*", INSTALLER_NAME)):
        discard_installer(path)
