import math
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from app.ads.expiration import ADVERTISEMENT_LIFETIME
from app.ads.models import (
    Ad,
    AdCategory,
    AdSource,
    AdStatus,
    PaymentStatus,
    SimulatedPayment,
)
from app.ads.repository import (
    AdminAdRecord,
    AdRepository,
    PrivateAdRecord,
    PublicAdRecord,
)
from app.ads.schemas import AdCreateRequest, AdUpdateRequest, RetireAdRequest
from app.locations.models import Department, Province
from app.locations.repository import LocationRepository


class AdValidationError(Exception):
    def __init__(self, fields: dict[str, list[str]]) -> None:
        super().__init__("El anuncio contiene datos inválidos.")
        self.fields = fields


class PrivateAdNotFoundError(Exception):
    pass


class AdNotEditableError(Exception):
    pass


class AdNotDeletableError(Exception):
    pass


class AdNotWithdrawableError(Exception):
    pass


class AdEditConflictError(Exception):
    pass


class AdNotActivatableError(Exception):
    pass


class AlreadyPublishedError(Exception):
    pass


class PaymentNotFoundError(Exception):
    pass


class PaymentConflictError(Exception):
    pass


class PaymentAlreadyDecidedError(Exception):
    pass


@dataclass(frozen=True)
class PrivateAdPage:
    items: list[PrivateAdRecord]
    page: int
    page_size: int
    total_items: int
    total_pages: int


@dataclass(frozen=True)
class PublicAdPage:
    items: list[PublicAdRecord]
    page: int
    page_size: int
    total_items: int
    total_pages: int


@dataclass(frozen=True)
class PaymentSimulationResult:
    payment: SimulatedPayment
    ad: PrivateAdRecord
    created: bool


@dataclass(frozen=True)
class ActivationResult:
    payment: SimulatedPayment
    ad: PrivateAdRecord


class SearchValidationError(Exception):
    def __init__(self, fields: dict[str, list[str]]) -> None:
        super().__init__("Los filtros de búsqueda no son válidos.")
        self.fields = fields


class PublicAdNotFoundError(Exception):
    pass


class AdminAdNotFoundError(Exception):
    pass


class AdAlreadyRetiredError(Exception):
    pass


@dataclass(frozen=True)
class AdminAdPage:
    items: list[AdminAdRecord]
    page: int
    page_size: int
    total_items: int
    total_pages: int


