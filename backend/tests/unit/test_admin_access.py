from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from app.auth.admin_cli import change_role, main
from app.auth.dependencies import require_admin_context
from app.auth.models import AccountRole, Advertiser, Session
from app.auth.service import AuthContext


def auth_context(role: AccountRole) -> AuthContext:
    return AuthContext(
        advertiser=Advertiser(
            email=f"{role.value.lower()}@example.com",
            password_hash="not-used",
            role=role,
        ),
        session=Session(
            advertiser_id="85b4b4a3-486e-4ed0-aad2-e70a241d5706",
            token_hash="x" * 64,
            expires_at="2027-01-01T00:00:00Z",
        ),
    )


async def test_admin_dependency_accepts_admin_and_rejects_advertiser() -> None:
    admin = auth_context(AccountRole.ADMIN)
    assert await require_admin_context(admin) is admin

    with pytest.raises(HTTPException) as exc_info:
        await require_admin_context(auth_context(AccountRole.ADVERTISER))
    assert exc_info.value.status_code == 403


async def test_cli_role_change_rejects_non_local_environment(monkeypatch) -> None:
    settings = type("SettingsStub", (), {"environment": "production"})()
    monkeypatch.setattr("app.auth.admin_cli.get_settings", lambda: settings)
    session_factory = AsyncMock()
    monkeypatch.setattr("app.auth.admin_cli.SessionFactory", session_factory)

    with pytest.raises(RuntimeError, match="environment=local"):
        await change_role("admin@example.com", AccountRole.ADMIN)
    session_factory.assert_not_called()


async def test_cli_role_change_fails_without_creating_missing_account(
    monkeypatch,
) -> None:
    settings = SimpleNamespace(environment="local")
    session = AsyncMock()

    class SessionContext:
        async def __aenter__(self):
            return session

        async def __aexit__(self, *_args):
            return False

    repository = AsyncMock()
    repository.get_by_email.return_value = None
    monkeypatch.setattr("app.auth.admin_cli.get_settings", lambda: settings)
    monkeypatch.setattr("app.auth.admin_cli.SessionFactory", SessionContext)
    monkeypatch.setattr(
        "app.auth.admin_cli.AdvertiserRepository",
        lambda _session: repository,
    )

    changed = await change_role("missing@example.com", AccountRole.ADMIN)

    assert changed is False
    session.commit.assert_not_awaited()


def test_cli_requires_interactive_confirmation(monkeypatch) -> None:
    monkeypatch.setattr(
        "app.auth.admin_cli.parse_args",
        lambda: SimpleNamespace(
            action="promote",
            email="admin@example.com",
            yes=False,
        ),
    )
    monkeypatch.setattr("builtins.input", lambda _message: "no")
    run = AsyncMock()
    monkeypatch.setattr("app.auth.admin_cli.asyncio.run", run)

    assert main() == 1
    run.assert_not_called()
