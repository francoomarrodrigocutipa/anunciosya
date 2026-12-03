# Quickstart: HU-09 Eliminación y retiro de anuncios

## Prerequisites

- Backend and frontend local environments configured as described in the repository README.
- PostgreSQL available for integration tests.
- `ANUNCIOSYA_TEST_DATABASE_URL` points to an isolated database whose name ends in `_test`.
- A test advertiser with owned drafts, another advertiser with a draft, an owned public ad, and a
  demo ad.

## Validation scenarios

1. **Confirmed owner deletion**: sign in as the owner, open “Mis anuncios”, start deletion of an
   owned draft, verify the warning and title, confirm, then verify the row disappears and a success
   status is announced.
2. **Cancel**: start deletion and cancel or press Escape; verify no delete request occurs and the
   ad remains in the list.
3. **Ownership and state boundary**: attempt to delete a foreign draft, a public advertiser ad, a
   demo ad, and an unknown ID. Verify uniform unavailable results for foreign/demo/missing, a
   not-deletable conflict for an owned public ad, and unchanged database rows.
4. **Authentication and CSRF**: call the delete operation without a session and without a valid
   CSRF token; verify `401`/`403` and unchanged persistence.
5. **Failure and stale list**: simulate a database failure and an already-deleted ID; verify no
   false success, retain data on transaction failure, and refresh/remove stale list data on
   not-available.
6. **Regression**: verify public ads remain searchable and viewable, draft ads remain private, and
   create/edit/list behavior is unchanged.
7. **Accessibility and responsive UI**: complete confirm and cancel with keyboard, inspect
   focus/accessible dialog semantics, run accessibility checks, and check horizontal overflow on
   desktop, tablet, and mobile.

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

Expected result: authenticated owners can permanently remove only confirmed owned drafts; every
unauthorized, ineligible, or failed operation leaves unrelated or protected ads unchanged; the
private list updates without a manual reload; published and demo ads remain available.

Contract: [DELETE endpoint](contracts/advertiser-ad-delete.openapi.yaml)  
Persistence details: [data model](data-model.md)

## Implementation validation — 2026-11-25

- Baseline: frontend tests, typecheck, build and backend Ruff passed. The first
  backend test/Alembic attempts timed out because local PostgreSQL was stopped;
  after starting the project cluster, both passed without code changes.
- Backend: `uv run pytest -q` — **98 passed**.
- Backend quality: `uv run ruff check .` — **passed**.
- Database: `uv run alembic check` — **no new upgrade operations detected**.
- Frontend: `npm test` — **38 passed** across 5 files.
- Frontend types/build: `npm run typecheck` and `npm run build` — **passed**.
- End-to-end: `npm run test:e2e` — **12 passed** across desktop, mobile and
  tablet, including confirmed deletion, cancellation, keyboard focus, axe and
  horizontal overflow checks.
- Contract review: implementation matches the documented `204`, `401`, `403`,
  `404 ad_not_available`, `409 ad_not_deletable` and rollback-on-`500`
  behavior. No migration or published-ad withdrawal was introduced.