class AdvertiserAdService:
    def __init__(
        self,
        ads: AdRepository,
        locations: LocationRepository,
    ) -> None:
        self.ads = ads
        self.locations = locations

    async def _validate_location(
        self,
        payload: AdCreateRequest,
    ) -> tuple[Department, Province]:
        department = await self.locations.get_department(payload.department_id)
        if department is None:
            raise AdValidationError(
                {"department_id": ["Selecciona un departamento válido."]}
            )
        province = await self.locations.get_province_for_department(
            payload.province_id,
            payload.department_id,
        )
        if province is None:
            raise AdValidationError(
                {
                    "province_id": [
                        "Selecciona una provincia que pertenezca al departamento."
                    ]
                }
            )
        return department, province

    async def create(
        self,
        advertiser_id: uuid.UUID,
        payload: AdCreateRequest,
    ) -> PrivateAdRecord:
        department, province = await self._validate_location(payload)

        ad = Ad(
            owner_advertiser_id=advertiser_id,
            source=AdSource.ADVERTISER,
            status=AdStatus.DRAFT,
            title=payload.title,
            description=payload.description,
            category=payload.category,
            department_id=payload.department_id,
            province_id=payload.province_id,
            contact_name=payload.contact_name,
            contact_phone=payload.contact_phone,
            contact_email=(
                str(payload.contact_email) if payload.contact_email is not None else None
            ),
        )
        await self.ads.add(ad)
        return PrivateAdRecord(
            ad=ad,
            department_name=department.name,
            province_name=province.name,
            as_of=await self.ads.current_time(),
        )

    async def _locked_activatable_ad(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> Ad:
        ad = await self.ads.get_for_owner_for_update(ad_id, advertiser_id)
        if ad is None:
            raise PrivateAdNotFoundError
        if ad.status == AdStatus.PUBLIC:
            raise AlreadyPublishedError
        if ad.status != AdStatus.DRAFT:
            raise AdNotActivatableError
        return ad

    async def _private_record(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> PrivateAdRecord:
        record = await self.ads.get_for_owner(ad_id, advertiser_id)
        if record is None:
            raise PrivateAdNotFoundError
        return record

    async def begin_payment_simulation(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> PaymentSimulationResult:
        ad = await self._locked_activatable_ad(ad_id, advertiser_id)
        pending = await self.ads.get_pending_payment_for_update(ad.id)
        now = await self.ads.current_time()
        if pending is not None and pending.ad_updated_at == ad.updated_at:
            record = await self._private_record(ad.id, advertiser_id)
            return PaymentSimulationResult(payment=pending, ad=record, created=False)
        if pending is not None:
            pending.status = PaymentStatus.CANCELLED
            pending.decided_at = now
            await self.ads.flush()

        payment = SimulatedPayment(
            ad_id=ad.id,
            advertiser_id=advertiser_id,
            amount=Decimal("5.00"),
            currency="PEN",
            status=PaymentStatus.PENDING,
            ad_updated_at=ad.updated_at,
        )
        await self.ads.add_payment(payment)
        record = await self._private_record(ad.id, advertiser_id)
        return PaymentSimulationResult(payment=payment, ad=record, created=True)

    async def confirm_payment_simulation(
        self,
        ad_id: uuid.UUID,
        payment_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> ActivationResult:
        ad = await self._locked_activatable_ad(ad_id, advertiser_id)
        payment = await self.ads.get_payment_for_update(
            payment_id,
            ad.id,
            advertiser_id,
        )
        if payment is None:
            raise PaymentNotFoundError
        if payment.status != PaymentStatus.PENDING:
            raise PaymentAlreadyDecidedError
        if payment.ad_updated_at != ad.updated_at:
            raise PaymentConflictError

        now = await self.ads.current_time()
        payment.status = PaymentStatus.CONFIRMED
        payment.decided_at = now
        ad.status = AdStatus.PUBLIC
        ad.published_at = now
        ad.expires_at = now + ADVERTISEMENT_LIFETIME
        ad.updated_at = now
        await self.ads.flush()
        record = await self._private_record(ad.id, advertiser_id)
        return ActivationResult(payment=payment, ad=record)

    async def cancel_payment_simulation(
        self,
        ad_id: uuid.UUID,
        payment_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> PaymentSimulationResult:
        ad = await self._locked_activatable_ad(ad_id, advertiser_id)
        payment = await self.ads.get_payment_for_update(
            payment_id,
            ad.id,
            advertiser_id,
        )
        if payment is None:
            raise PaymentNotFoundError
        if payment.status == PaymentStatus.CANCELLED:
            record = await self._private_record(ad.id, advertiser_id)
            return PaymentSimulationResult(payment=payment, ad=record, created=False)
        if payment.status != PaymentStatus.PENDING:
            raise PaymentAlreadyDecidedError

        payment.status = PaymentStatus.CANCELLED
        payment.decided_at = datetime.now(UTC)
        await self.ads.flush()
        record = await self._private_record(ad.id, advertiser_id)
        return PaymentSimulationResult(payment=payment, ad=record, created=False)

    async def update(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
        payload: AdUpdateRequest,
    ) -> PrivateAdRecord:
        ad = await self.ads.get_for_owner_for_update(ad_id, advertiser_id)
        if ad is None:
            raise PrivateAdNotFoundError
        if ad.status not in {AdStatus.DRAFT, AdStatus.PUBLIC}:
            raise AdNotEditableError
        if ad.updated_at != payload.expected_updated_at:
            raise AdEditConflictError

        department, province = await self._validate_location(payload)
        ad.title = payload.title
        ad.description = payload.description
        ad.category = payload.category
        ad.department_id = payload.department_id
        ad.province_id = payload.province_id
        ad.contact_name = payload.contact_name
        ad.contact_phone = payload.contact_phone
        ad.contact_email = (
            str(payload.contact_email) if payload.contact_email is not None else None
        )
        ad.updated_at = datetime.now(UTC)
        await self.ads.flush()

        return PrivateAdRecord(
            ad=ad,
            department_name=department.name,
            province_name=province.name,
            as_of=await self.ads.current_time(),
        )

    async def withdraw(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> PrivateAdRecord:
        ad = await self.ads.get_for_owner_for_update(ad_id, advertiser_id)
        if ad is None:
            raise PrivateAdNotFoundError
        now = await self.ads.current_time()
        if (
            ad.status != AdStatus.PUBLIC
            or (ad.expires_at is not None and ad.expires_at <= now)
        ):
            raise AdNotWithdrawableError

        ad.status = AdStatus.WITHDRAWN
        ad.withdrawn_at = now
        ad.updated_at = now
        await self.ads.flush()
        return await self._private_record(ad.id, advertiser_id)

    async def delete(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> None:
        ad = await self.ads.get_for_owner_for_update(ad_id, advertiser_id)
        if ad is None:
            raise PrivateAdNotFoundError
        if ad.status != AdStatus.DRAFT:
            raise AdNotDeletableError
        await self.ads.delete(ad)

    async def list_for_owner(
        self,
        advertiser_id: uuid.UUID,
        page: int,
        page_size: int,
    ) -> PrivateAdPage:
        items, total_items = await self.ads.list_page_for_owner(
            advertiser_id,
            page,
            page_size,
        )
        return PrivateAdPage(
            items=items,
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=math.ceil(total_items / page_size) if total_items else 0,
        )

    async def get_for_owner(
        self,
        ad_id: uuid.UUID,
        advertiser_id: uuid.UUID,
    ) -> PrivateAdRecord:
        record = await self.ads.get_for_owner(ad_id, advertiser_id)
        if record is None:
            raise PrivateAdNotFoundError
        return record

    async def expiration_summary(self, advertiser_id: uuid.UUID):
        return await self.ads.expiration_summary(advertiser_id)


class PublicAdSearchService:
    def __init__(
        self,
        ads: AdRepository,
        locations: LocationRepository,
    ) -> None:
        self.ads = ads
        self.locations = locations

    async def search(
        self,
        *,
        department_id: uuid.UUID | None,
        province_id: uuid.UUID | None,
        category: AdCategory | None,
        page: int,
        page_size: int,
    ) -> PublicAdPage:
        if province_id is not None and department_id is None:
            raise SearchValidationError(
                {
                    "department_id": [
                        "Selecciona un departamento para filtrar por provincia."
                    ]
                }
            )
        if department_id is not None:
            department = await self.locations.get_department(department_id)
            if department is None:
                raise SearchValidationError(
                    {"department_id": ["Selecciona un departamento válido."]}
                )
        if province_id is not None and department_id is not None:
            province = await self.locations.get_province_for_department(
                province_id,
                department_id,
            )
            if province is None:
                raise SearchValidationError(
                    {
                        "province_id": [
                            "Selecciona una provincia que pertenezca al departamento."
                        ]
                    }
                )

        items, total_items = await self.ads.search_public(
            department_id=department_id,
            province_id=province_id,
            category=category,
            page=page,
            page_size=page_size,
        )
        return PublicAdPage(
            items=items,
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=math.ceil(total_items / page_size) if total_items else 0,
        )

    async def get_detail(self, ad_id: uuid.UUID) -> PublicAdRecord:
        record = await self.ads.get_public_record(ad_id)
        if record is None:
            raise PublicAdNotFoundError
        return record


class AdminAdService:
    def __init__(
        self,
        ads: AdRepository,
        locations: LocationRepository,
    ) -> None:
        self.ads = ads
        self.locations = locations

    async def _validate_location_filters(
        self,
        department_id: uuid.UUID | None,
        province_id: uuid.UUID | None,
    ) -> None:
        if province_id is not None and department_id is None:
            raise SearchValidationError(
                {"department_id": ["Selecciona un departamento para filtrar por provincia."]}
            )
        if department_id is not None:
            department = await self.locations.get_department(department_id)
            if department is None:
                raise SearchValidationError(
                    {"department_id": ["Selecciona un departamento válido."]}
                )
        if province_id is not None and department_id is not None:
            province = await self.locations.get_province_for_department(
                province_id,
                department_id,
            )
            if province is None:
                raise SearchValidationError(
                    {
                        "province_id": [
                            "Selecciona una provincia que pertenezca al departamento."
                        ]
                    }
                )

    async def search(
        self,
        *,
        query_text: str | None,
        ad_status: AdStatus | None,
        source: AdSource | None,
        category: AdCategory | None,
        department_id: uuid.UUID | None,
        province_id: uuid.UUID | None,
        page: int,
        page_size: int,
    ) -> AdminAdPage:
        await self._validate_location_filters(department_id, province_id)
        normalized_query = query_text.strip() if query_text else None
        items, total_items = await self.ads.search_admin(
            query_text=normalized_query or None,
            ad_status=ad_status,
            source=source,
            category=category,
            department_id=department_id,
            province_id=province_id,
            page=page,
            page_size=page_size,
        )
        return AdminAdPage(
            items=items,
            page=page,
            page_size=page_size,
            total_items=total_items,
            total_pages=math.ceil(total_items / page_size) if total_items else 0,
        )

    async def get(self, ad_id: uuid.UUID) -> AdminAdRecord:
        record = await self.ads.get_admin_record(ad_id)
        if record is None:
            raise AdminAdNotFoundError
        return record

    async def retire(
        self,
        ad_id: uuid.UUID,
        administrator_id: uuid.UUID,
        payload: RetireAdRequest,
    ) -> AdminAdRecord:
        ad = await self.ads.get_for_update(ad_id)
        if ad is None:
            raise AdminAdNotFoundError
        if ad.status in {AdStatus.WITHDRAWN, AdStatus.RETIRED}:
            raise AdAlreadyRetiredError

        now = datetime.now(UTC)
        ad.status = AdStatus.RETIRED
        ad.removal_reason = payload.reason
        ad.retired_at = now
        ad.retired_by_administrator_id = administrator_id
        ad.updated_at = now
        await self.ads.flush()
        record = await self.ads.get_admin_record(ad.id)
        if record is None:
            raise AdminAdNotFoundError
        return record
