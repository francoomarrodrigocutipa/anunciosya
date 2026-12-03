# Data Model: HU-08 Edición de anuncios

## Overview

HU-08 no añade tablas ni columnas. Define una operación sobre entidades existentes y utiliza
`updated_at` como token de concurrencia.

## Anuncio (`ads`)

### Identity and ownership

| Campo | Tipo actual | Regla para HU-08 |
|---|---|---|
| `id` | UUID, PK | Identifica el recurso; inmutable |
| `owner_advertiser_id` | UUID, FK | Debe coincidir con la sesión; inmutable |
| `source` | `DEMO \| ADVERTISER` | Debe ser `ADVERTISER`; inmutable |

### Lifecycle

| Campo | Tipo actual | Regla para HU-08 |
|---|---|---|
| `status` | `DRAFT \| PUBLIC` | Debe ser `DRAFT` al guardar; nunca cambia |
| `created_at` | timestamp con zona | Inmutable |
| `updated_at` | timestamp con zona | Se compara con la versión cargada y se renueva al guardar |

### Editable content

| Campo | Regla |
|---|---|
| `title` | Recortado; 5–120 caracteres |
| `description` | Recortada; 20–5.000 caracteres |
| `category` | Uno de los valores vigentes de `AdCategory` |
| `department_id` | UUID de un departamento vigente |
| `province_id` | UUID de una provincia perteneciente al departamento |
| `contact_name` | Recortado, obligatorio; máximo 120 |
| `contact_phone` | Opcional; caracteres admitidos y 7–20 dígitos; se normaliza |
| `contact_email` | Opcional; correo válido; se recorta y pasa a minúsculas |

Debe existir al menos uno entre `contact_phone` y `contact_email`.

## Anunciante (`advertisers`)

La sesión resuelve un anunciante. HU-08 utiliza su `id` para limitar la consulta y no acepta ningún
identificador de propietario desde el cliente.

Relación relevante:

```text
Advertiser 1 ─── 0..* Ad
```

Solo el extremo propietario puede actualizar el anuncio.

## Ubicación (`departments`, `provinces`)

La relación existente exige:

```text
Department 1 ─── 0..* Province
Ad.department_id + Ad.province_id ─── pareja válida
```

La comprobación de servicio precede a la actualización y la clave foránea compuesta conserva la
invariante en PostgreSQL.

## Version token

`expected_updated_at` no es una columna nueva. Es un campo del comando de actualización que
contiene el `updated_at` recibido al cargar el anuncio.

Regla:

```text
payload.expected_updated_at == ad.updated_at
```

Si no coincide, no se cambia ningún campo y se devuelve conflicto. Después de un guardado válido,
la respuesta contiene el nuevo `updated_at`, que será el token de una edición posterior.

## State transitions

HU-08 no introduce transición de estado:

```text
DRAFT --editar datos válidos--> DRAFT
PUBLIC --intentar editar------> RECHAZADO (permanece PUBLIC)
```

Cambios no incluidos:

- `DRAFT → PUBLIC`
- `PUBLIC → DRAFT`
- eliminación;
- historial de revisiones;
- moderación o vencimiento.

## Transaction invariant

Dentro de una transacción:

1. localizar por `id`, `owner_advertiser_id` y `source=ADVERTISER`;
2. bloquear la fila;
3. comprobar `status=DRAFT`;
4. comprobar el token de versión;
5. validar ubicación;
6. sustituir todos los campos editables;
7. confirmar todo o revertir todo.

No se crea un segundo anuncio y nunca se aplica un subconjunto de cambios.
