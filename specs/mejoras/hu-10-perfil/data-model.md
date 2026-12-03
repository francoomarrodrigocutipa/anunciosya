# Data Model: HU-10 Actualización de perfil y datos de contacto

## Advertiser account

The existing `Advertiser` entity represents the authenticated account. HU-10 extends it with
account-level profile attributes while leaving its login identity and credential fields unchanged.

| Field | Required after a successful profile update | Storage/nullability | Validation and meaning |
|---|---:|---|---|
| `id` | Yes | Existing, non-null UUID | Account identity; derived from the authenticated session; immutable |
| `email` | Yes | Existing, non-null, unique | Sign-in email from HU-01; read-only in HU-10; remains normalized and unique |
| `password_hash` | Yes | Existing, non-null | Protected authentication credential; never returned or accepted in profile input |
| `profile_name` | Yes | New, nullable for legacy rows | Personal or commercial display name; trim; 1–120 characters when saved |
| `profile_phone` | No, if contact email is valid | New, nullable | General account contact phone; 7–20 digits; normalize using existing product rule |
| `profile_contact_email` | No, if phone is valid | New, nullable | General account contact email; valid format; trimmed and lowercased; not unique |
| `created_at` | Yes | Existing | Account creation timestamp; immutable in profile flow |
| `updated_at` | Yes | Existing | Updated with profile; returned as the version token for conflict detection |

Existing accounts may have `profile_name`, `profile_phone` and `profile_contact_email` all `NULL`
until they complete their profile. This is a supported legacy/incomplete state for reads, not a
valid state to submit as a completed profile.

## Profile update input

| Field | Required in full update | Validation |
|---|---:|---|
| `profile_name` | Yes | Trimmed string, 1–120 characters |
| `profile_phone` | Yes as a property; nullable value allowed | Normalize if non-empty; 7–20 digits |
| `profile_contact_email` | Yes as a property; nullable value allowed | Valid email if non-empty; trim and lowercase |
| `expected_updated_at` | Yes | Timezone-aware timestamp matching the profile version loaded by the form |

The resulting representation must include at least one non-empty, valid value from
`profile_phone` and `profile_contact_email`. The request does not accept `id`, `advertiser_id`,
`email`, `login_email`, `password_hash`, session data, or account timestamps as editable fields.
Unknown fields are rejected.

## Profile response

The response includes `id`, `login_email` (read-only), nullable profile fields and `updated_at`.
It never includes a password hash, session token, CSRF token or other account's data.

## Advertisement contact separation

`Ad.contact_name`, `Ad.contact_phone` and `Ad.contact_email` continue to describe one individual
advertisement. Updating the account profile:

- does not update any `Ad` row;
- does not change public detail/search results;
- does not publish the profile or profile contact information;
- does not copy profile data to an ad during creation or editing.

An advertiser can intentionally enter the same values in both places, but there is no implicit
relationship or synchronization.

## Relationships and migration

- One `Advertiser` owns one logical profile; the profile is stored on the account row rather than a
  separate table.
- `Session.advertiser_id` continues to reference the same account and is unchanged.
- Existing migration `0001` creates account identity fields; `0006_advertiser_profile` adds the
  three nullable profile columns after current migration `0005`.
- No profile contact email uniqueness constraint is added. The existing unique constraint on
  `Advertiser.email` remains unchanged.
- No `ads` columns or constraints change.

## Update behavior

Profile updates are atomic. The repository locks the authenticated account row, the service compares
the submitted `expected_updated_at`, validates the full profile and assigns only profile fields.
Stale updates fail with a conflict and leave the persisted row unchanged. Existing `updated_at`
provides the version; no extra version field is required.
