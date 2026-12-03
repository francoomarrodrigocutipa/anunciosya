from datetime import UTC, datetime, timedelta

import pytest

from app.ads.expiration import AdExpiryStatus, expiration_for
from app.ads.models import Ad, AdSource, AdStatus


def ad_expiring_at(expires_at: datetime, status: AdStatus = AdStatus.PUBLIC) -> Ad:
    return Ad(
        source=AdSource.ADVERTISER,
        status=status,
        expires_at=expires_at,
    )


@pytest.mark.parametrize(
    ("remaining", "expected_status", "expected_days"),
    [
        (timedelta(days=15), AdExpiryStatus.ACTIVE, 15),
        (timedelta(days=3, seconds=1), AdExpiryStatus.ACTIVE, 4),
        (timedelta(days=3), AdExpiryStatus.EXPIRING_SOON, 3),
        (timedelta(days=1, seconds=1), AdExpiryStatus.EXPIRING_SOON, 2),
        (timedelta(seconds=1), AdExpiryStatus.EXPIRING_SOON, 1),
        (timedelta(0), AdExpiryStatus.EXPIRED, 0),
        (timedelta(seconds=-1), AdExpiryStatus.EXPIRED, 0),
    ],
)
def test_expiration_boundaries_round_up_without_negative_days(
    remaining: timedelta,
    expected_status: AdExpiryStatus,
    expected_days: int,
) -> None:
    now = datetime(2026, 11, 28, 12, tzinfo=UTC)

    result = expiration_for(ad_expiring_at(now + remaining), now)

    assert result.status == expected_status
    assert result.remaining_days == expected_days


def test_non_public_states_and_unknown_expiration_are_not_applicable() -> None:
    now = datetime(2026, 11, 28, 12, tzinfo=UTC)

    draft = expiration_for(ad_expiring_at(now, AdStatus.DRAFT), now)
    withdrawn = expiration_for(ad_expiring_at(now, AdStatus.WITHDRAWN), now)
    retired = expiration_for(ad_expiring_at(now, AdStatus.RETIRED), now)
    legacy_ad = ad_expiring_at(now)
    legacy_ad.expires_at = None
    legacy = expiration_for(legacy_ad, now)

    assert {draft.status, withdrawn.status, retired.status, legacy.status} == {
        AdExpiryStatus.NOT_APPLICABLE
    }
    assert draft.remaining_days is None
    assert withdrawn.remaining_days is None
    assert retired.remaining_days is None
    assert legacy.remaining_days is None


def test_expiration_rejects_naive_reference_time() -> None:
    aware_expiration = datetime(2026, 12, 1, tzinfo=UTC)

    with pytest.raises(ValueError, match="zona horaria"):
        expiration_for(ad_expiring_at(aware_expiration), datetime(2026, 11, 28))
