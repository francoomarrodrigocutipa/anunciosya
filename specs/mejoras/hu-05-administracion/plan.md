# Implementation Plan: HU-05 Gestión administrativa de anuncios

**Branch**: `mejoras/hu-05-administracion` | **Date**: 2026-11-27 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/mejoras/hu-05-administracion/spec.md`

## Summary

HU-05 añadirá capacidades administrativas al sistema existente para consultar, buscar y filtrar
anuncios, y retirar un anuncio mediante confirmación y motivo obligatorio. Se reutilizarán la
autenticación por sesión, la API REST, el módulo `ads`, la SPA React y PostgreSQL. El acceso será
autorizado por rol en el servidor para cada endpoint; ocultar rutas en la interfaz solo será una
medida de presentación.

El diseño añadirá un rol `ADMIN` a las cuentas existentes, con valor predeterminado
`ADVERTISER`, y un estado terminal `RETIRED` al anuncio. La decisión básica se conservará en el
propio anuncio con motivo, instante y actor administrador, evitando una tabla de historial adicional
para una acción única e irreversible dentro del alcance. Una operación confirmada retirará el
anuncio de búsqueda y detalle públicos sin eliminarlo ni alterar `published_at` o los pagos
simulados. El anunciante propietario verá el estado y el motivo en su listado privado.

Para el entorno local se provisionará un administrador promoviendo explícitamente una cuenta creada
por el flujo normal de registro mediante una herramienta de operador limitada a `environment=local`.
No habrá credenciales administrativas sembradas, contraseña por defecto ni endpoint para asignar
roles. La herramienta reutilizará el hash de contraseña y las sesiones existentes.

HU-04 seguirá publicando automáticamente al confirmar la simulación, siempre que el anuncio aún sea
elegible y no haya sido retirado. No se incorporará aprobación previa, moderación previa al pago,
restauración, apelación ni integración financiera.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript; React 19

**Primary Dependencies**: FastAPI, Pydantic 2, SQLAlchemy 2 async, asyncpg, Alembic; React Router,
Vite, Tailwind CSS

**Storage**: PostgreSQL existente; campo de rol en `advertisers`; extensión del enum PostgreSQL
`ad_status`; metadatos de retiro en `ads`

**Testing**: pytest / pytest-asyncio / HTTPX y PostgreSQL real; Vitest / Testing Library; Playwright
con axe-core

**Target Platform**: SPA responsive y API REST desplegables como aplicaciones separadas

**Project Type**: Aplicación web existente (frontend SPA + backend modular)

**Performance Goals**: Listados administrativos paginados con tamaño máximo 20, manteniendo el
objetivo de búsqueda habitual inferior a 2 minutos definido por SC-002. El cambio de estado y el
registro de decisión se confirmarán en una transacción; una búsqueda pública posterior excluirá
inmediatamente el anuncio.

**Constraints**: Sesión existente; rol comprobado en backend; CSRF en toda escritura; asignación
administrativa fuera de la API pública; motivo de 1–1.000 caracteres; búsqueda acotada y paginada;
retirada atómica e irreversible en HU-05; no cambiar el flujo de publicación de HU-04; mantener
compatibilidad con anuncios históricos y de demostración.

**Scale/Scope**: Ampliación acotada de `auth` y `ads`, tres migraciones Alembic pequeñas para el rol,
el enum PostgreSQL y la metadata de retiro, rutas administrativas bajo `/api/v1/admin`, rutas
privadas existentes del anunciante y un área administrativa de la SPA. Sin microservicios,
librerías nuevas ni cambios al contrato de registro público.

## Constitution Check

*GATE: Evaluado antes del diseño y revisado después del diseño.*

| Gate constitucional | Evaluación pre-diseño | Evaluación post-diseño |
|---|---|---|
| Valor y criterios verificables | PASS: HU-05 define consulta, filtros, retiro y visibilidad del motivo con criterios verificables | PASS: cada capacidad tiene contrato, persistencia y escenarios de aceptación asociados |
| Seguridad y privacidad | PASS condicionado: el nuevo rol y los datos de moderación requieren mínimo privilegio | PASS: sesión + rol en servidor para cada endpoint, CSRF para escritura, sin autoasignación; acceso al motivo limitado al propietario |
| Arquitectura modular | PASS: se reutilizan frontend React, backend FastAPI y PostgreSQL existentes | PASS: se extiende `auth` para identidad/rol y `ads` para moderación; UI consume API REST, sin nuevo servicio |
| Pruebas automatizadas | PASS: HU-05 especifica límites de autorización, concurrencia, fallos y visibilidad | PASS: el plan incluye pruebas API/PostgreSQL, contratos, UI, E2E y migraciones |
| Experiencia accesible y responsive | PASS: el panel y el diálogo de retiro afectan un flujo central | PASS: las pruebas cubren teclado, etiquetas, axe y escritorio/tableta/móvil |
| Límites de producto | PASS condicionado: la constitución excluye moderación de Release 1 y exige aprobación/plan aprobados para una mejora posterior | PASS condicionado a aprobación formal antes de implementar; el plan no modifica Release 1 ni incorpora aprobación previa |
| Cambios de esquema explícitos | PASS: rol, estado y motivo/actor/fecha deben persistirse para cumplir HU-05 | PASS: migraciones aditivas en cadena `0007 → 0008 → 0009 → 0010`; defaults compatibles, sin borrar ni reescribir anuncios existentes |

### Governance and compatibility decision

La constitución v1.0 excluye moderación de Release 1. Esta feature permanece en `specs/mejoras/`;
crear este plan no modifica la constitución ni autoriza por sí solo la implementación. El comienzo
de implementación requiere aprobación explícita de HU-05 y de este plan conforme al flujo SDD.

HU-04 requiere que un borrador elegible se publique automáticamente al confirmar el pago simulado.
HU-05 agrega una retirada posterior e independiente: no hay cola de aprobación ni revisión previa.
Un anuncio `RETIRED` no puede volver a `PUBLIC` mediante la simulación o los flujos de edición y
eliminación existentes. Las filas actuales conservan su visibilidad y datos históricos tras la
migración; no se inventan retiros ni motivos retroactivos.

## Project Structure

### Documentation (this feature)

```text
specs/mejoras/hu-05-administracion/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    └── admin-advertisements.openapi.yaml
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── auth/
│   │   ├── models.py                    # AccountRole en Advertiser
│   │   ├── schemas.py                   # rol no modificable en registro; visible en identidad autenticada
│   │   ├── dependencies.py              # dependencia de administrador
│   │   └── admin_cli.py                 # promoción local explícita de cuenta existente
│   ├── ads/
│   │   ├── models.py                    # RETIRED y metadatos de retirada en Ad
│   │   ├── schemas.py                   # respuestas/filtros administrativos y estado privado del anunciante
│   │   ├── repository.py                # búsqueda admin, locks y consultas por propietario
│   │   ├── service.py                   # retiro transaccional y validación de elegibilidad
│   │   ├── admin_router.py              # listado, detalle y retiro administrativos
│   │   └── public_router.py             # conservar filtro PUBLIC y detalle no disponible
│   └── api/v1/router.py                 # inclusión de rutas administrativas
├── migrations/versions/
│   ├── 0008_administrator_role.py       # rol con default ADVERTISER para cuentas existentes
│   ├── 0009_retired_ad_status.py        # valor RETIRED del enum, revisión independiente
│   └── 0010_ad_retirement.py            # metadatos/constraints tras confirmar el enum
└── tests/
    ├── unit/                            # rol y validación de motivo/filtros
    ├── integration/                     # autorización, consultas, retiro, atomicidad, compatibilidad
    └── contract/                        # contrato OpenAPI administrativo

