"""PBKDF2-based key derivation for AES-256 encryption."""

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from pipeline.config.settings import settings
from pipeline.security.encryption import AESEncryptor


class KeyManager:
    """Derives encryption keys from master password using PBKDF2."""

    def __init__(self):
        self._key = self._derive_key()
        self._encryptor = AESEncryptor(self._key)

    def _derive_key(self) -> bytes:
        """Derive a 32-byte AES-256 key using PBKDF2-HMAC-SHA256."""
        password = settings.encryption.master_password.encode("utf-8")
        salt = bytes.fromhex(settings.encryption.salt)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480000,
        )
        return kdf.derive(password)

    @property
    def encryptor(self) -> AESEncryptor:
        return self._encryptor


# Module-level singleton
_key_manager: KeyManager | None = None


def get_key_manager() -> KeyManager:
    global _key_manager
    if _key_manager is None:
        _key_manager = KeyManager()
    return _key_manager


def get_encryptor() -> AESEncryptor:
    return get_key_manager().encryptor
