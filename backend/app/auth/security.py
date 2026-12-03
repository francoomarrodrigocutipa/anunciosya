import hashlib
import secrets

from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()
_dummy_hash = password_hash.hash("AnunciosYaDummyPassword1")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, encoded_hash: str) -> bool:
    try:
        return password_hash.verify(password, encoded_hash)
    except (TypeError, ValueError):
        return False


def verify_missing_user_password(password: str) -> None:
    password_hash.verify(password, _dummy_hash)


def generate_session_token() -> str:
    return secrets.token_urlsafe(48)


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)
