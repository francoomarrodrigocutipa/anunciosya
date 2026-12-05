from fastapi import APIRouter, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

from app.auth.dependencies import require_advertiser, require_auth_context, require_csrf
from app.auth.google import (
    ATTEMPT_TTL_SECONDS,
    GoogleAction,
    GoogleAttempt,
    GoogleIdentityError,
    GoogleOAuth,
)
from app.auth.router import AppSettings, DatabaseSession, set_auth_cookies
from app.auth.service import AuthService, EmailAlreadyRegisteredError, GoogleLinkError

router = APIRouter(prefix="/auth/google", tags=["auth"])

RETURN_PATHS = {
    "login": "/iniciar-sesion",
    "register": "/registro",
    "link": "/anunciante/perfil",
}
PRIVATE_HEADERS = {"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"}


class GoogleStartRequest(BaseModel):
    action: GoogleAction


def attempt_cookie_name(secure: bool) -> str:
    return "__Host-anunciosya_google" if secure else "anunciosya_google"


@router.get("/status")
async def google_status(settings: AppSettings) -> dict[str, bool]:
    return {"enabled": GoogleOAuth(settings).enabled}


@router.post("/start")
async def start_google(
    payload: GoogleStartRequest,
    request: Request,
    response: Response,
    session: DatabaseSession,
    settings: AppSettings,
) -> dict[str, str]:
    google = GoogleOAuth(settings)
    if not google.enabled:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE, "El acceso con Google no está disponible."
        )
    if request.headers.get("origin") != google.frontend_origin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Origen no autorizado.")

    session_hash = None
    if payload.action == "link":
        require_csrf(request)
        auth = await require_auth_context(request, session, settings)
        await require_advertiser(auth, settings)
        session_hash = auth.session.token_hash

    attempt = GoogleAttempt.create(payload.action, session_hash)
    response.headers.update(PRIVATE_HEADERS)
    response.set_cookie(
        attempt_cookie_name(settings.session_cookie_secure),
        google.sign_attempt(attempt),
        max_age=ATTEMPT_TTL_SECONDS,
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
    )
    return {"authorization_url": google.authorization_url(attempt)}


@router.get("/callback", include_in_schema=False)
async def google_callback(
    request: Request,
    session: DatabaseSession,
    settings: AppSettings,
    state: str = "",
    code: str | None = None,
    error: str | None = None,
) -> RedirectResponse:
    google = GoogleOAuth(settings)
    if not google.enabled:
        raise HTTPException(status.HTTP_404_NOT_FOUND)

    secure = settings.session_cookie_secure
    cookie_name = attempt_cookie_name(secure)
    attempt = google.read_attempt(request.cookies.get(cookie_name, ""), state)
    if attempt is None:
        return RedirectResponse(
            f"{google.frontend_origin}/iniciar-sesion?google=invalid",
            status_code=status.HTTP_303_SEE_OTHER,
            headers=PRIVATE_HEADERS,
        )

    failure = f"{google.frontend_origin}{RETURN_PATHS[attempt.action]}?google="
    response = RedirectResponse(
        f"{failure}failed",
        status_code=status.HTTP_303_SEE_OTHER,
        headers=PRIVATE_HEADERS,
    )
    response.delete_cookie(cookie_name, secure=secure, httponly=True, samesite="lax")
    if error == "access_denied":
        response.headers["Location"] = f"{failure}cancelled"
        return response
    if error or not code:
        return response

    service = AuthService(session, settings)
    try:
        identity = await google.exchange(code, attempt)
        if attempt.action == "link":
            auth = await require_auth_context(request, session, settings)
            await require_advertiser(auth, settings)
            if auth.session.token_hash != attempt.session_hash:
                raise HTTPException(status.HTTP_401_UNAUTHORIZED)
            await service.link_google(auth.advertiser.id, identity.subject, identity.email)
            await session.commit()
            response.headers["Location"] = f"{failure}linked"
        else:
            signed_in = await service.login_with_google(identity.subject, identity.email)
            await session.commit()
            set_auth_cookies(response, signed_in.token, signed_in.csrf_token, settings)
            destination = (
                "/revision/pagos"
                if signed_in.advertiser.id in settings.payment_reviewer_ids
                else "/anunciante/panel"
            )
            response.headers["Location"] = f"{google.frontend_origin}{destination}"
    except GoogleIdentityError:
        pass
    except HTTPException:
        response.headers["Location"] = f"{failure}session_changed"
    except EmailAlreadyRegisteredError:
        await session.rollback()
        response.headers["Location"] = f"{failure}existing_account"
    except (GoogleLinkError, IntegrityError):
        await session.rollback()
        response.headers["Location"] = f"{failure}link_conflict"
    return response
