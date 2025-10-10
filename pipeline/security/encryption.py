"""AES-256-GCM encryption for sensitive data fields."""

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class AESEncryptor:
    """AES-256-GCM encryption/decryption for field-level data protection."""

    def __init__(self, key: bytes):
        if len(key) != 32:
            raise ValueError("AES-256 requires a 32-byte key")
        self._aesgcm = AESGCM(key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt a string value, returning base64-encoded nonce+ciphertext."""
        nonce = os.urandom(12)  # 96-bit nonce for GCM
        ciphertext = self._aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
        # Combine nonce + ciphertext and base64 encode
        return base64.b64encode(nonce + ciphertext).decode("utf-8")

    def decrypt(self, token: str) -> str:
        """Decrypt a base64-encoded nonce+ciphertext token."""
        raw = base64.b64decode(token)
        nonce = raw[:12]
        ciphertext = raw[12:]
        plaintext = self._aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")

    def encrypt_fields(self, record: dict, fields: list[str]) -> tuple[dict, list[str]]:
        """Encrypt specified fields in a record dict. Returns (modified_record, encrypted_field_names)."""
        encrypted = []
        result = dict(record)
        for field in fields:
            if field in result and result[field] is not None:
                result[field] = self.encrypt(str(result[field]))
                encrypted.append(field)
        return result, encrypted

    def decrypt_fields(self, record: dict, fields: list[str]) -> dict:
        """Decrypt specified fields in a record dict."""
        result = dict(record)
        for field in fields:
            if field in result and result[field] is not None:
                try:
                    result[field] = self.decrypt(str(result[field]))
                except Exception:
                    pass  # Field may not be encrypted
        return result
