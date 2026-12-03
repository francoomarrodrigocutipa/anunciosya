# Tasks: HU-05 Gestión administrativa de anuncios

**Input**: Diseño de `specs/mejoras/hu-05-administracion/` (`spec.md`, `plan.md`,
`research.md`, `data-model.md`, `contracts/admin-advertisements.openapi.yaml`,
`quickstart.md`)

**Prerequisites**: `spec.md` y `plan.md` aprobados explícitamente antes de iniciar implementación,
según la constitución; PostgreSQL local disponible para las pruebas de integración.

**Tests**: Incluidos por los requisitos constitucionales de seguridad, cambios de esquema y cobertura
automatizada definidos en el plan.

**Organization**: Tareas ordenadas por historia de usuario para habilitar incrementos probables y
validables de forma independiente.

## Formato

Cada tarea usa `- [ ] Tnnn [P?] [USn?] Descripción con ruta`. `[P]` indica que puede ejecutarse en
paralelo sin editar el mismo archivo ni depender de una tarea incompleta. Cada historia enlaza sus
tareas con los criterios `USn-ACn` de `spec.md`.

## Phase 1: Setup (preparación compartida)

**Purpose**: Confirmar gobernanza y dejar una línea base reproducible antes de cambios.

- [x] T001 Verificar y registrar la aprobación explícita de `specs/mejoras/hu-05-administracion/spec.md` y `plan.md`; no iniciar tareas de implementación si la aprobación de la mejora posterior a Release 1 no está documentada (Refs: Constitution, plan.md Governance)
- [x] T002 Ejecutar los gates actuales de backend y frontend documentados en `README.md` y registrar resultados/fallos preexistentes en `specs/mejoras/hu-05-administracion/quickstart.md` (Refs: Constitution IV, plan.md Testing)

---

## Phase 2: Foundational (bloqueante)

**Purpose**: Preparar datos de prueba compartidos para distinguir cuentas ADMIN, ADVERTISER y visitas
anónimas sin incorporar cuentas privilegiadas a seeds de producto.

- [x] T003 Crear fixtures reutilizables de integración para administradores y anunciantes en `backend/tests/conftest.py`; asignar ADMIN solo mediante inserción controlada de test y no mediante `/auth/register` (Refs: US1-AC1–US1-AC4, Constitution II–IV)
- [x] T004 Añadir fixtures E2E aisladas en `backend/scripts/seed_hu05_e2e.py`, protegidas para base `_test`, que promuevan por acceso directo de test una cuenta registrada normalmente y no almacenen contraseñas ni creen admins en seeds compartidos; integrar en `backend/scripts/reset-e2e-database.ps1` (Refs: US1-AC1–US1-AC4, plan.md local provisioning)

**Checkpoint**: Las pruebas pueden representar cada rol sin credenciales por defecto ni privilegios
administrativos en datos de producto.

---

## Phase 3: User Story 1 - Acceso administrativo protegido (Priority: P1)

**Goal**: Incorporar rol ADMIN, bloquear el acceso no autorizado en API y SPA, y disponer de un
administrador local mediante promoción de una cuenta existente y una operación explícita de operador.

**Independent Test**: Probar sesiones anónima, ADVERTISER y ADMIN contra rutas/API admin y rutas SPA;
comprobar 401/403/permitido respectivamente. Registrar una cuenta normal y promoverla solo en
`environment=local`; confirmar que registro y perfil no pueden elevar roles.

### Tests for User Story 1

