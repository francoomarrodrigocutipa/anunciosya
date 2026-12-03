# Data Model: HU-07 Vencimiento automático de anuncios

## Advertisement (`ads`)

`Ad` continúa como fuente de verdad del propietario, contenido y estado de flujo. HU-07 reutiliza
`published_at` (HU-04) y agrega `expires_at`.

| Campo | Requisito | Significado |
|---|---|---|
| `id` | Existente, requerido UUID | Identidad del anuncio |
| `owner_advertiser_id` | Existente | Propietario, derivado de la sesión en lecturas privadas |
| `source` | Existente | Solo `ADVERTISER` pertenece a los contadores personales |
| `status` | Existente | `DRAFT`, `PUBLIC` o `RETIRED`; no se agrega estado persistido `EXPIRED` |
| `published_at` | Existente, nullable `TIMESTAMPTZ` | Instante UTC en que HU-04 confirmó y publicó |
| `expires_at` | Nuevo, nullable `TIMESTAMPTZ` | `published_at + 360 horas`; nulo para datos sin fecha confiable |
| `removal_reason` / `retired_at` / `retired_by_administrator_id` | Existentes de HU-05 | Auditoría no modificada por vencimiento |

### Integridad y migración

- Revisión Alembic `0011_ad_expiration`, posterior a `0010`.
- Añadir `expires_at TIMESTAMPTZ NULL`.
- Backfill solo donde `source='ADVERTISER' AND published_at IS NOT NULL`, usando exactamente
  `published_at + INTERVAL '360 hours'`. Incluye anuncios luego retirados para conservar el ciclo
  que empezó al publicarse; no cambia estado ni auditoría.
- Las filas sin `published_at` permanecen con `expires_at=NULL`; no usar `created_at`/`updated_at`
  ni inferir fechas.
- CHECK: `expires_at IS NULL OR (source='ADVERTISER' AND published_at IS NOT NULL AND
  expires_at = published_at + INTERVAL '360 hours')`.
- Índice parcial en `expires_at` para anuncios `ADVERTISER` en `PUBLIC` con expiración no nula.
- No agregar un valor `EXPIRED` al enum PostgreSQL `ad_status`.
- Downgrade quita índice, CHECK y columna; no reescribe publicación, retiro ni pagos.

## Estado temporal privado (representación, no tabla/enum)

Se calcula al consultar con un mismo `as_of` proveniente del reloj de PostgreSQL. El instante de
publicación también se obtiene de PostgreSQL para evitar mezclar relojes de aplicación y base de
datos; fechas ISO-8601 de salida se normalizan a UTC.

| Estado derivado | Condición |
|---|---|
| `NOT_APPLICABLE` | DRAFT, RETIRED para la clasificación, o sin fecha confiable |
| `ACTIVE` | Anuncio elegible no retirado, `expires_at > as_of + 72 horas` |
| `EXPIRING_SOON` | Anuncio elegible no retirado, `as_of < expires_at <= as_of + 72 horas` |
| `EXPIRED` | Anuncio elegible no retirado, `expires_at <= as_of` |

`RETIRED` permanece como estado principal y se excluye de los tres grupos del dashboard. Si empezó
su vigencia antes del retiro, se conserva `published_at`/`expires_at`; la expiración no cambia el
motivo, actor ni instante de retiro.

Para fechas futuras:

```text
remaining_days = ceil((expires_at - as_of) / 86400 segundos), si expires_at > as_of
remaining_days = 0, si expires_at <= as_of
```

Nunca se envía valor negativo. La fecha de presentación se transforma a `America/Lima`; todos los
cálculos y filtros usan instantes, no cadenas localizadas.

## Resumen privado

Respuesta agregada del endpoint del dashboard:

| Campo | Tipo | Definición |
|---|---|---|
| `active` | entero ≥ 0 | Solo publicaciones propias computables con más de 72 horas |
| `expiring_soon` | entero ≥ 0 | Solo publicaciones propias con más de 0 y hasta 72 horas |
| `expired` | entero ≥ 0 | Solo publicaciones propias en o después del vencimiento |

Las categorías son excluyentes. Se excluyen demos, borradores, retirados y filas sin `expires_at`.
El propietario se toma de la sesión; nunca se acepta un `advertiser_id` del cliente.

## Visibilidad

- Público: `status=PUBLIC AND (expires_at IS NULL OR expires_at > statement_timestamp())`.
- Privado del propietario: filtrado por `source=ADVERTISER` y `owner_advertiser_id` autenticado;
  incluye vencidos y devuelve sus datos privados de vencimiento.
- Retirado: no público por `status`; motivo y auditoría existentes permanecen privados al propietario
  según HU-05.
