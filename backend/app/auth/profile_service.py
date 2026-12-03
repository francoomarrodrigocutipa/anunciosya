import uuid
from datetime import UTC, datetime

from app.auth.models import Advertiser
from app.auth.profile_schemas import AdvertiserProfileUpdate
from app.auth.repository import AdvertiserRepository


class ProfileNotFoundError(Exception):
    pass


class ProfileConflictError(Exception):
    pass


class AdvertiserProfileService:
    def __init__(self, advertisers: AdvertiserRepository) -> None:
        self.advertisers = advertisers

    async def get(self, advertiser_id: uuid.UUID) -> Advertiser:
        advertiser = await self.advertisers.get(advertiser_id)
        if advertiser is None:
            raise ProfileNotFoundError
        return advertiser

    async def update(
        self,
        advertiser_id: uuid.UUID,
        payload: AdvertiserProfileUpdate,
    ) -> Advertiser:
        advertiser = await self.advertisers.get_for_update(advertiser_id)
        if advertiser is None:
            raise ProfileNotFoundError
        if advertiser.updated_at != payload.expected_updated_at:
            raise ProfileConflictError

        advertiser.profile_name = payload.profile_name
        advertiser.profile_phone = payload.profile_phone
        advertiser.profile_contact_email = (
            str(payload.profile_contact_email)
            if payload.profile_contact_email is not None
            else None
        )
        advertiser.updated_at = datetime.now(UTC)
        await self.advertisers.flush()
        return advertiser