- [x] T005 [P] [US1] Añadir pruebas de migración `0007 → 0008` y de upgrade desde base vacía en `backend/tests/integration/test_database_foundation.py`; comprobar que cuentas preexistentes quedan en `ADVERTISER` (Refs: US1-AC4, FR-001–FR-003)
- [x] T006 [P] [US1] Añadir pruebas de autorización para sin sesión, sesión expirada/revocada, ADVERTISER, ADMIN y CSRF inválido en `backend/tests/integration/test_admin_access.py` (Refs: US1-AC1–US1-AC3, FR-003–FR-006)
- [x] T007 [P] [US1] Añadir pruebas de contrato/unidad en `backend/tests/contract/test_admin_access_api.py` y `backend/tests/unit/test_auth_schemas.py` para asegurar que `role` no es aceptado en registro ni actualización de perfil y que las respuestas autenticadas reflejan el rol del servidor (Refs: US1-AC4, FR-001–FR-003)
- [x] T008 [P] [US1] Añadir pruebas de `AdminDependency` y CLI en `backend/tests/unit/test_admin_access.py`; verificar promoción solo con `environment=local`, cuenta existente y confirmación interactiva, y rechazo en `test`/`production` o correo inexistente (Refs: US1-AC1, US1-AC4, FR-002–FR-005)
- [x] T009 [P] [US1] Añadir pruebas frontend de `RequireAdministrator` y rutas admin en `frontend/tests/unit/AdminAccess.test.tsx`; comprobar estado de carga, redirección anónima, rechazo de anunciante y acceso ADMIN (Refs: US1-AC1–US1-AC3, FR-004, FR-006)

### Implementation for User Story 1

- [x] T010 [US1] Crear `backend/migrations/versions/0008_administrator_role.py` con columna `advertisers.role`, default servidor `ADVERTISER` y constraint que permita únicamente `ADVERTISER` o `ADMIN`; conservar credenciales, sesiones e identidades existentes (Refs: US1-AC4, FR-001–FR-003)
- [x] T011 [US1] Añadir `AccountRole` y `Advertiser.role` en `backend/app/auth/models.py`; mantener `ADVERTISER` como default del modelo y no hacer que registro público pueda elegir el rol (Refs: US1-AC4, FR-001–FR-003)
- [x] T012 [US1] Actualizar `AdvertiserResponse`, login y `/auth/me` en `backend/app/auth/schemas.py` y `backend/app/auth/router.py` para exponer el rol persistido; mantener `RegisterRequest` y `ProfileUpdateRequest` sin campo role (Refs: US1-AC1, US1-AC4, FR-001–FR-003)
- [x] T013 [US1] Añadir una dependencia `AdminDependency` en `backend/app/auth/dependencies.py` que reutilice `AuthDependency`, responda 401 sin sesión y 403 si `AuthContext.advertiser.role != ADMIN` (Refs: US1-AC1–US1-AC3, FR-003–FR-006)
- [x] T014 [US1] Crear `backend/app/auth/admin_cli.py` para promover y opcionalmente degradar una cuenta existente por email; exigir `ANUNCIOSYA_ENVIRONMENT=local` y confirmación interactiva, no aceptar/imprimir contraseñas y fallar sin crear cuentas (Refs: US1-AC4, FR-002)
- [x] T015 [US1] Actualizar tipos y `SessionContext` en `frontend/src/features/auth/types.ts`, `frontend/src/features/auth/api.ts` y `frontend/src/features/auth/SessionContext.tsx` para conservar `role` de login y `/auth/me` como dato de presentación, sin usarlo para autorización de API (Refs: US1-AC1, FR-001–FR-004)
- [x] T016 [US1] Implementar `RequireAdministrator` en `frontend/src/app/guards.tsx` y ruta/contenedor admin en `frontend/src/app/AppRouter.tsx`; mantener las rutas públicas y de anunciante existentes, y dejar claro que el guard frontend no sustituye la autorización backend (Refs: US1-AC1–US1-AC3, FR-004, FR-006)

**Checkpoint**: Solo la cuenta promovida puede acceder al contenedor administrativo; ninguna interfaz o
solicitud de registro permite autoasignación.

---

## Phase 4: User Story 2 - Consultar, buscar y filtrar anuncios (Priority: P1)

**Goal**: Permitir al administrador autorizado consultar todos los anuncios almacenados con su estado,
buscar por texto y combinar filtros con paginación.

**Independent Test**: Como ADMIN, consultar anuncios de todos los propietarios y fuentes, buscar por
título/descripción y combinar estado, fuente, categoría y ubicación; comprobar resultados, paginación
y estado vacío. Como ADVERTISER/usuario anónimo, verificar denegación en endpoint y ruta directa.

### Tests for User Story 2

