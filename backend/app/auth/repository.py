import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import Advertiser, Session


class AdvertiserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(self, email: str, password_hash: str) -> Advertiser:
        advertiser = Advertiser(email=email.strip().lower(), password_hash=password_hash)
        self.session.add(advertiser)
        await self.session.flush()
        return advertiser

    async def get(self, advertiser_id: uuid.UUID) -> Advertiser | None:
        return await self.session.get(Advertiser, advertiser_id)

    async def get_for_update(self, advertiser_id: uuid.UUID) -> Advertiser | None:
        result = await self.session.execute(
            select(Advertiser)
            .where(Advertiser.id == advertiser_id)
            .with_for_update(of=Advertiser)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Advertiser | None:
        result = await self.session.execute(
            select(Advertiser).where(Advertiser.email == email.strip().lower())
        )
        return result.scalar_one_or_none()

    async def flush(self) -> None:
        await self.session.flush()


class SessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def add(
        self,
        advertiser_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> Session:
        auth_session = Session(
            advertiser_id=advertiser_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.session.add(auth_session)
        await self.session.flush()
        return auth_session

    async def get_by_token_hash(self, token_hash: str) -> Session | None:
        result = await self.session.execute(
            select(Session).where(Session.token_hash == token_hash)
        )
        return result.scalar_one_or_none()

    async def revoke(self, auth_session: Session, revoked_at: datetime) -> None:
        auth_session.revoked_at = revoked_at
        await self.session.flush()
