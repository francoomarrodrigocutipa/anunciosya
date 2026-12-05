# Research: HU-09 Eliminación y retiro de anuncios

**Date**: 2026-11-25  
**Feature**: [spec.md](spec.md)

## Existing persistence and deletion behavior

**Decision**: Physically delete only the selected `Ad` row after a server-side owner/source
predicate and a locked-state check. Do not add soft-delete state, audit table, history, or schema
columns for this story.

**Rationale**:

- `backend/app/ads/models.py` defines `Ad` with a UUID primary key and scalar fields; it declares no
  ORM relationships or dependent ad-owned rows.
- The database migrations define no foreign key from another table to `ads.id`.
- The ad foreign keys point outward: owner uses `ON DELETE CASCADE`, while department and
  department/province references use `ON DELETE RESTRICT`. Deleting an `Ad` does not delete its
  advertiser or location records; the restrictive catalog references only prevent deleting a
  referenced location.
- HU-09 explicitly defines deletion of drafts as permanent and requires no restoration. An
  archive/soft-delete would add a state and alter public/listing rules without user value in the
  current scope.

**Alternatives considered**:

- Soft deletion or a new `DELETED` status: rejected because it requires schema and visibility-rule
  changes and is not needed for permanent draft deletion.
- Cascading deletion of related records: rejected; no ad-owned dependent records exist, and
  advertiser/catalog records must remain.
- Reusing advertiser deletion cascade: rejected; account deletion is outside scope and must not be
  triggered by ad deletion.

## API, authorization, and transaction

**Decision**: Add `DELETE /api/v1/advertiser/ads/{ad_id}` to the existing advertiser ads router.
Require the existing advertiser session and CSRF dependencies. The service requests an `Ad` row
filtered by `id`, authenticated `owner_advertiser_id`, and `source=ADVERTISER`, with `FOR UPDATE`;
it then checks `status == DRAFT`, deletes that same row, and the router commits the transaction.
Success returns `204 No Content`.

**Rationale**:

- This matches the existing `POST`, `GET`, and `PUT` routes under `/api/v1/advertiser/ads`, the
  shared `AuthDependency`/`CsrfDependency`, and the router → service → repository split.
- Filtering by authenticated owner and advertiser source makes missing, foreign-owned, and demo
  records indistinguishable (`404 ad_not_available`) without loading their content for the
  response.
- Reusing `AdRepository.get_for_owner_for_update()` (added by HU-08) serializes a delete against a
  concurrent edit or state transition. Recheck `DRAFT` while holding the row lock; a currently
  owned but published ad is rejected as `409 ad_not_deletable`.
- The one-row transaction ensures a failed delete leaves the row intact. No `expected_updated_at`
  is needed: deletion is authorized against the current locked record rather than applying stale
  form fields.

**Alternatives considered**:

- `DELETE` returning a response body: rejected in favor of `204`, the conventional result for a
  completed deletion with no representation to return.
- `404` for an owned public ad: rejected because the owner may see their own item in “Mis
  anuncios”; `409 ad_not_deletable` gives an actionable state-specific conflict. Foreign, demo,
  and missing remain uniform.
- Unlocked read followed by delete: rejected because the state could change after checking.
- Client-supplied owner/status/version: rejected; identity is server-derived and state is checked
  from the locked database row.

## Frontend confirmation and list update

**Decision**: Add an “Eliminar” action to `MyAdCard` only when status is `DRAFT`, using a callback
to `MyAdsPage`. Keep selected-ad and pending state in `MyAdsPage`; show one accessible confirmation
dialog that names the title and warns that the action is permanent. Cancel, Escape, or closing the
dialog performs no write. Only the explicit confirmation action calls the delete API.

**Rationale**:

- The card is the existing single-item presentation and already limits “Editar” to drafts.
- `MyAdsPage` owns the fetched list and existing success/error/loading states, so it can remove the
  deleted item immediately without adding a separate list state owner.
- A native `<dialog>` (or a focused project-local semantic dialog if browser/test constraints
  require it) avoids a new dependency and provides modal/focus semantics. The implementation must
  label it, move focus into it, restore focus to the trigger when canceled, and ensure Escape means
  cancel.
- On `204`, remove the item from the current list and show a status success message. If it was the
  last visible item, use the existing empty state. If a future paginated view is added, refetch or
  move to the last valid page; current “Mis anuncios” renders the first list page without visible
  pagination controls.
- On generic failure, retain both the row and confirmation state, show an actionable error, and
  allow retry/cancel. On `404` (already deleted or no longer available), remove/refetch the stale
  list entry and show an informational non-success message; do not imply this request performed the
  deletion.

**Alternatives considered**:

- Browser `window.confirm`: rejected because it cannot be styled/controlled consistently or
  provide the project’s accessible inline error treatment.
- Delete action in every status: rejected; published removal is explicitly future Release 2.
- Navigate away and reload after deletion: rejected because the list can be updated in-place and
  should reflect the operation without manual refresh.

## Test approach

**Decision**: Verify service/repository behavior through PostgreSQL integration tests, endpoint
authentication and CSRF, React unit tests for action/dialog/list/error states, and a focused
Playwright flow across configured desktop/mobile/tablet projects.

**Rationale**: The constitution requires authorization-boundary tests, database-backed persistence
verification, keyboard access, and responsive coverage.

**Alternatives considered**: Unit-only tests are insufficient for foreign keys, transaction
rollback, ownership predicates, and actual list refresh behavior.

## Scope conflict and release boundary

**Decision**: Do not reconcile the constitution’s draft-on-create rule with HU-02’s implemented
immediate publication as part of HU-09. Target only pre-existing/test drafts. Keep all published
ads visible and non-deletable/non-retirable in this feature.

**Rationale**: HU-09’s explicit scope reserves removal of published ads for an approved Release 2
specification. The conflict is documented in the HU-08 specification and must not be broadened
incidentally.

**Alternatives considered**: Change creation behavior or implement published withdrawal during
deletion: rejected as unrelated scope and a release-boundary violation.
