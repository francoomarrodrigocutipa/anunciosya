# Research: HU-04 Pago simulado y publicación de anuncios

**Date**: 2026-11-27  
**Feature**: [spec.md](spec.md)

## Existing architecture and behavior

**Decision**: Extend the existing `ads` domain and preserve the current REST, session, CSRF,
repository/service and React advertiser patterns.

**Rationale**:

- `backend/app/ads/models.py` already models `DRAFT` and `PUBLIC`, and its visibility constraint
  allows both for advertiser-owned ads.
- `backend/app/ads/service.py` currently creates ads as `PUBLIC`, while HU-04 explicitly requires
  newly created ads to start as drafts.
- `backend/app/ads/repository.py` provides owner-scoped reads and `get_for_owner_for_update`,
  which establishes the existing PostgreSQL row-locking pattern.
- `backend/app/ads/router.py` composes `AuthDependency`, `CsrfDependency`, service calls,
  transaction commit/rollback and the common error envelope.
- Public search and detail in `backend/app/ads/repository.py` already filter by `status=PUBLIC`.
- The React advertiser feature already contains `CreateAdPage`, `MyAdsPage`, `MyAdCard`, shared
  `api.ts`, typed API errors and a private route group.

**Alternatives considered**:

- New payment microservice/provider: rejected because the feature is explicitly a local simulation
  and this would add deployable systems and financial integration outside scope.
- New payment-specific ad status: rejected because payment attempts are separate from publication
  lifecycle; the ad remains `DRAFT` until the single commit that confirms and publishes.

## Simulated operation persistence

**Decision**: Add a `simulated_payments` table with `PENDING`, `CONFIRMED` and `CANCELLED` states;
record a payment attempt at simulation start and complete it on explicit decision.

**Rationale**:

- HU-04 requires both confirmed and cancelled operations to be recorded and linked to the ad.
- A pending operation makes the confirmation/cancel decision addressable, lets abandoned flows
  resume safely, and represents no payment until its terminal state is committed.
- One partial unique index for a pending attempt per ad allows a retried start request to return
  the existing operation rather than multiplying open attempts.
- If the pending attempt refers to an older ad version, a subsequent begin request retires it as
  cancelled and starts a fresh attempt for the current version.
- A second partial unique index for a confirmed operation per ad is a database backstop for the
  one-publication rule.
- Cancelled attempts remain inspectable while their draft exists and do not block a subsequent
  attempt.

**Alternatives considered**:

- Record only terminal decisions: rejected because an explicit pending flow needs stable identity
  across confirm/cancel and retry.
- Store payment state directly on `Ad`: rejected because HU-04 needs multiple cancelled attempts
  while publication has one terminal successful activation.
- Store numeric amount/currency supplied by the browser: rejected; the server fixes S/ 5.00 PEN.

## Atomicity and concurrent requests

**Decision**: Lock the owned advertiser ad first, then the simulated operation, validate its
captured `updated_at`, and commit operation status plus ad status/`published_at` in the same
database transaction.

**Rationale**:

- Existing edit/delete services already lock an owned ad and revalidate state at write time.
- Lock ordering prevents confirmation races and gives a deterministic ordering with edits/deletes.
- Partial unique indexes guarantee at most one pending and one confirmed operation per ad even if
  application-level checks race.
- A failed confirm transaction leaves the operation pending and the ad draft; it cannot create an
  apparent success.

**Alternatives considered**:

- Check only in the UI or with an unlocked pre-read: rejected because concurrent requests could
  publish or record twice.
- Commit payment and publication separately: rejected because it can leave mismatched terminal
  payment and public status.

## Publication timestamp and HU-07

**Decision**: Add nullable `Ad.published_at` and set it once on the HU-04 `DRAFT → PUBLIC`
transition.

**Rationale**:

- HU-07 needs an unambiguous reference for its 15-day validity window.
- A nullable field preserves demo and already-public rows for which HU-04 must not invent a payment
  or historical publication timestamp.
- Current public queries use `status=PUBLIC`; they need no route or visibility contract changes.

**Alternatives considered**:

- Reuse `created_at` or `updated_at`: rejected because neither represents the publication instant.
- Backfill historical timestamps from approximate data: rejected because HU-04 explicitly forbids
  changing existing publication dates or inventing operations.

## HU-02 and release governance

**Decision**: The migration does not rewrite existing ad statuses. New creates become `DRAFT` only
after HU-04 is approved and deployed as a post-Release-1 improvement.

**Rationale**:

- The constitution places payment outside Release 1 and requires approved specification and plan
  for later scope.
- HU-02 currently publishes new ads immediately, whereas the constitution requires initial
  drafts. HU-04 is the explicit approved behavior change for future creations.
- This avoids silently changing Release 1 or retroactively hiding currently public ads.

**Alternatives considered**:

- Convert all existing advertiser ads to drafts during migration: rejected because it breaks the
  explicit no-retroactive-change rule and public availability.
- Include payment in Release 1 by implication: rejected by constitution and feature directory.

## Draft deletion compatibility

**Decision**: The simulated-payment FK cascades when an ad is physically deleted under HU-09.

**Rationale**:

- HU-09 explicitly permits permanent deletion of an advertiser draft.
- HU-04 does not establish long-term financial/audit retention, and simulated records have no
  financial value.
- A confirmed operation cannot be deleted through HU-09 because its ad is already public.

**Alternatives considered**:

- Restrict deleting any draft with a cancelled/pending simulation: rejected because it would
  unexpectedly narrow HU-09.
- Retain detached payment rows: rejected because no orphan-record or retention product requirement
  exists.
