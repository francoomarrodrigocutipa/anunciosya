# Data Model: HU-09 Eliminación y retiro de anuncios

**Feature**: [spec.md](spec.md)

## Existing entities

### Ad

Reuse the existing `ads` table and `Ad` model. No new entity, state, field, or index is required.

| Attribute | Role in HU-09 |
|---|---|
| `id` | Identifies the single selected ad |
| `owner_advertiser_id` | Compared with the authenticated advertiser; never trusted from client input |
| `source` | Must be `ADVERTISER`; demo records are not manageable |
| `status` | Must be `DRAFT` at the final locked check |
| Other content, location, and contact fields | Not read into the delete request and not modified |

### Advertiser

Existing authenticated identity. The owner ID is derived from the validated session. Deleting an
ad must not delete or mutate the advertiser.

### Department and Province

Existing catalog entities referenced by `Ad`. Deleting an ad removes its references only; it does
not affect catalog records.

## Relationships and deletion semantics

- `Ad.owner_advertiser_id` references `Advertiser.id` with `ON DELETE CASCADE`. This is a
  parent-to-child constraint for account deletion; HU-09 deletes only the child `Ad` row.
- `Ad.department_id` and the composite province/department reference use `ON DELETE RESTRICT`.
  Those constraints do not block deleting the referencing ad and do not cascade into locations.
- No existing table references `ads.id`, and the ORM `Ad` model declares no dependent
  relationships requiring child cleanup.
- Execute a physical, single-row delete of the eligible ad. This matches permanent deletion in
  FR-007/BR-004; no soft-delete or restoration behavior is introduced.

## Eligibility and state transition

```text
ADVERTISER + owner = authenticated advertiser + DRAFT
    -- explicit confirmation; eligibility rechecked under row lock -->
row absent
```

All other cases leave the row unchanged:

- owner/source predicate does not match (including demo, other owner, missing ID): unavailable;
- row belongs to the caller but status is not `DRAFT`: not deletable;
- transaction fails before commit: rollback; existing row remains.

The operation is one-row and atomic. It does not transition a published ad to a hidden state.

## Schema impact

None. No migration is planned.
