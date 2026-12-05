from fastapi import APIRouter

from app.ads.payment_review_router import router as payment_review_router
from app.ads.public_router import router as public_ads_router
from app.ads.receipt_router import router as receipt_router
from app.ads.router import router as advertiser_ads_router
from app.auth.google_router import router as google_router
from app.auth.profile_router import router as advertiser_profile_router
from app.auth.router import router as auth_router
from app.locations.router import router as locations_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(google_router)
api_router.include_router(advertiser_profile_router)
api_router.include_router(locations_router)
api_router.include_router(advertiser_ads_router)
api_router.include_router(receipt_router)
api_router.include_router(payment_review_router)
api_router.include_router(public_ads_router)
