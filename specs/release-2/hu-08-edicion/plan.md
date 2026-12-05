# Implementation Plan: HU-08 Edición de anuncios

**Branch**: `hu-08-edicion` | **Date**: 2026-11-24 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/release-2/hu-08-edicion/spec.md`

## Summary

HU-08 permitirá que un anunciante autenticado edite exclusivamente un anuncio propio que continúe
en estado `DRAFT`. Se añadirá `PUT /api/v1/advertiser/ads/{ad_id}` como actualización completa de
los campos editables. El backend reutilizará el modelo `Ad`, las validaciones de creación, los
repositorios de anuncios y ubicaciones, la sesión y la protección CSRF existentes.

La interfaz añadirá `/anunciante/anuncios/:id/editar`, accesible solamente desde tarjetas de
borradores en “Mis anuncios”. `EditAdPage` cargará el anuncio con el `GET` privado existente y
renderizará una versión configurable de `AdForm` con los datos precargados. El guardado conservará
identificador, propietario, procedencia, fecha de creación y estado. `updated_at` actuará como
precondición optimista para evitar sobrescrituras silenciosas. No se requiere cambiar el esquema
de PostgreSQL.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript 7.0; React 19

**Primary Dependencies**: FastAPI 0.120+, Pydantic 2, SQLAlchemy 2 async, asyncpg; React Router
7, Vite 6, Tailwind CSS 4

**Storage**: PostgreSQL existente; tabla `ads` y catálogos `departments`/`provinces`

**Testing**: pytest + pytest-asyncio + HTTPX sobre PostgreSQL; Vitest + Testing Library;
Playwright + axe-core

**Target Platform**: Aplicación web responsive; API y frontend desplegables por separado

**Project Type**: Aplicación web con frontend SPA y servicio REST

**Performance Goals**: Carga y guardado de una edición dentro de los objetivos interactivos
existentes; una lectura privada, validaciones de catálogo y una actualización transaccional por
guardado, sin consultas de lista adicionales

**Constraints**: Solo borradores propios; protección de sesión y CSRF; errores de recurso ajeno e
inexistente indistinguibles; actualización atómica; sin sobrescritura de una versión posterior;
sin migraciones ni nuevas dependencias; anuncios públicos no cambian

**Scale/Scope**: Una ruta web nueva, un endpoint REST nuevo y extensiones focalizadas en el módulo
`ads` y los componentes existentes de anunciante

## Constitution Check

*GATE: Evaluado antes de Phase 0 y verificado nuevamente después del diseño de Phase 1.*

| Gate constitucional | Evaluación pre-diseño | Evaluación post-diseño |
|---|---|---|
| Valor y criterios verificables | PASS: la edición de un borrador propio tiene escenarios y resultados medibles | PASS: contrato y quickstart trazan éxito, rechazo y errores |
| Seguridad y privacidad | PASS: la identidad proviene de sesión y el alcance exige propiedad | PASS: el `PUT` filtra por propietario, revalida estado bajo bloqueo y usa CSRF |
| Arquitectura modular | PASS: se mantienen React/FastAPI/PostgreSQL y REST versionado | PASS: router → servicio → repositorio; UI → cliente REST |
| Pruebas automatizadas | PASS: el plan contempla rutas felices, negativas y regresión | PASS: incluye unitarias, integración PostgreSQL, frontend y E2E |
| Experiencia accesible y responsive | PASS: la especificación lo exige | PASS: se reutiliza el formulario accesible y se validan teclado, axe y overflow |
| Límites de producto | PASS: solo edita `DRAFT`; no publica, modera, cobra ni elimina | PASS: el contrato no acepta estado, propietario ni procedencia |
| Cambios de esquema explícitos | PASS: no se propone cambio de esquema | PASS: se reutilizan `status`, `owner_advertiser_id` y `updated_at` |

Existe un conflicto previo entre la constitución v1.0, que prescribe creación como borrador, y
HU-02 implementada, que publica inmediatamente. HU-08 no amplía ese conflicto ni cambia HU-02:
opera únicamente sobre borradores ya existentes. La preparación de borradores para pruebas E2E
será exclusiva de la base terminada en `_test`, no del seed de producto.

## Project Structure

### Documentation (this feature)

```text
specs/release-2/hu-08-edicion/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── advertiser-ad-update.openapi.yaml
└── tasks.md                               # Se generará posteriormente
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── ads/
│   │   ├── models.py                     # Reutilizado, sin cambios de esquema
│   │   ├── schemas.py                    # AdUpdateRequest reutiliza reglas de creación
│   │   ├── repository.py                 # Lectura propia bloqueable para actualizar
│   │   ├── service.py                    # Autorización, estado, versión y actualización
│   │   └── router.py                     # PUT /advertiser/ads/{ad_id}
│   ├── auth/dependencies.py              # Sesión y CSRF existentes
│   └── locations/repository.py           # Validación existente de ubicación
├── tests/
│   ├── unit/test_ad_schemas.py
│   └── integration/test_advertiser_ads.py
└── scripts/                               # Fixture E2E aislada de la base de pruebas