- [x] T017 [P] [US2] Añadir pruebas de contrato para listado y detalle admin en `backend/tests/contract/test_admin_ads_api.py` según `contracts/admin-advertisements.openapi.yaml`, incluidos query params, respuestas paginadas y errores 401/403/404/422 (Refs: US2-AC1–US2-AC5, FR-006–FR-010)
- [x] T018 [P] [US2] Añadir pruebas PostgreSQL en `backend/tests/integration/test_admin_ads.py` para anuncios ADVERTISER/DEMO y todos sus estados, búsqueda, filtros combinados, paginación, provincia/departamento inválidos y ausencia de campos de sesión/credenciales (Refs: US2-AC1–US2-AC5, FR-007–FR-010)
- [x] T019 [P] [US2] Añadir pruebas unitarias de filtros, límites de `q`, `page_size` y validación de provincia en `backend/tests/unit/test_admin_ad_schemas.py` (Refs: US2-AC2–US2-AC4, FR-008–FR-009)
- [x] T020 [P] [US2] Añadir pruebas frontend en `frontend/tests/unit/AdminAds.test.tsx` para listado, búsqueda, filtros combinables, paginación, estado vacío, errores y ruta solo ADMIN (Refs: US2-AC1–US2-AC5, FR-004, FR-006, FR-008–FR-009)

### Implementation for User Story 2

- [x] T021 [US2] Añadir esquemas `AdminAdResponse`, `AdminAdListResponse` y filtros en `backend/app/ads/schemas.py`; incluir anuncio, propietario mínimo, source/status, contactos necesarios para moderación y fechas sin exponer credenciales (Refs: US2-AC1, FR-007–FR-009)
- [x] T022 [US2] Implementar consulta administrativa en `AdRepository` de `backend/app/ads/repository.py` con búsqueda parametrizada de título/descripción, filtros status/source/category/location, conteo y orden estable `created_at DESC, id DESC` (Refs: US2-AC1–US2-AC4, FR-007–FR-010)
- [x] T023 [US2] Implementar validación de filtros y servicio paginado en `backend/app/ads/service.py`; validar que province pertenezca a department y acotar `q` a 120 caracteres y `page_size` a 1–20 (Refs: US2-AC2–US2-AC4, FR-008–FR-009)
- [x] T024 [US2] Crear `backend/app/ads/admin_router.py` con `GET /admin/ads` y `GET /admin/ads/{ad_id}`, protegidos por `AdminDependency`, y registrar el router en `backend/app/api/v1/router.py` (Refs: US2-AC1, US2-AC5, FR-003, FR-006–FR-010)
- [x] T025 [US2] Crear `frontend/src/features/admin/types.ts` y `frontend/src/features/admin/api.ts` para tipar listado, filtros y detalle y llamar solo al API REST compartido (Refs: US2-AC1–US2-AC4, FR-007–FR-009)
- [x] T026 [US2] Crear `frontend/src/features/admin/AdminAdsPage.tsx`, `AdminAdCard.tsx` y `AdminAdDetailPage.tsx` con búsqueda, filtros, paginación y estados de carga/error/vacío, usando rutas bajo `RequireAdministrator` en `frontend/src/app/AppRouter.tsx` (Refs: US2-AC1–US2-AC5, FR-004, FR-007–FR-009)

**Checkpoint**: El panel administrativo es de solo lectura, encuentra anuncios con filtros y no revela
información de seguridad.

---

## Phase 5: User Story 3 - Retirar anuncios con motivo y auditoría básica (Priority: P1)

**Goal**: Permitir que un administrador retire un anuncio tras identificarlo, confirmar y enviar un
motivo; ocultarlo de la experiencia pública y conservar la decisión.

**Independent Test**: Retirar como ADMIN un anuncio público y uno borrador; confirmar estado,
motivo/actor/fecha persistidos, conservación del anuncio y pagos, ausencia en búsqueda/detalle
públicos, y rechazo de cancelación, motivo inválido, no ADMIN, repetición y concurrencia.

### Tests for User Story 3

