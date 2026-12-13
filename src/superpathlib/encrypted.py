import subprocess
from functools import cache

from package_utils.secrets_ import load_secret

from .path import Path


class EncryptedPath(Path):
    @property
    def byte_content(self) -> bytes:
        return run_gpg(self.read_bytes(), "--decrypt")

    @byte_content.setter
    def byte_content(self, value: bytes) -> None:
        self.write_bytes(run_gpg(value, "--symmetric"))


def run_gpg(data: bytes, command: str) -> bytes:
    arguments = ("gpg", "--passphrase-fd", "0", "--batch", "--quiet", command)
    return subprocess.check_output(arguments, input=load_passphrase() + data)  # noqa: S603


@cache
def load_passphrase() -> bytes:
    return f"{load_secret('file encryption')}\n".encode()
