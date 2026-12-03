# Data Model: HU-05 Gestión administrativa de anuncios

## Cuenta autenticada

La entidad actual `advertisers` continúa alojando la cuenta y la sesión del usuario. HU-05 agrega un
rol no seleccionado por el cliente:

| Campo | Regla | Significado |
|---|---|---|
| `id` | UUID existente | Identidad estable de la cuenta |
| `email` | Único y normalizado existente | Identificador de login |
| `password_hash` | Hash existente | Credencial protegida |
| `role` | `ADVERTISER` o `ADMIN`; default `ADVERTISER` | Autorización de funciones administrativas |

Las filas existentes y las creadas por `/auth/register` tienen `role=ADVERTISER`. Solo una operación
local de operador puede promover una cuenta existente. No se almacena un rol confiable en la cookie;
el servidor carga la cuenta y su rol al resolver cada sesión.

## Anuncio

La entidad `ads` conserva contenido, propietario, fuente, ubicación y fechas existentes. Se añade el
estado terminal `RETIRED` y datos de decisión:

| Campo | Requerido | Regla |
|---|---:|---|
| `status` | Sí | `DRAFT`, `PUBLIC` o `RETIRED` para fuente `ADVERTISER`; `PUBLIC` o `RETIRED` para `DEMO` |
| `removal_reason` | Solo retirado | Texto recortado, 1–1.000 caracteres |
| `retired_at` | Solo retirado | Timestamp con zona horaria generado por servidor |
| `retired_by_administrator_id` | Solo retirado | FK a la cuenta que autorizó la acción; requiere rol `ADMIN` al confirmar |

Checks de integridad:

- `status = RETIRED` si y solo si `removal_reason`, `retired_at` y
  `retired_by_administrator_id` son no nulos.
- En estado diferente de `RETIRED`, los tres metadatos son nulos.
- `removal_reason` contiene de 1 a 1.000 caracteres después de recortar whitespace.
- `retired_by_administrator_id` refiere a `advertisers.id` con `ON DELETE RESTRICT`, conservando
  la referencia histórica del actor.
- La lógica de negocio verifica que la cuenta referida tenga rol `ADMIN`; no es posible expresar
  esta regla de rol con una constraint `CHECK` ordinaria entre tablas.
- `release1_visibility` debe permitir anuncios `DEMO/PUBLIC`, `DEMO/RETIRED`,
  `ADVERTISER/DRAFT`, `ADVERTISER/PUBLIC` y `ADVERTISER/RETIRED`, respetando que demo no tiene
  propietario y anuncio de anunciante sí.

`created_at`, `owner_advertiser_id`, contactos, descripción, `published_at` y pagos simulados no se
reescriben por retirar. El historial básico está compuesto por estado, razón, instante y actor en el
anuncio. HU-05 no define varias decisiones ni restauración, por tanto no requiere una tabla de
eventos.

## Ciclo de vida

```text
Anunciante:
  DRAFT  ── HU-04: simulación confirmada ──> PUBLIC
    │                                         │
    └──────────── Admin: retiro ─────────────┤
                                              └── Admin: retiro ──> RETIRED
  PUBLIC ──────────────────────────────────────── Admin: retiro ──> RETIRED

Demo:
  PUBLIC ──────────────────────────────────────── Admin: retiro ──> RETIRED

RETIRED: estado terminal en HU-05; no publicar, editar, eliminar o reactivar mediante HU-04/HU-08/HU-09.
```

Si el administrador bloquea primero la fila, HU-04 encuentra estado no elegible y revierte. Si la
confirmación de HU-04 termina primero, el administrador puede retirar el anuncio ya público después.
No existe resultado en el que una retirada confirmada se reabra automáticamente.

## Búsqueda y respuesta administrativa

- `AdminAdResponse`: id, source, status, contenido del anuncio y sus contactos, categoría,
  ubicación, created/updated y `published_at`; propietario mínimo para identificación (id y correo
  de cuenta), y metadatos de retiro si existen.
- `AdminAdListResponse`: `items`, `page`, `page_size`, `total_items`, `total_pages`.
- `PrivateAdResponse`: añade `retired_at` y `removal_reason` nullable. Solo consultas del propietario
  pueden serializarlo.
- `PublicAdSummaryResponse` y `PublicAdDetailResponse`: no incluyen motivo ni actor. Consultas
  continúan filtrando por `status=PUBLIC`.

Filtros administrativos: texto `q` acotado; estado; fuente; categoría; departamento y provincia;
página y tamaño de página (máximo 20). Los valores permitidos se validan en el límite API. El
repositorio aplica los filtros como parámetros SQL y verifica que la provincia corresponda al
departamento cuando ambos se proporcionan.

## Migraciones

1. `0008_administrator_role` (revisa `0007`): añade `advertisers.role` con default seguro
   `ADVERTISER` y constraint de valores permitidos. No cambia ni crea usuarios privilegiados.
2. `0009_retired_ad_status` (revisa `0008`): agrega `RETIRED` al enum PostgreSQL `ad_status` y
   finaliza la revisión sin usar el nuevo valor en otras sentencias.
3. `0010_ad_retirement` (revisa `0009`): añade los campos de decisión, FK y constraints, y
   reemplaza `release1_visibility` por la regla extendida. No cambia estado, visibilidad, fechas,
   contenido, contactos ni pagos existentes.

Downgrade de `0010` elimina constraints/columnas de decisión antes de retirar el soporte al estado
enum. Como PostgreSQL no permite quitar fácilmente un valor enum, el downgrade de `0009` debe
reconstruir el enum solo después de comprobar que no hay filas `RETIRED`, y abortar con error claro
si las hay, para no perder registros.
