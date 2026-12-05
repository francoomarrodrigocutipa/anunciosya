import json
import time
from urllib.parse import parse_qs

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from httpx import AsyncClient, MockTransport, Request, Response

from app.auth.google import (
    GOOGLE_KEYS_URL,
    GOOGLE_TOKEN_URL,
    GoogleAttempt,
    GoogleIdentity,
    GoogleIdentityError,
    GoogleOAuth,
)
from app.core.config import Settings


async def test_google_exchanges_a_code_and_validates_signed_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    google = GoogleOAuth(
        Settings(
            google_client_id="test-client.apps.googleusercontent.com",
            google_client_secret="test-secret",
            google_redirect_uri="http://127.0.0.1:8000/api/v1/auth/google/callback",
        )
    )
    attempt = GoogleAttempt.create("login", None)
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key()))
    public_key["kid"] = "google-test-key"
    now = int(time.time())
    claims = {
        "iss": "https://accounts.google.com",
        "aud": google.client_id,
        "iat": now,
        "exp": now + 60,
        "sub": "test-google-account",
        "nonce": attempt.nonce,
        "email": "USUARIO@example.com",
        "email_verified": True,
    }

    def respond(request: Request) -> Response:
        if str(request.url) == GOOGLE_TOKEN_URL:
            form = parse_qs(request.content.decode())
            assert form["code"] == ["sample-code"]
            assert form["code_verifier"] == [attempt.verifier]
            assert form["redirect_uri"] == [google.redirect_uri]
            return Response(
                200,
                json={
                    "id_token": jwt.encode(
                        claims, private_key, algorithm="RS256", headers={"kid": public_key["kid"]}
                    )
                },
            )
        assert str(request.url) == GOOGLE_KEYS_URL
        return Response(200, json={"keys": [public_key]})

    def mock_client(**kwargs) -> AsyncClient:
        return AsyncClient(transport=MockTransport(respond), **kwargs)

    monkeypatch.setattr("app.auth.google.httpx.AsyncClient", mock_client)

    assert await google.exchange("sample-code", attempt) == GoogleIdentity(
        subject="test-google-account", email="usuario@example.com"
    )

    for field, invalid_value in [
        ("aud", "another-client"),
        ("nonce", "another-attempt"),
        ("email_verified", False),
        ("exp", now - 1),
    ]:
        original = claims[field]
        claims[field] = invalid_value
        with pytest.raises(GoogleIdentityError):
            await google.exchange("sample-code", attempt)
        claims[field] = original
