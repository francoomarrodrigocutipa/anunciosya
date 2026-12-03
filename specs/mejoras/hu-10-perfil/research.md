# Research: HU-10 Actualización de perfil y datos de contacto

**Date**: 2026-11-25  
**Feature**: [spec.md](spec.md)

## Existing account and profile data

**Decision**: Keep the profile on the existing `Advertiser` entity and add three nullable
account-level fields: `profile_name`, `profile_phone`, and `profile_contact_email`. Keep
`Advertiser.email` as the unique sign-in identity and do not make it editable in HU-10.

**Rationale**:

- `backend/app/auth/models.py` currently stores only account ID, sign-in email, password hash and
  timestamps. It has no personal/business name or general contact fields.
- `Ad` already stores `contact_name`, `contact_phone`, and `contact_email`, but those values belong
  to an individual advertisement and may be exposed by its public detail. Reusing them for a
  general profile would conflate different ownership, lifecycle and visibility rules.
- A separate profile table would add a one-to-one relation without a distinct lifecycle or
  independent access pattern. Profile fields on `Advertiser` are the smallest coherent model.
- Nullable additions support existing accounts that have not completed profile data. Do not
  backfill profile contact email from the sign-in email: the fields have different purposes.
- A dedicated profile response preserves the current `AdvertiserResponse` contract used by
  register, login, and `/auth/me`.

**Alternatives considered**:

- Reuse `Ad.contact_*`: rejected because these are advertisement-specific and public-displayable.
- Copy login email into the profile contact field: rejected because it silently couples a
  credential to a separately editable contact channel.
- Add a separate `advertiser_profiles` table: rejected as unnecessary for one profile per account.
- Allow changing sign-in email in HU-10: rejected; uniqueness, verification, reauthentication and
  session invalidation would broaden the security scope. A future story can define that workflow.

## API resource, authentication, and authorization

**Decision**: Add `GET` and `PUT /api/v1/advertiser/profile`. Both require `AuthDependency`; `PUT`
also requires the existing `CsrfDependency`. Derive the target advertiser exclusively from the
authenticated context and expose no arbitrary advertiser ID in the path or request body.

**Rationale**:

- Existing protected features use FastAPI dependencies, cookie sessions and CSRF validation in
  `backend/app/auth/dependencies.py`.
- The profile is a self-resource, so a fixed route prevents IDOR-shaped access by design.
- Router → service → repository is already the backend pattern.
- `PUT` matches a full edit form and enables cross-field validation over the complete set of contact
  fields.

**Alternatives considered**:

- Add profile fields to `/auth/me`: rejected to avoid changing the current auth response contract or
  mixing credential identity and profile management.
- Put advertiser IDs in profile routes: rejected because identity already comes from the session and
  client-supplied ownership is unnecessary.
- Use `PATCH`: rejected because partial updates complicate the “at least one contact method” rule
  and are not needed by the full profile form.

## Validation, email security, and concurrency

**Decision**: Validate the profile name (trimmed, 1–120 chars), optional phone (7–20 digits after
normalization), and optional profile contact email (valid email, trimmed/lowercased); require at
least one valid contact method. Keep the sign-in email read-only and absent from update input.
Reuse the existing `updated_at` field as the optimistic version token, with row locking and
`expected_updated_at` on `PUT`.

**Rationale**:

- The phone and email rules align with HU-02/HU-08 patterns and avoid divergent contact
  normalization.
- Profile contact email is not a credential or account lookup key, so it does not require global
  uniqueness and must not be used to authenticate, recover accounts, or authorize access.
- `Advertiser.updated_at` already exists; the version token avoids adding another concurrency
  column and prevents stale forms overwriting later profile edits.
- `extra="forbid"` on the request schema rejects attempts to set `email`, `id`, `password_hash`, or
  ownership.

**Alternatives considered**:

- Require phone and email together: rejected as stricter than the user story and existing contact
  convention requiring one reachable channel.
- Make all new columns database `NOT NULL`: rejected because existing accounts have no values and
  migration must remain compatible. Completeness is enforced on valid profile updates.
- Add unique index to profile contact email: rejected because that address is not the login identity
  and duplicate contact channels do not create ambiguous accounts.

## Frontend integration

**Decision**: Place `AdvertiserProfilePage` and profile API/types in the existing
`frontend/src/features/advertiser/` module; add `/anunciante/perfil` beneath the existing private
guard/layout and add “Mi perfil” to `AdvertiserLayout` navigation.

**Rationale**:

- The current private advertiser routes and pages (dashboard, create, edit, “Mis anuncios”) live in
  that feature.
- The existing shared API client already sends session cookies, CSRF headers for unsafe methods,
  and typed API errors.
- Keeping profile editing state in its page avoids changing `SessionContext`, which represents
  authentication and should not become profile-form state.
- Use existing `LoadingState`, form styles, field-error conventions and navigation patterns.

**Alternatives considered**:

- Add profile fields to `SessionContext`: rejected because it couples identity initialization and
  login/logout to mutable profile form state.
- Build a new shared form/component package or add a UI dependency: rejected because HU-10 has one
  consumer and existing styles/controls are sufficient.

## Migration decision

**Decision**: Add one forward migration after `0005` to add nullable columns to `advertisers`.

**Rationale**: The current database has no fields for the name or general profile contacts. The
migration must preserve existing advertiser rows, sign-in email uniqueness and account sessions.
Existing data cannot safely populate a personal/business name or a distinct contact email.

No additional migration is needed for concurrency: `updated_at` is already present. Do not alter
`ads`, add contact synchronization, or create a profile-history table.