- [x] T027 [P] [US3] Añadir pruebas de migración `0008 → 0009 → 0010` y desde base vacía en `backend/tests/integration/test_database_foundation.py`; verificar enum, constraints, FKs, downgrade seguro y preservación de anuncios/pagos históricos (Refs: US3-AC3–US3-AC6, FR-014–FR-017, FR-020–FR-022)
- [x] T028 [P] [US3] Añadir pruebas de contrato del request `reason` y respuesta de retiro en `backend/tests/contract/test_admin_ads_api.py`; verificar `extra=forbid`, 1–1.000 caracteres y errores 401/403/404/409/422 (Refs: US3-AC1, US3-AC3, US3-AC5–US3-AC7, FR-005, FR-012–FR-015, FR-021–FR-023)
- [x] T029 [P] [US3] Añadir pruebas PostgreSQL en `backend/tests/integration/test_admin_ads.py` para retiro DRAFT/PUBLIC/DEMO, atomicidad/rollback, actor autenticado, timestamp, motivo, repetición y dos retiros concurrentes (Refs: US3-AC2–US3-AC7, FR-011–FR-015, FR-021–FR-023)
- [x] T030 [P] [US3] Añadir pruebas de regresión en `backend/tests/integration/test_public_ads.py` y `backend/tests/integration/test_advertiser_ads.py` para ausencia pública, detalle no disponible, conservación del dueño y rechazo de republicación HU-04 (Refs: US3-AC3–US3-AC6, FR-016–FR-020, FR-026–FR-028)
- [x] T031 [P] [US3] Añadir pruebas de UI en `frontend/tests/unit/AdminAds.test.tsx` para diálogo con anuncio identificado, motivo obligatorio, cancelar, doble envío bloqueado, error y éxito accesibles (Refs: US3-AC1–US3-AC7, FR-012–FR-015, FR-023, FR-025)

### Implementation for User Story 3

- [x] T032 [US3] Crear `backend/migrations/versions/0009_retired_ad_status.py` después de `0008_administrator_role.py`; añadir `RETIRED` a `ad_status` en una revisión independiente sin consumir el nuevo enum en la misma revisión (Refs: US3-AC3, FR-014, FR-020)
- [x] T033 [US3] Crear `backend/migrations/versions/0010_ad_retirement.py` después de `0009_retired_ad_status.py`; añadir `removal_reason` de 1–1.000 caracteres, `retired_at TIMESTAMPTZ`, `retired_by_administrator_id` FK con `ON DELETE RESTRICT`, constraints de metadata y ampliar `release1_visibility`, sin backfill (Refs: US3-AC3, US3-AC6, FR-013–FR-015, FR-020–FR-022)
- [x] T034 [US3] Añadir `AdStatus.RETIRED` y campos de decisión en `backend/app/ads/models.py`; mantener intactos owner/content/published_at/pagos y asegurar consistencia status-metadata (Refs: US3-AC3–US3-AC6, FR-014–FR-015, FR-020–FR-021)
- [x] T035 [US3] Añadir `RetireAdRequest` con motivo recortado de 1–1.000 caracteres y respuesta administrativa con metadata de retiro en `backend/app/ads/schemas.py`; rechazar campos extra del cliente (Refs: US3-AC1, US3-AC3, US3-AC7, FR-012–FR-015, FR-021)
- [x] T036 [US3] Añadir bloqueo de anuncio, escritura de `RETIRED`/motivo/actor/instante y rollback transaccional a `AdRepository` y servicio en `backend/app/ads/repository.py` y `backend/app/ads/service.py`; derivar actor del contexto ADMIN y rechazar estado terminal/repetido (Refs: US3-AC3, US3-AC5–US3-AC7, FR-011, FR-014–FR-015, FR-021–FR-023)
- [x] T037 [US3] Añadir `POST /admin/ads/{ad_id}/retire` a `backend/app/ads/admin_router.py` con `AdminDependency`, `CsrfDependency`, envelope de errores y códigos del contrato en `contracts/admin-advertisements.openapi.yaml` (Refs: US3-AC1–US3-AC7, FR-003, FR-005, FR-012–FR-015, FR-021–FR-023)
- [x] T038 [US3] Crear `frontend/src/features/admin/RetireAdDialog.tsx` y conectar confirmación/motivo/cancelación desde `frontend/src/features/admin/AdminAdDetailPage.tsx`; mostrar resultado y conflicto sin falsos éxitos (Refs: US3-AC1–US3-AC7, FR-012–FR-015, FR-021–FR-025)