frontend/
├── src/
│   ├── app/AppRouter.tsx                  # /anunciante/anuncios/:id/editar
│   └── features/advertiser/
│       ├── AdForm.tsx                     # Modo crear/editar y valores iniciales
│       ├── EditAdPage.tsx                 # Carga, guardado, cancelación y errores
│       ├── MyAdsPage.tsx                  # Confirmación de actualización
│       ├── MyAdCard.tsx                   # Acción Editar solo para DRAFT
│       ├── api.ts                         # update(adId, payload)
│       └── types.ts                       # Entradas de formulario y actualización
└── tests/
    ├── unit/AdvertiserAds.test.tsx
    └── e2e/advertiser-edit-flow.spec.ts
```

**Structure Decision**: Se conserva la aplicación web separada ya existente. La funcionalidad se
extiende dentro del feature `advertiser` y el dominio backend `ads`; no se crea un módulo paralelo
ni una capa de persistencia nueva.

## REST Design

### Update endpoint

`PUT /api/v1/advertiser/ads/{ad_id}`

- Requiere cookie de sesión válida y encabezado CSRF existente.
- Usa `ad_id` de ruta y el anunciante de la sesión; nunca acepta propietario en el cuerpo.
- Recibe todos los campos editables: título, descripción, categoría, departamento, provincia,
  nombre, teléfono y correo de contacto.
- Recibe `expected_updated_at`, obtenido del último `GET`, como precondición de versión.
- Devuelve `200` con `PrivateAdResponse` actualizado.
- Se elige `PUT` porque el formulario reemplaza la representación editable completa. No se
  implementará semántica parcial de `PATCH`.

El contrato detallado se encuentra en
[`contracts/advertiser-ad-update.openapi.yaml`](contracts/advertiser-ad-update.openapi.yaml).

### Authorization and transaction

1. FastAPI valida UUID, cuerpo, sesión y CSRF antes de ejecutar la operación.
2. El servicio solicita al repositorio el anuncio `ADVERTISER` cuyo `id` y
   `owner_advertiser_id` coincidan, bloqueando esa fila durante la transacción.
3. Si no coincide, responde como no disponible sin distinguir anuncio ajeno, demo o inexistente.
4. Si el anuncio propio no está en `DRAFT`, rechaza la operación sin modificarlo.
5. Si `updated_at` no coincide con `expected_updated_at`, informa conflicto y exige recarga.
6. Valida departamento y pertenencia de provincia mediante `LocationRepository`.
7. Asigna solamente los campos permitidos, hace `flush` y confirma una única transacción.
8. Cualquier error antes de `commit` revierte todos los cambios.

La comprobación de estado dentro de la misma transacción y el bloqueo de fila cierran la ventana
entre autorización y escritura. `updated_at` evita que un formulario antiguo sobrescriba una
edición posterior sin requerir una columna adicional.

### Error contract

| Estado | Código estable | Caso |
|---|---|---|
| `401` | `http_error` | Sesión ausente, vencida o revocada |
| `403` | `http_error` | Token CSRF ausente o inválido |
| `404` | `ad_not_available` | ID inexistente, ajeno o demo |
| `409` | `ad_not_editable` | Anuncio propio que no está en `DRAFT` |
| `409` | `edit_conflict` | `updated_at` ya no coincide |
| `422` | `validation_error` | Campos, categoría o ubicación inválidos |
| `500` | `internal_error` | Falla inesperada; transacción revertida |

Los errores `422` conservan `error.fields`. Los `409` muestran una acción clara para volver o
recargar; nunca se presenta una confirmación de éxito.

## Backend Design

### Schemas

- Mantener una única definición de reglas de escritura. `AdUpdateRequest` heredará o compondrá
  `AdCreateRequest` y añadirá únicamente `expected_updated_at`.
- Mantener `extra="forbid"` para rechazar `status`, `owner_advertiser_id`, `source`, `id`,
  `created_at` u otros campos no autorizados.
- Reutilizar `PrivateAdResponse`; no se añade una respuesta específica de edición.
- Añadir validación de que `expected_updated_at` incluya zona horaria.

### Repository and service

- Añadir una consulta propietaria para actualización con bloqueo de `Ad`, sin bloquear las tablas
  de catálogos unidas.
- Mantener en el servicio las reglas de autorización, estado, versión y ubicación; el router solo
  traduce errores y controla `commit`/`rollback`.
- Extraer la validación de departamento/provincia usada por `create` a un método privado compartido
  para evitar divergencia entre creación y edición.
- Aplicar los valores validados al mismo objeto `Ad`; no crear otro registro.
- No modificar `create`: seguirá produciendo `ADVERTISER/PUBLIC` conforme al comportamiento
  implementado de HU-02.

### Database impact

No se crea migración. `ads` ya posee:

- propietario y procedencia;
- estados `DRAFT` y `PUBLIC`;
- todos los campos editables;
- `created_at` y `updated_at`;
- restricciones de ubicación y al menos un medio de contacto.

`alembic check` debe continuar sin detectar operaciones. No se añadirá tabla de historial,
columna de versión ni estado nuevo.

## Frontend Design

### Reusable form

`AdForm` se generalizará sin duplicarlo:

- valores iniciales opcionales para edición y valores vacíos para creación;
- textos configurables de acción (`Publicar anuncio` / `Guardar cambios`);
- acción de cancelar opcional;
- el mismo estado local, límites HTML, `LocationSelect`, `ContactFields` y
  `FieldErrorSummary`;
- el efecto de carga de provincias no borrará la provincia inicial; solamente el evento explícito
  de cambio de departamento limpiará la selección;
- los valores se conservarán después de errores de validación, conflicto o falla inesperada.

`CreateAdPage` mantendrá su comportamiento y textos actuales mediante las propiedades de modo
creación.

### Edit page and navigation

1. `MyAdCard` muestra “Editar” solo cuando `ad.status === "DRAFT"`.
2. El enlace conduce a `/anunciante/anuncios/{id}/editar`.
3. `RequireAdvertiser` protege la ruta y `EditAdPage` usa `advertiserAdsApi.get(id)`.
4. Durante la carga se muestra `LoadingState`; un `404` usa el mensaje uniforme de no disponible.
5. Si el `GET` devuelve un anuncio propio `PUBLIC`, no se renderiza el formulario y se informa que
   no es editable. Esto conserva la semántica del `GET` privado existente para anuncios propios.
6. Para un borrador, se transforman `department.id`, `province.id` y contactos nullable a valores
   del formulario; se conserva `updated_at` como token de la edición.
7. Guardar llama a `advertiserAdsApi.update`; cancelar vuelve a “Mis anuncios” sin petición de
   escritura.
8. Tras éxito se navega con `state: { updated: true }`; `MyAdsPage` muestra “El anuncio se
   actualizó correctamente” y vuelve a cargar la lista.

## Test Strategy

### Backend unit tests

- `AdUpdateRequest` acepta los mismos límites y normalizaciones que creación.
- Rechaza contacto vacío, ubicación/categoría mal tipada, fecha sin zona y campos inmutables.
- Una prueba parametrizada común evita duplicar toda la matriz de creación y actualización.

### Backend integration and contract tests

- Propietario actualiza un borrador y recibe `200`.
- Cambian todos los campos permitidos; se conservan `id`, propietario, `source`, `status`,
  `created_at` y el número de registros.
- Se normaliza contacto y se valida la nueva relación departamento/provincia.
- Otro anunciante, demo e ID inexistente reciben el mismo `404`.
- Anuncio público propio recibe `409` y permanece idéntico.
- Sesión ausente recibe `401`; CSRF ausente o inválido recibe `403`.
- Una versión antigua recibe `409 edit_conflict` y no sobrescribe la versión vigente.
- Un cambio de estado entre carga y guardado recibe `409 ad_not_editable`.
- Datos inválidos reciben `422` con campos; una falla de persistencia revierte toda la edición.

### Frontend unit tests

- “Editar” aparece solo en tarjetas `DRAFT`.
- La ruta precarga todos los campos, incluida ubicación dependiente.
- El `PUT` contiene campos editables y `expected_updated_at`, pero no propietario, estado ni origen.
- Éxito vuelve al listado y muestra confirmación; cancelar no envía `PUT`.
- Errores `422` se asocian a campos sin borrar entradas.
- `404`, `409` y `500` muestran mensajes accionables sin falso éxito.
- La guarda de sesión sigue redirigiendo a visitantes.
- La creación existente conserva textos, envío y validaciones.

### End-to-end and regression

- Preparar una cuenta y un borrador únicamente en la base `_test`, mediante fixture de prueba
  separada del seed de producto.
- Login → “Mis anuncios” → Editar → datos precargados → guardar → confirmación y tarjeta
  actualizada como “Borrador”.
- Verificar ausencia de acción Editar en anuncios públicos.
- Ejecutar el flujo con teclado, axe y comprobación de overflow en escritorio y móvil.
- Ejecutar todas las suites existentes para autenticación, creación/publicación, búsqueda y
  detalle público, además de typecheck, build, Ruff y `alembic check`.

## Implementation Sequence

1. Contrato y pruebas de esquema de actualización.
2. Reutilización de validaciones y validación compartida de ubicaciones.
3. Consulta bloqueable, servicio transaccional y endpoint `PUT`.
4. Tipos y método `update` del cliente frontend.
5. Generalización compatible de `AdForm`.
6. `EditAdPage`, ruta y acción condicional desde “Mis anuncios”.
7. Mensajes de éxito/error y cancelación.
8. Pruebas frontend, fixture E2E aislada, recorrido real y gate de regresión.

## Complexity Tracking

No hay violaciones constitucionales que requieran excepciones. El bloqueo de fila y la
precondición con `updated_at` se incorporan dentro del repositorio y modelo existentes, sin una
capa, dependencia o entidad adicional.
