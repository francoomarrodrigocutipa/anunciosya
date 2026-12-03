import enum
import math
from dataclasses import dataclass
from datetime import datetime, timedelta

from app.ads.models import Ad, AdSource, AdStatus

ADVERTISEMENT_LIFETIME = timedelta(days=15)
EXPIRING_SOON_WINDOW = timedelta(days=3)


class AdExpiryStatus(enum.StrEnum):
    NOT_APPLICABLE = "NOT_APPLICABLE"
    ACTIVE = "ACTIVE"
    EXPIRING_SOON = "EXPIRING_SOON"
    EXPIRED = "EXPIRED"


@dataclass(frozen=True)
class ExpirationInfo:
    status: AdExpiryStatus
    remaining_days: int | None


def expiration_for(ad: Ad, as_of: datetime) -> ExpirationInfo:
    if (
        ad.source != AdSource.ADVERTISER
        or ad.status in {AdStatus.DRAFT, AdStatus.WITHDRAWN, AdStatus.RETIRED}
        or ad.expires_at is None
    ):
        return ExpirationInfo(AdExpiryStatus.NOT_APPLICABLE, None)
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("El instante de referencia debe incluir zona horaria.")

    remaining = ad.expires_at - as_of
    if remaining <= timedelta(0):
        return ExpirationInfo(AdExpiryStatus.EXPIRED, 0)

    status = (
        AdExpiryStatus.EXPIRING_SOON
        if remaining <= EXPIRING_SOON_WINDOW
        else AdExpiryStatus.ACTIVE
    )
    return ExpirationInfo(
        status,
        math.ceil(remaining.total_seconds() / timedelta(days=1).total_seconds()),
    )
