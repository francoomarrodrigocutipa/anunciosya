# Quickstart Validation: HU-08 Edición de anuncios

## Prerequisites

- Node.js 22+, npm, Python 3.12+, `uv` and local PostgreSQL.
- `backend/.env` configured for development and a test database whose name ends in `_test`.
- Dependencies installed with `npm run setup`.
- A test advertiser owning at least one `ADVERTISER/DRAFT`. The product creation flow continues to
  create `PUBLIC`, so the draft must come from a test fixture rather than normal creation.

## Start the application

From the repository root:

```powershell
npm run dev
```

Open `http://127.0.0.1:5173` and sign in as the advertiser that owns the draft.

## End-to-end validation scenarios

### 1. Successful edit

1. Open “Mis anuncios”.
2. Verify that a draft card shows “Editar” and a public card does not.
3. Open the draft and confirm that all fields are preloaded.
4. Change title, description, category, location and one contact value.
5. Save.

Expected:

- the app returns to “Mis anuncios” with a success message;
- the same ad displays the new data;
- its status remains “Borrador”;
- its ID, owner and source do not change;
- it does not appear in public search.

### 2. Validation and retained input

1. Reopen the draft.
2. leave both contact methods empty or choose an incompatible location;
3. submit.

Expected: the form identifies the affected fields, retains the other entered values and does not
change the stored ad.

### 3. Ownership and state

Attempt the update with:

- no session;
- another advertiser's session;
- an owned public ad ID;
- a nonexistent ID.

Expected responses follow the
[update contract](contracts/advertiser-ad-update.openapi.yaml): `401`, uniform `404`, `409`, and
uniform `404`, respectively. No record changes.

### 4. Concurrent edit

1. Open the same draft in two browser tabs.
2. Save a change in the first tab.
3. Save a different change from the second tab without reloading.

Expected: the second save reports `edit_conflict`, preserves the first save and asks the user to
reload.

### 5. Cancel

Change one or more fields and select “Cancelar”.

Expected: the app returns to “Mis anuncios” without an update request and the persisted values stay
unchanged.

## Automated validation

Backend:

```powershell
cd backend
uv run ruff check .
uv run alembic check
uv run pytest -q
```

Expected: lint and all unit/integration/contract tests pass; Alembic reports no pending schema
operations.

Frontend:

```powershell
cd frontend
npm run typecheck
npm test
npm run build
npm run test:e2e
```

Expected: typecheck, unit tests, production build and Playwright flows pass in desktop and mobile
projects, including accessibility and horizontal-overflow checks.

## Regression checks

Confirm that:

- creating an ad still publishes it immediately as specified by implemented HU-02;
- public ads still appear in search and detail;
- drafts remain absent from public search and detail;
- registration, login, logout and private route guards are unchanged;
- no Edit action is introduced for public or demo ads.

## Execution record

### Baseline before HU-08

- Backend: Ruff passed, Alembic reported no pending operations and 62 pytest tests passed after
  starting the approved local PostgreSQL cluster.
- Frontend: typecheck passed, 23 Vitest tests passed and the production build completed.
- The first backend attempt could not connect because PostgreSQL was stopped; no product failure
  was found, and the same checks passed after starting it with the project script.

### HU-08 final validation

- Backend: `uv run ruff check .` passed; `uv run alembic check` reported no new upgrade operations;
  `uv run pytest -q` passed **92 tests**.
- Frontend: `npm run typecheck` passed; `npm test` passed **32 tests**; `npm run build` completed.
- End-to-end: the complete suite passed **9 tests** across desktop, mobile and tablet, including
  keyboard activation of login, navigation, edit, cancel and save controls plus axe and
  horizontal-overflow checks.
- The isolated HU-08 fixture ran twice against `anunciosya_test` without duplication.
- No migration, new dependency, public-ad edit flow or change to immediate creation/publication was
  introduced.
- Contract review: the implemented method, path, session/CSRF requirements, request fields,
  immutable-field rejection, success representation and `401`/`403`/`404`/`409`/`422`/`500`
  responses match `contracts/advertiser-ad-update.openapi.yaml`; no unresolved deviation remains.
