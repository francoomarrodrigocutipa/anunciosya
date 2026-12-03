# Quickstart: HU-04 Pago simulado y publicación de anuncios

## Prerequisites

- Backend and frontend local environments configured as described in the repository README.
- PostgreSQL available for integration and end-to-end tests.
- `ANUNCIOSYA_TEST_DATABASE_URL` points to an isolated database whose name ends in `_test`.
- HU-04 specification and plan approved as a post-Release-1 improvement before implementation.
- Existing migration chain through `0006_advertiser_profile`.

## Validation scenarios

1. **New draft**: authenticate, create a valid ad and verify it appears as `DRAFT` in “Mis
   anuncios”; search and public detail do not reveal it.
2. **Simulation disclosure**: open activation for the owned draft and verify the title, fixed
   S/ 5.00 amount, prominent no-real-charge notice, and distinct confirm/cancel actions.
3. **Confirm and publish**: confirm once; verify a single `CONFIRMED` simulation, `PEN` amount
   S/ 5.00, `PUBLIC` status and one `published_at`; find the ad through public search and detail.
4. **Cancel and retry**: cancel an attempt; verify a `CANCELLED` operation, unchanged `DRAFT`
   status and no public result; start a new attempt.
5. **Ownership**: attempt begin/confirm/cancel as a second advertiser, anonymously and with
   expired/revoked sessions; verify no mutation and uniform unavailability for non-owned ads.
6. **Duplicate protection**: repeat begin and verify the same pending operation; send duplicate and
   concurrent confirms; verify no more than one confirmed operation or publication timestamp.
7. **Stale and invalid state**: edit/delete the ad after begin or publish it through another
   request; confirm must fail without partial writes.
8. **Atomic failure**: simulate a persistence/commit failure; verify the operation remains pending,
   the ad remains a draft and the UI presents no false success.
9. **Historical compatibility**: migrate existing public advertiser and demo ads; verify their
   status and visibility do not change and no payment record is generated.
10. **HU-07 handoff**: verify a newly activated ad receives one timezone-aware `published_at`;
    verify no expiry or automatic removal occurs in HU-04.
11. **Responsive/accessibility/regression**: use keyboard and axe, check no horizontal overflow on
    desktop/tablet/mobile, and rerun auth, HU-08 edit, HU-09 delete, public search and detail.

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

For schema verification, apply migration `0007` from both an empty database and the current
`0006` head. Confirm downgrade behavior is documented and that existing public ads, sessions,
advertisers and ad contact values remain unchanged.

Expected result: new ads remain private drafts until the authenticated owner confirms one explicit
S/ 5.00 demonstration; confirmation records one operation and publishes atomically. No real money
is moved, and HU-07 alone will define 15-day expiration.

Contract: [simulated payment API](contracts/advertiser-payment-simulation.openapi.yaml)  
Data model: [payment and publication state](data-model.md)

## Implementation validation — 2026-11-27

- Baseline frontend: 48 tests passed before implementation.
- Baseline backend: 70 unit tests passed; integration tests initially could not connect because
  local PostgreSQL was stopped. PostgreSQL was started before implementation validation.
- `uv run pytest -q`: 133 passed, including migration from `0006`, atomic rollback, ownership,
  cancellation, stale-version handling, cascade deletion and concurrent confirmation.
- `uv run ruff check .`: passed.
- `uv run alembic check`: passed with no pending schema operations.
- `npm test -- --run`: 51 passed.
- `npm run typecheck`: passed.
- `npm run build`: passed.
- `npm run test:e2e`: 21 passed across desktop, mobile and tablet, including keyboard/axe/overflow
  checks, draft creation, simulation disclosure, confirmation, cancellation, duplicate publication
  rejection and isolation from another advertiser.

Migration `0007` was exercised from an empty database and from `0006`; historical public ads keep
their status, retain nullable `published_at`, and receive no simulated payment rows.
