# Quickstart: HU-10 Actualización de perfil y datos de contacto

## Prerequisites

- Backend and frontend local environments configured as described in the repository README.
- PostgreSQL available for integration and end-to-end tests.
- `ANUNCIOSYA_TEST_DATABASE_URL` points to an isolated database whose name ends in `_test`.
- Existing advertiser accounts and the current migration chain through `0005`.

## Validation scenarios

1. **Authenticated read**: sign in and open “Mi perfil”; verify the response and screen show the
   current name, general phone/contact email and read-only sign-in email.
2. **Profile update**: change the name and one valid contact method, save, reload, and verify values
   persist only for that account.
3. **Validation**: submit a blank name, invalid phone/email, and no contact method; verify actionable
   field errors and unchanged persisted data.
4. **Authorization and CSRF**: attempt profile read/update without a session and update without a
   valid CSRF token; verify `401`/`403` and unchanged data.
5. **Identity isolation**: authenticate as advertiser A and verify no route or request field allows
   reading or updating advertiser B's profile.
6. **Credential boundary**: attempt to include login email, account ID, password, or ownership in
   the update request; verify the fields are rejected or ignored according to the contract and
   persisted credentials remain unchanged. The agreed contract rejects extra fields with `422`.
7. **Conflict and failure**: save a stale `updated_at` and simulate a persistence error; verify
   `409 profile_conflict` or `500`, with no partial update or false success.
8. **Contact separation**: update the profile and verify existing ads retain their previously
   selected contact data and public details do not show profile fields.
9. **Migration compatibility**: upgrade an existing database and a database from empty; verify
   existing advertisers remain readable with null profile fields, then complete one profile.
10. **Accessibility and regression**: use keyboard navigation and inspect axe/overflow on desktop,
    tablet and mobile; rerun authentication, ad create/edit/delete, public search and detail tests.

## Suggested checks

From `backend/`:

```powershell
uv run pytest
uv run ruff check .
uv run alembic check
```

From `frontend/`:

```powershell
npm run typecheck
npm test
npm run build
npm run test:e2e
```

For schema verification, test the new migration both from an empty database and from the current
head. Confirm the migration does not modify `advertisers.email`, `password_hash`, sessions, or any
`ads` contact column.

Expected result: an authenticated advertiser can maintain their own profile, while sign-in identity
and advertisement-specific contacts remain unchanged and private boundaries continue to hold.

## Execution record — 2026-11-25

Baseline before implementation:

- Backend authentication/persistence: 8 passed.
- Frontend authentication: 7 passed.
- Alembic: no pending schema operations.

Final gate:

- `uv run pytest -q`: 123 passed.
- `uv run ruff check .`: passed.
- `uv run alembic check`: passed, no schema drift.
- Migration `0006`: upgrade from `0005`, downgrade to `0005`, upgrade from an empty database and
  preservation of a legacy account verified.
- `npm test`: 48 passed.
- `npm run typecheck`: passed.
- `npm run build`: passed.
- `npm run test:e2e`: 18 passed across desktop, mobile and tablet, including HU-01, HU-08, HU-09,
  public visitor flows and HU-10.

Contract: [profile API](contracts/advertiser-profile.openapi.yaml)  
Data model: [profile/account fields](data-model.md)