frontend/src/
├── app/
│   ├── AppRouter.tsx                    # rutas bajo RequireAdministrator
│   ├── guards.tsx                       # protección de experiencia según rol
│   └── layouts.tsx                      # shell administrativo si reutilizable
└── features/
    ├── auth/                             # rol autenticado en tipos y sesión
    ├── advertiser/                       # estado y motivo de retiro en “Mis anuncios”
    └── admin/
        ├── AdminAdsPage.tsx              # consulta, filtros y paginación
        ├── AdminAdDetailPage.tsx         # contenido y atribución de moderación
        ├── AdminAdCard.tsx                # resumen y acción de retirar
        ├── RetireAdDialog.tsx             # confirmación y motivo obligatorio
        ├── api.ts                         # cliente REST administrativo
        └── types.ts                       # filtros, anuncios y resultado de retiro

frontend/tests/
├── unit/                                 # guard, filtros, diálogo y motivo en vista privada
└── e2e/                                  # flujo admin, retiro, público y propietario
```

**Structure Decision**: Se conserva el monolito modular y la SPA actuales. Las operaciones
administrativas pertenecen a `ads`, mientras que la identidad y autorización por rol pertenecen a
`auth`. No se crea un microservicio de moderación, sistema general de RBAC, plataforma de
auditoría, ruta de registro administrativa ni proveedor nuevo. Las piezas de frontend quedan
aisladas en `features/admin`; el estado y motivo para propietarios se añaden al feature
`advertiser`.

## Design Decisions

### 1. Rol administrativo y sesión

- Añadir `AccountRole` con valores `ADVERTISER` y `ADMIN` y persistirlo en
  `advertisers.role`. La columna se crea con default servidor `ADVERTISER`; el registro público
  no acepta el campo y las cuentas existentes reciben ese rol sin cambio de identidad.
- Reutilizar login, cookie opaca, hash de token de sesión y expiración existentes. `AuthService`
  continuará resolviendo la cuenta desde la base de datos en cada request; una dependencia
  `AdminDependency` valida contexto autenticado y `role == ADMIN`.
- Incluir `role` en la respuesta de `/auth/me` y login para que React determine la navegación. No
  confiar en ese valor de UI para autorizar datos o acciones; el backend vuelve a comprobar el rol.
- No incluir `role` en `RegisterRequest` ni en `ProfileUpdateRequest`. Las respuestas de registro
  pueden exponer el rol por consistencia, pero siempre será `ADVERTISER`.
- Lecturas administrativas requieren sesión y rol; `POST` de retiro requiere además
  `CsrfDependency`. Una llamada de un anunciante autenticado responde `403`; una llamada anónima,
  `401`. Un ID inexistente dentro de endpoints admin responde `404` sin filtrar datos.

### 2. Aprovisionamiento seguro del administrador local

- Crear una herramienta CLI de operador, no un endpoint HTTP ni un seed. El operador registra una
  cuenta mediante `/registro` (contraseña elegida por él) y ejecuta una orden local que promueve
  esa cuenta existente por correo.
- La CLI usa las mismas settings y conexión local configuradas en `backend/.env`, comprueba
  `ANUNCIOSYA_ENVIRONMENT=local`, solicita confirmación interactiva explícita y cambia únicamente
  `role`. Si la cuenta no existe, falla sin crearla.
- No aceptar contraseña en argumentos de línea, no imprimir secretos, no almacenar contraseñas en
  fixtures, no crear cuenta/clave predeterminada y no permitir la operación en `test` o
  `production`. El operador puede retirar privilegio mediante la misma herramienta si fuera
  necesario; cualquier operación de promoción/democión se registra en salida local sin credenciales.
- Documentar en `quickstart.md` el registro normal más promoción local. No modificar `.env.example`
  para incluir credenciales ni incorporar un administrador a los seeds compartidos.

### 3. Estado de anuncio y conservación del retiro

- Extender `AdStatus` con `RETIRED`. Transiciones permitidas en HU-05: `DRAFT → RETIRED` y
  `PUBLIC → RETIRED`; `DEMO/PUBLIC → RETIRED` también es posible. `RETIRED` es terminal en este
  alcance.
- Añadir a `ads` `removal_reason VARCHAR/TEXT`, `retired_at TIMESTAMPTZ` y
  `retired_by_administrator_id UUID`. La FK del actor apunta a `advertisers.id` con `RESTRICT` para
  conservar su atribución. No se añade tabla de historial: la especificación define una sola
  retirada irreversible y exige que los reintentos no reemplacen la decisión.
- Una constraint valida que los tres metadatos estén presentes cuando `status=RETIRED` y nulos
  para los otros estados; otra limita longitud y texto no vacío. El servicio valida además que el
  actor autenticado tenga rol `ADMIN`.
- Actualizar `release1_visibility` para permitir `ADVERTISER` en `DRAFT`, `PUBLIC` o `RETIRED`, y
  `DEMO` en `PUBLIC` o `RETIRED`; el propietario demo sigue siendo nulo.
- Mantener el contenido, `owner_advertiser_id`, `created_at`, `published_at` y filas de
  `simulated_payments`. `updated_at` puede reflejar que cambió el estado; `retired_at` representa
  explícitamente el instante de moderación.
- Migraciones secuenciales: `0008_administrator_role` añade el rol sin cambiar anuncios;
  `0009_retired_ad_status` agrega `RETIRED` al enum y termina; `0010_ad_retirement` amplía
  constraints y columnas usando ese valor ya confirmado. Separar el enum evita usar un nuevo valor
  PostgreSQL antes del commit requerido por el servidor. No hay backfill de decisiones de retiro.

### 4. Contrato REST administrativo

Todos los endpoints están bajo `/api/v1`; convenciones de error usan el envelope común existente.

| Método y ruta | Acceso | Propósito |
|---|---|---|
| `GET /admin/ads` | Sesión + rol ADMIN | Lista paginada; búsqueda y filtros combinables |
| `GET /admin/ads/{ad_id}` | Sesión + rol ADMIN | Detalle administrativo del anuncio y propietario si existe |
| `POST /admin/ads/{ad_id}/retire` | Sesión + rol ADMIN + CSRF | Confirma retiro con `reason`; registra estado y actor |
| `GET /advertiser/ads` | Sesión de anunciante | Incluye `RETIRED` y metadatos visibles al propietario |
| `GET /advertiser/ads/{ad_id}` | Sesión + propiedad | Devuelve estado/motivo solo al dueño del anuncio |
| `GET /ads` y `GET /ads/{ad_id}` | Público | Sin cambios de ruta; solo `PUBLIC` pasa el filtro |

`GET /admin/ads` acepta `q` (hasta 120 caracteres), `status`, `source`, `category`,
`department_id`, `province_id`, `page` y `page_size` (1–20). `q` busca por título y descripción
con parámetros SQL y escape de comodines; todos los filtros se aplican en backend y pueden
combinarse. La provincia se valida contra el departamento. Orden estable por `created_at DESC`,
`id DESC`. La respuesta contiene `total_items`, páginas y campos necesarios para moderación; nunca
credenciales ni sesiones.

`POST /admin/ads/{ad_id}/retire` recibe solamente `{ "reason": "..." }`; `extra=forbid` evita
campos como `status`, `retired_by_administrator_id` o fechas desde el cliente. El servidor recorta
espacios externos y valida 1–1.000 caracteres. Bloquea el anuncio con `SELECT ... FOR UPDATE`,
comprueba que no esté ya `RETIRED`, toma actor de la sesión, escribe estado y auditoría básica y
commitea en una sola transacción.

- Éxito: `200` con `AdminAdDetail`/resumen actualizado.
- `401`: sesión ausente, expirada o revocada.
- `403`: anunciante u otro usuario sin rol ADMIN, o CSRF inválido.
- `404 ad_not_available`: identificador inexistente.
- `409 ad_already_retired`: ya retirado o transición incompatible; no reemplaza auditoría.
- `422 validation_error`: motivo o filtros inválidos.
- `500`: envelope común; rollback completo, sin datos SQL.

### 5. Integración con flujos existentes y frontend

- Búsqueda y detalle públicos ya filtran `Ad.status == PUBLIC`; conservar esa condición en
  `AdRepository`. Un retirado no sale en resultados ni detalle directo y el motivo nunca es
  público.
- El servicio de confirmación HU-04 y la edición/eliminación de HU-08/HU-09 siguen exigiendo
  `DRAFT`. Por tanto, `RETIRED` no se activa, edita o borra por esos flujos. Tests de regresión
  asegurarán que la carrera entre publicar y retirar se serializa por lock y el estado final no
  puede ser una re-publicación de un anuncio ya retirado.
- Ampliar `PrivateAdResponse` con `removal_reason` y `retired_at` nullable; serializar el motivo
  únicamente en endpoints que filtran por el `advertiser_id` de la sesión. El listado del dueño ya
  incluye todos sus anuncios, así que conserva la fila retirada.
- Añadir `RequireAdministrator` a `guards.tsx`, apoyado en el `role` de `SessionContext`. Usuarios
  no autenticados van al login; anunciantes son enviados a su panel con mensaje/no autorizado.
  Cada request API sigue protegido independientemente.
- Montar `/admin/anuncios` y `/admin/anuncios/:id` bajo un layout administrativo separado o
  reutilizar shell existente sin menú de anunciante. Tabla/lista con búsqueda, filtros, paginación,
  estado, contenido y propietario. El diálogo de retiro identifica el anuncio, solicita motivo y
  distingue cancelar/confirmar; bloquea doble envío y presenta errores recuperables.
- En “Mis anuncios”, marcar `RETIRED`, explicar el motivo y retirar acciones de editar, eliminar y
  publicar. No mostrar contacto privado de un anuncio ajeno ni motivo a otros usuarios.
- Controles responsive, teclado, foco y anuncios accesibles de éxito/error; respetar
  `prefers-reduced-motion`/patrones existentes.

### 6. Pruebas y verificación

- Migración: desde `0007` y desde base vacía; roles previos quedan `ADVERTISER`, anuncios conservan
  status/fechas/contactos/pagos; `RETIRED` acepta metadata válida y rechaza combinaciones parciales.
- Backend unit/contract: rol no aceptado en registro/perfil, límites de filtros/motivo, contrato de
  respuesta, y esquema OpenAPI.
- Backend PostgreSQL: anon `401`, anunciante `403`, admin permitido, CSRF inválido, manipulación de
  actor/estado, queries de todos los estados, filtros y búsqueda, propietario ve motivo, otro dueño
  no; error/rollback, repetición y dos retiros concurrentes; carrera de retiro contra HU-04.
- API pública: retiros ausentes de búsqueda y detalle por ID uniforme; anuncios `PUBLIC` no
  retirados siguen disponibles; no filtrar motivo.
- Frontend unitario y E2E: guards de rol, login de admin provisionado, listado/filtros, diálogo con
  motivo, cancelación, éxito, retiro público, estado privado del propietario y rechazo de
  anunciante. Ejecutar escritorio, móvil y tableta con teclado, axe y sin overflow.
- Gate final incluye `uv run alembic check`, suite pytest/ruff, `npm run typecheck`, `npm test`,
  build y Playwright con base `_test`.

## Complexity Tracking

No hay violaciones constitucionales ni nuevos subsistemas. El split en tres migraciones es una
precaución de compatibilidad específica para añadir un valor al enum PostgreSQL; el historial
acotado usa columnas en el registro existente porque HU-05 permite una única retirada sin
restauración ni eventos repetidos.
