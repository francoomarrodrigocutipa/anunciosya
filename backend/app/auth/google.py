import base64
import hashlib
import secrets
import time
from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlencode

import httpx
import jwt
from pydantic import BaseModel, EmailStr, TypeAdapter, ValidationError

from app.core.config import GOOGLE_CALLBACK_PATH, Settings

GOOGLE_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_KEYS_URL = "https://www.googleapis.com/oauth2/v3/certs"
GOOGLE_ISSUERS = ("https://accounts.google.com", "accounts.google.com")
ATTEMPT_TTL_SECONDS = 600
ATTEMPT_ISSUER = "anunciosya:google-oauth"
GoogleAction = Literal["login", "register", "link"]
email_adapter = TypeAdapter(EmailStr)


class GoogleIdentityError(Exception):
    pass


class GoogleAttempt(BaseModel):
    state: str
    nonce: str
    verifier: str
    action: GoogleAction
    session_hash: str | None

    @classmethod
    def create(cls, action: GoogleAction, session_hash: str | None) -> "GoogleAttempt":
        return cls(
            state=secrets.token_urlsafe(32),
            nonce=secrets.token_urlsafe(32),
            verifier=secrets.token_urlsafe(32),
            action=action,
            session_hash=session_hash,
        )


@dataclass(frozen=True)
class GoogleIdentity:
    subject: str
    email: str


class GoogleOAuth:
    def __init__(self, settings: Settings) -> None:
        self.client_id = settings.google_client_id.strip()
        self.client_secret = settings.google_client_secret
        self.redirect_uri = str(settings.google_redirect_uri or "")
        self.frontend_origin = (
            str(settings.google_frontend_origin).rstrip("/")
            if settings.google_frontend_origin
            else self.redirect_uri.removesuffix(GOOGLE_CALLBACK_PATH)
        )

    @property
    def enabled(self) -> bool:
        return bool(self.client_id and self.client_secret.get_secret_value() and self.redirect_uri)

    def authorization_url(self, attempt: GoogleAttempt) -> str:
        digest = hashlib.sha256(attempt.verifier.encode()).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
        query = urlencode(
            {
                "client_id": self.client_id,
                "redirect_uri": self.redirect_uri,
                "response_type": "code",
                "scope": "openid email",
                "prompt": "select_account",
                "state": attempt.state,
                "nonce": attempt.nonce,
                "code_challenge": challenge,
                "code_challenge_method": "S256",
            }
        )
        return f"{GOOGLE_AUTHORIZE_URL}?{query}"

    def _attempt_key(self) -> bytes:
        secret = self.client_secret.get_secret_value().encode()
        return hashlib.sha256(ATTEMPT_ISSUER.encode() + b"\x00" + secret).digest()

    def sign_attempt(self, attempt: GoogleAttempt) -> str:
        return jwt.encode(
            {
                **attempt.model_dump(),
                "iss": ATTEMPT_ISSUER,
                "exp": int(time.time()) + ATTEMPT_TTL_SECONDS,
            },
            self._attempt_key(),
            algorithm="HS256",
        )

    def read_attempt(self, cookie: str, state: str) -> GoogleAttempt | None:
        try:
            claims = jwt.decode(
                cookie,
                self._attempt_key(),
                algorithms=["HS256"],
                issuer=ATTEMPT_ISSUER,
                options={"require": ["exp", "iss"]},
            )
            attempt = GoogleAttempt.model_validate(claims)
        except (jwt.InvalidTokenError, ValidationError):
            return None
        if not secrets.compare_digest(attempt.state.encode(), state.encode()):
            return None
        return attempt

    async def exchange(self, code: str, attempt: GoogleAttempt) -> GoogleIdentity:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                response = await client.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "grant_type": "authorization_code",
                        "code": code,
                        "client_id": self.client_id,
                        "client_secret": self.client_secret.get_secret_value(),
                        "redirect_uri": self.redirect_uri,
                        "code_verifier": attempt.verifier,
                    },
                )
                token = response.raise_for_status().json()["id_token"]
                kid = jwt.get_unverified_header(token)["kid"]
                keys = (await client.get(GOOGLE_KEYS_URL)).raise_for_status().json()
            key = jwt.PyJWKSet.from_dict(keys)[kid]
            claims = jwt.decode(
                token,
                key,
                algorithms=["RS256"],
                audience=self.client_id,
                issuer=GOOGLE_ISSUERS,
                options={
                    "strict_aud": True,
                    "require": ["iss", "aud", "sub", "iat", "exp", "nonce", "email"],
                },
            )
            subject = claims["sub"]
            verified = claims.get("email_verified")
            if (
                not 1 <= len(subject) <= 255
                or not subject.isascii()
                or not isinstance(claims["nonce"], str)
                or not secrets.compare_digest(claims["nonce"].encode(), attempt.nonce.encode())
                or claims.get("azp", self.client_id) != self.client_id
                or (verified is not True and verified != "true")
            ):
                raise GoogleIdentityError
            email = email_adapter.validate_python(claims["email"]).lower()
            return GoogleIdentity(subject=subject, email=email)
        except (httpx.HTTPError, jwt.PyJWTError, ValueError, KeyError, TypeError) as exc:
            raise GoogleIdentityError from exc
