# Data Model: HU-04 Pago simulado y publicación de anuncios

## Advertiser ad

The existing `Ad` remains the source for ownership, public visibility and advertisement content.
HU-04 adds one nullable publication timestamp.

| Field | Requirement | Meaning |
|---|---|---|
| `id` | Existing, required UUID | Ad identity |
| `owner_advertiser_id` | Existing, required for advertiser ads | Owner resolved from authenticated session |
| `source` | Existing | `ADVERTISER` is eligible; `DEMO` is not |
| `status` | Existing | New ads start `DRAFT`; successful simulation changes to `PUBLIC` |
| `updated_at` | Existing | Captured when a simulation starts and compared on confirmation |
| `published_at` | New, nullable timestamp with timezone | Set once on successful HU-04 publication; left null for drafts and historical rows |

Existing category/content/contact/location constraints and the `DRAFT`/`PUBLIC` visibility
constraint remain unchanged. Public search and detail continue to require `status=PUBLIC`.

## Simulated payment operation

One row represents one simulation attempt for one advertiser-owned ad. It is not a financial
transaction, receipt or payment-provider record.

| Field | Required | Rule |
|---|---:|---|
| `id` | Yes | Server-generated UUID identifying the attempt |
| `ad_id` | Yes | FK to `ads.id`; `ON DELETE CASCADE` when HU-09 deletes a draft |
| `advertiser_id` | Yes | FK to `advertisers.id`; must equal the ad owner |
| `amount` | Yes | Fixed decimal `5.00`; DB check rejects another amount |
| `currency` | Yes | Fixed `PEN`; DB check rejects another currency |
| `status` | Yes | `PENDING`, `CONFIRMED` or `CANCELLED` |
| `ad_updated_at` | Yes | Timezone-aware version of the ad accepted at simulation start |
| `created_at` | Yes | Server-generated start timestamp |
| `decided_at` | No while pending | Server-generated terminal decision time |

Recommended PostgreSQL representations are `NUMERIC(5,2)` for amount, `CHAR(3)` for currency,
`VARCHAR(16)` with a named check for status, and timezone-aware timestamps for all times.

### Integrity and indexing

- Foreign keys protect the ad and advertiser relationships.
- The service validates `simulated_payment.advertiser_id = ad.owner_advertiser_id` even though
  both relationships are persisted.
- Check `amount = 5.00` and `currency = 'PEN'`.
- Check pending operations have null `decided_at`; confirmed/cancelled operations have non-null
  `decided_at`.
- Partial unique index on `ad_id WHERE status = 'PENDING'`: at most one open simulation per ad.
- Partial unique index on `ad_id WHERE status = 'CONFIRMED'`: at most one successful activation.
- Index `(ad_id, created_at)` supports ad-scoped operation reads.
- No card, wallet, account, authorization, receipt, provider response or bank data is stored.

## State transitions

```text
Ad:       created → DRAFT → PUBLIC
                      ↑
                      └── remains DRAFT after cancellation/failure

Attempt:  PENDING → CONFIRMED
                  → CANCELLED
```

- Creating a pending attempt does not alter ad state or visibility.
- A confirmation locks both rows and verifies current ownership, draft status and captured ad
  version. In one transaction it confirms the operation and changes the ad to public with one
  `published_at`.
- If an edit makes a pending attempt's `ad_updated_at` stale, the next begin request terminally
  cancels that stale attempt and starts a new one for the current version.
- A cancellation changes only the pending attempt and leaves the ad a draft.
- `CONFIRMED` and `CANCELLED` are terminal.
- Failed database work rolls back; the pending operation can be retried or cancelled.
- Multiple cancelled attempts are permitted; a second confirmed attempt is prevented by both
  service checks and the unique index.
- HU-04 does not create or process expiry states. HU-07 will use `published_at`.

## Historical compatibility and deletion

- Migration adds nullable `published_at` without changing existing `status`, `created_at`,
  `updated_at`, or public visibility.
- Existing `PUBLIC` ads and `DEMO` ads receive no payment rows and keep `published_at` null.
- Ads created after HU-04 activation start as `DRAFT`.
- Deleting an eligible draft under HU-09 cascades its pending/cancelled simulation rows. A confirmed
  operation is attached to a `PUBLIC` ad, which HU-09 cannot delete.