**Checkpoint**: El retiro es una única transición atómica, persiste la decisión original y cualquier
consulta pública posterior excluye el anuncio. HU-04 no tiene aprobación previa.

---

## Phase 6: User Story 4 - El anunciante consulta el retiro y su motivo (Priority: P1)

**Goal**: Mostrar al propietario estado y motivo en su espacio privado y retirar acciones que podrían
editar, borrar o publicar anuncios retirados.

**Independent Test**: Tras retirar un anuncio, consultarlo como propietario y como otro anunciante;
el propietario ve estado/motivo sin acciones incompatibles, mientras la otra cuenta no obtiene el
detalle ni el motivo.

### Tests for User Story 4

- [x] T039 [P] [US4] Añadir pruebas de integración en `backend/tests/integration/test_advertiser_ads.py` para motivo visible solo al propietario, anuncio conservado en lista/detalle privado y anuncio ajeno/inexistente no disponible (Refs: US4-AC1–US4-AC4, FR-018–FR-020, FR-024)
- [x] T040 [P] [US4] Añadir pruebas unitarias en `frontend/tests/unit/AdvertiserAds.test.tsx` para badge RETIRED, motivo, ocultamiento de editar/eliminar/publicar y errores de carga (Refs: US4-AC1–US4-AC4, FR-018–FR-019, FR-024–FR-025)

### Implementation for User Story 4

- [x] T041 [US4] Ampliar `PrivateAdResponse` y serialización en `backend/app/ads/schemas.py` con `retired_at` y `removal_reason` nullable; exponerlos solo desde consultas privadas acotadas al dueño en `backend/app/ads/repository.py` y `backend/app/ads/router.py` (Refs: US4-AC1–US4-AC4, FR-018–FR-020, FR-024)
- [x] T042 [US4] Actualizar `frontend/src/features/advertiser/types.ts`, `MyAdCard.tsx` y `MyAdsPage.tsx` para mostrar estado RETIRED y el motivo al dueño y retirar acciones de editar, eliminar y activar (Refs: US4-AC1–US4-AC4, FR-018–FR-019, FR-024–FR-025)

**Checkpoint**: El dueño reconoce el retiro y su motivo; ninguna otra cuenta puede leer esa
información ni usar acciones no admitidas.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Verificar accesibilidad, regresión, documentación y gates constitucionales en toda HU-05.

- [x] T043 [P] Añadir flujo E2E en `frontend/tests/e2e/admin-advertisement-flow.spec.ts` con login admin, búsqueda/filtros, retiro con motivo, consulta pública no disponible, motivo visible al dueño y denegación a anunciante (Refs: US1-AC1–US1-AC4, US2-AC1–US2-AC5, US3-AC1–US3-AC7, US4-AC1–US4-AC4)
- [x] T044 Extender `backend/scripts/seed_hu05_e2e.py` y `frontend/tests/e2e/admin-advertisement-flow.spec.ts` para validar fixtures repetibles solo en base `_test` y roles no privilegiados en seeds de desarrollo compartidos (Refs: US1-AC4, Constitution II, plan.md local provisioning)
- [x] T045 [P] Actualizar `README.md` con rutas admin, matriz de acceso y pasos seguros de provisión local sin credenciales predefinidas; mantener explícito que moderación no pertenece a Release 1 hasta su aprobación (Refs: US1-AC1–US1-AC4, US2-AC1, US3-AC3, Constitution Product Boundaries)
- [x] T046 Revisar `specs/mejoras/hu-05-administracion/contracts/admin-advertisements.openapi.yaml` contra rutas/esquemas implementados y registrar en `specs/mejoras/hu-05-administracion/quickstart.md` comandos y resultados reales de migración, pruebas backend/frontend y Playwright (Refs: US1-AC1–US1-AC4, US2-AC1–US2-AC5, US3-AC1–US3-AC7, US4-AC1–US4-AC4)
- [x] T047 Ejecutar gate final desde `backend/` (`uv run alembic check`, `uv run ruff check .`, `uv run pytest -q`) y `frontend/` (`npm run typecheck`, `npm test`, `npm run build`, `npm run test:e2e`); comprobar teclado, axe y overflow en escritorio/tableta/móvil (Refs: FR-025–FR-028, SC-001–SC-008)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No depende de cambios; aprobación formal es una barrera para implementar.
- **Foundational (Phase 2)**: Depende de setup; prepara fixtures aisladas que no conceden privilegios en producción.
- **US1 (Phase 3)**: Depende de Phase 2; implementa y prueba identidad/rol/admin guard.
- **US2 (Phase 4)**: Depende de US1 para contar con rol y rutas protegidas; obtiene la consulta administrativa.
- **US3 (Phase 5)**: Depende de US1 y reutiliza el detalle/listado de US2 para acción y confirmación en UI.
- **US4 (Phase 6)**: Depende del estado y metadata producidos por US3.
- **Polish (Phase 7)**: Depende de las historias que se quieran liberar; HU-05 completa requiere US1–US4.

