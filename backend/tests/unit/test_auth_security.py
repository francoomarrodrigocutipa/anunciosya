import pytest
from pydantic import ValidationError

from app.auth.schemas import RegisterRequest
from app.auth.security import hash_password, hash_session_token, verify_password


def test_password_is_hashed_and_verifiable() -> None:
    raw_password = "ClaveSegura123"
    encoded = hash_password(raw_password)

    assert raw_password not in encoded
    assert verify_password(raw_password, encoded)
    assert not verify_password("ClaveIncorrecta123", encoded)


@pytest.mark.parametrize(
    "password",
    [
        "Corta1",
        "sololetras",
        "123456789",
        "a" * 128 + "1",
    ],
)
def test_registration_password_policy_rejects_invalid_values(password: str) -> None:
    with pytest.raises(ValidationError):
        RegisterRequest(email="user@example.com", password=password)


def test_session_tokens_are_not_stored_verbatim() -> None:
    token = "token-visible-solo-en-cookie"

    digest = hash_session_token(token)

    assert token not in digest
    assert len(digest) == 64
