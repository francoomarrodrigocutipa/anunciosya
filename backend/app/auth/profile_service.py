import uuid
from datetime import UTC, datetime

from app.auth.models import Advertiser, AdvertiserContact
from app.auth.profile_schemas import AdvertiserProfileNameUpdate, AdvertiserProfileUpdate
from app.auth.repository import AdvertiserRepository


class ProfileNotFoundError(Exception):
    pass


class ProfileConflictError(Exception):
    pass


class ContactNotFoundError(Exception):
    pass


CONTACT_FIELDS = {
    "phone": "profile_phone",
    "email": "profile_contact_email",
}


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
        payload: AdvertiserProfileNameUpdate,
    ) -> Advertiser:
        advertiser = await self._get_locked(advertiser_id)
        if advertiser.updated_at != payload.expected_updated_at:
            raise ProfileConflictError

        if isinstance(payload, AdvertiserProfileUpdate):
            await self._update_primary_contacts(advertiser, payload)
        advertiser.profile_name = payload.profile_name
        advertiser.updated_at = datetime.now(UTC)
        await self.advertisers.flush()
        return advertiser

    async def _get_locked(self, advertiser_id: uuid.UUID) -> Advertiser:
        advertiser = await self.advertisers.get_for_update(advertiser_id)
        if advertiser is None:
            raise ProfileNotFoundError
        return advertiser

    async def _update_primary_contacts(
        self, advertiser: Advertiser, payload: AdvertiserProfileUpdate
    ) -> None:
        contacts = await self.advertisers.list_contacts(advertiser.id)
        for channel, field in CONTACT_FIELDS.items():
            previous = getattr(advertiser, field)
            value = getattr(payload, field)
            if previous is not None and previous != value:
                # Legacy profile edits only replace standalone contacts.
                old_single = next(
                    (
                        entry
                        for entry in contacts
                        if getattr(entry, channel) == previous and not (entry.phone and entry.email)
                    ),
                    None,
                )
                if old_single is not None:
                    await self.advertisers.delete_contact(old_single)
            if value is not None and not any(
                getattr(entry, channel) == value for entry in contacts
            ):
                self.advertisers.add_contact(
                    advertiser.id,
                    phone=value if channel == "phone" else None,
                    email=value if channel == "email" else None,
                )
            setattr(advertiser, field, value)

    async def add_contact(
        self, advertiser_id: uuid.UUID, *, phone: str | None, email: str | None
    ) -> tuple[Advertiser, AdvertiserContact]:
        advertiser = await self._get_locked(advertiser_id)
        contacts = await self.advertisers.list_contacts(advertiser.id)
        existing = next(
            (entry for entry in contacts if entry.phone == phone and entry.email == email), None
        )
        if existing is not None:
            return advertiser, existing
        contact = self.advertisers.add_contact(advertiser.id, phone=phone, email=email)
        for channel, field in CONTACT_FIELDS.items():
            value = getattr(contact, channel)
            if value is not None and getattr(advertiser, field) is None:
                setattr(advertiser, field, value)
                advertiser.updated_at = datetime.now(UTC)
        await self.advertisers.flush()
        return advertiser, contact

    async def delete_contact(self, advertiser_id: uuid.UUID, contact_id: uuid.UUID) -> Advertiser:
        advertiser = await self._get_locked(advertiser_id)
        contacts = await self.advertisers.list_contacts(advertiser.id)
        contact = next((entry for entry in contacts if entry.id == contact_id), None)
        if contact is None:
            raise ContactNotFoundError
        for channel, field in CONTACT_FIELDS.items():
            value = getattr(contact, channel)
            if value is None or getattr(advertiser, field) != value:
                continue
            remaining_values = [
                getattr(entry, channel)
                for entry in contacts
                if entry.id != contact_id and getattr(entry, channel) is not None
            ]
            if value not in remaining_values:
                setattr(advertiser, field, next(iter(remaining_values), None))
                advertiser.updated_at = datetime.now(UTC)
        await self.advertisers.delete_contact(contact)
        await self.advertisers.flush()
        return advertiser