### User Story Dependencies

- **US1 (P1)**: primera historia ejecutable tras la fase fundacional; permite autenticación y autorización admin.
- **US2 (P1)**: requiere US1 para una experiencia administrativa accesible; puede probar repositorio/contrato en paralelo con partes de UI una vez fijado el contrato.
- **US3 (P1)**: su operación de backend depende de US1; UI depende del listado/detalle de US2. No puede liberar gestión completa sin confirmación, motivo y pruebas públicas.
- **US4 (P1)**: depende de que US3 persista `RETIRED` y su razón; es necesaria para completar la comunicación al propietario.

### Parallel Opportunities

- En US1, T005–T009 son tareas de pruebas independientes en archivos distintos; T010/T011 pueden trabajarse en paralelo si la definición de rol/constraint se acuerda, y T015 puede avanzar en frontend mientras backend implementa el rol.
- En US2, T017–T020 son pruebas separables por contrato, integración, schema y UI. Tras definir los esquemas, cliente frontend (T025) puede avanzar en paralelo con la consulta de repositorio/servicio.
- En US3, T027–T031 son pruebas paralelizables. Migraciones T032 y T033 siguen orden estricto; UI de diálogo puede diseñarse en paralelo con servicio una vez acordado el contrato.
- En US4, pruebas backend/frontend T039–T040 son independientes; implementación de serialización/consulta y presentación se pueden dividir por aplicación.
- En Polish, documentación y E2E pueden elaborarse en paralelo con revisión de contrato, pero el gate final T047 depende de todos los cambios.

## Parallel Example: User Story 2

```text
Tras acordar el contrato de consulta:
Task: T017 pruebas de contrato en backend/tests/contract/test_admin_ads_api.py
Task: T018 pruebas PostgreSQL en backend/tests/integration/test_admin_ads.py
Task: T019 validación de filtros en backend/tests/unit/test_admin_ad_schemas.py
Task: T020 UI de listado en frontend/tests/unit/AdminAds.test.tsx

Luego, una vez definidos AdminAdListResponse y filtros:
Task: T022 consulta en backend/app/ads/repository.py
Task: T025 cliente REST en frontend/src/features/admin/api.ts
```

## Implementation Strategy

### MVP incremental

1. Completar Phase 1 y Phase 2 y confirmar la aprobación formal.
2. Completar US1: solo un administrador local autenticado puede alcanzar el área protegida.
3. Completar US2: el administrador encuentra y consulta anuncios sin alterar datos.
4. Completar US3: retiro confirmado conserva actor/motivo/fecha y excluye el anuncio del público.
5. Completar US4 antes de considerar HU-05 completa: el propietario puede ver el estado y razón.

La primera demostración funcional puede usar US1–US3 para el retiro administrativo. No se debe
considerar la HU completa ni liberar el cambio hasta cerrar US4, la regresión y los gates de Polish.

### Strategy Notes

- Las tareas de prueba se ejecutan antes de sus implementaciones y deben demostrar el fallo esperado.
- Las migraciones siguen estrictamente `0007 → 0008 → 0009 → 0010`; `0009` solo introduce el enum.
- No incluir aprobación previa a publicar, cuentas admin predeterminadas, restauración ni pagos reales.
- No crear historial genérico ni cambios de datos que no aparezcan en `spec.md` o `plan.md`.
