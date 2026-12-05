import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import Advertiser, Session
from app.auth.repository import AdvertiserRepository, SessionRepository
from app.auth.security import (
    generate_csrf_token,
    generate_session_token,
    hash_password,
    hash_session_token,
    verify_missing_user_password,
    verify_password,
)
from app.core.config import Settings


class EmailAlreadyRegisteredError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class GoogleLinkError(Exception):
    pass


@dataclass(frozen=True)
class NewSession:
    advertiser: Advertiser
    token: str
    csrf_token: str
    expires_at: datetime


@dataclass(frozen=True)
class AuthContext:
    advertiser: Advertiser
    session: Session


class AuthService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self.session = session
        self.settings = settings
        self.advertisers = AdvertiserRepository(session)
        self.sessions = SessionRepository(session)

    async def register(self, email: str, password: str) -> Advertiser:
        normalized_email = email.strip().lower()
        if await self.advertisers.get_by_email(normalized_email) is not None:
            raise EmailAlreadyRegisteredError
        return await self.advertisers.add(normalized_email, hash_password(password))

    async def login(self, email: str, password: str) -> NewSession:
        advertiser = await self.advertisers.get_by_email(email)
        if advertiser is None or advertiser.password_hash is None:
            verify_missing_user_password(password)
            raise InvalidCredentialsError
        if not verify_password(password, advertiser.password_hash):
            raise InvalidCredentialsError
        return await self._create_session(advertiser)

    async def login_with_google(self, subject: str, email: str) -> NewSession:
        advertiser = await self.advertisers.get_by_google_subject(subject)
        if advertiser is None:
            advertiser = await self.advertisers.add_google(email, subject)
        if advertiser is None:
            # A concurrent callback may already have created this identity.
            advertiser = await self.advertisers.get_by_google_subject(subject)
        if advertiser is None:
            raise EmailAlreadyRegisteredError
        return await self._create_session(advertiser)

    async def link_google(self, advertiser_id: uuid.UUID, subject: str, email: str) -> None:
        advertiser = await self.advertisers.get_for_update(advertiser_id)
        if advertiser is None or advertiser.email != email:
            raise GoogleLinkError
        if advertiser.google_subject == subject:
            return
        if advertiser.google_subject is not None:
            raise GoogleLinkError
        advertiser.google_subject = subject
        await self.advertisers.flush()

    async def _create_session(self, advertiser: Advertiser) -> NewSession:
        token = generate_session_token()
        expires_at = datetime.now(UTC) + timedelta(hours=self.settings.session_ttl_hours)
        await self.sessions.add(
            advertiser_id=advertiser.id,
            token_hash=hash_session_token(token),
            expires_at=expires_at,
        )
        return NewSession(
            advertiser=advertiser,
            token=token,
            csrf_token=generate_csrf_token(),
            expires_at=expires_at,
        )

    async def resolve_session(self, token: str) -> AuthContext | None:
        auth_session = await self.sessions.get_by_token_hash(hash_session_token(token))
        if (
            auth_session is None
            or auth_session.revoked_at is not None
            or auth_session.expires_at <= datetime.now(UTC)
        ):
            return None
        advertiser = await self.advertisers.get(auth_session.advertiser_id)
        if advertiser is None:
            return None
        return AuthContext(advertiser=advertiser, session=auth_session)

    async def logout(self, auth_session: Session) -> None:
        await self.sessions.revoke(auth_session, datetime.now(UTC))
