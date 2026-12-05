---

description: "Tareas de implementación para HU-10 Actualización de perfil y datos de contacto"
---

# Tasks: HU-10 Actualización de perfil y datos de contacto

**Input**: Documentos de diseño de `specs/release-2/hu-10-perfil/`

**Prerequisites**: `spec.md`, `plan.md`, `research.md`, `data-model.md`,
`contracts/advertiser-profile.openapi.yaml`, `quickstart.md`

**Tests**: Incluidas según los principios I, II y IV de la constitución, los escenarios de la
especificación y la estrategia de pruebas del plan.

**Organization**: Tareas agrupadas por las tres historias P1; la migración y el modelo son
fundacionales. El correo de acceso no se modifica y los contactos de anuncios permanecen aislados.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede ejecutarse en paralelo porque no comparte archivos ni depende de una tarea pendiente.
- **[Story]**: Historia de usuario cubierta por la tarea.
- **Refs**: Escenarios de aceptación, requisitos funcionales o criterios de éxito cubiertos.

## Acceptance Scenario Aliases

- **US1-AC1**: perfil propio autenticado muestra nombre, contactos y correo de acceso de solo lectura.
- **US1-AC2**: sesión ausente o expirada no muestra datos y solicita autenticación.
- **US1-AC3**: no se puede consultar el perfil de otra cuenta.
- **US2-AC1**: formulario de perfil precarga los valores guardados.
- **US2-AC2**: datos válidos se guardan y muestran confirmación.
- **US2-AC3**: cambiar perfil no modifica contactos de anuncios existentes.
- **US2-AC4**: cancelar no persiste cambios.
- **US3-AC1**: nombre o ausencia de contacto válido produce errores por campo y no guarda.
- **US3-AC2**: teléfono/correo con formato inválido se rechaza con error de campo.
- **US3-AC3**: error de validación o persistencia conserva entradas, datos guardados y evita éxito falso.
- **US3-AC4**: correo de login, contraseña, ID y titular no se pueden cambiar mediante el perfil.

---

## Phase 1: Setup and Baseline

**Purpose**: Registrar el estado de las pruebas actuales de autenticación y migraciones antes de
ampliar la cuenta.

- [x] T001 Ejecutar `uv run pytest tests/contract/test_auth_api.py tests/integration/test_auth_persistence.py -q` desde `backend/`, `npm test -- --run tests/unit/App.auth.test.tsx` desde `frontend/` y `uv run alembic check` desde `backend/`; anotar fallos preexistentes en `specs/release-2/hu-10-perfil/quickstart.md` (Refs: FR-017, SC-007)

**Checkpoint**: Baseline de autenticación y esquema documentada antes del cambio de cuenta.

---

## Phase 2: Foundational — Datos de perfil y migración

**Purpose**: Crear almacenamiento compatible con cuentas previas; bloquea la lectura y actualización
de perfil.

**CRITICAL**: Completar migración y modelo antes de los endpoints o la UI.

- [x] T002 [P] Añadir prueba de integración en `backend/tests/integration/test_advertiser_profile.py` que cree una cuenta existente, aplique la migración y compruebe que `profile_name`, `profile_phone` y `profile_contact_email` quedan en `NULL` sin alterar `email`, `password_hash`, sesiones ni anuncios (Refs: FR-017, BR-006; SC-005, SC-007)
- [x] T003 [P] Añadir prueba unitaria de modelo en `backend/tests/unit/test_profile_schemas.py` que verifique los nombres y tipos esperados de `Advertiser.email`, `profile_name`, `profile_phone`, `profile_contact_email` y `updated_at` sin requerir que campos de perfil sean `NOT NULL` para cuentas heredadas (Refs: FR-004, FR-005, FR-012, FR-014)
- [x] T004 [P] Extender `Advertiser` en `backend/app/auth/models.py` con `profile_name` nullable de máximo 120 caracteres, `profile_phone` nullable de máximo 32 y `profile_contact_email` nullable de máximo 320; mantener `email` único e inmutable y conservar `updated_at` para versionado (Refs: FR-004, FR-006, FR-007, FR-012, FR-014; SC-007)
- [x] T005 [P] Crear `backend/migrations/versions/0006_advertiser_profile.py` después de `0005` con las tres columnas de perfil nullable para soportar cuentas anteriores; no copiar `email` ni datos `Ad.contact_*`, no modificar `sessions` o `ads` y no añadir unicidad al correo de contacto (Refs: FR-014, FR-017; SC-005, SC-007)
- [x] T006 Verificar upgrade/downgrade de `0006_advertiser_profile.py` desde una base vacía y una base en `0005`, y ejecutar `uv run alembic check` desde `backend/`; confirmar que las cuentas anteriores siguen siendo legibles y no hay drift de esquema (Refs: FR-017; SC-005, SC-007)

**Checkpoint**: Los campos existen en PostgreSQL y ORM; cuentas previas continúan válidas y sin datos inventados.

---

## Phase 3: User Story 1 — Consultar el perfil propio (Priority: P1)

**Goal**: Un anunciante autenticado consulta únicamente su perfil, incluidos datos pendientes de
cuentas antiguas, sin exponer correo de acceso como campo editable.

**Independent Test**: Consultar el perfil con sesión válida y comprobar valores propios y correo de
login de solo lectura; sin sesión redirigir a autenticación y no devolver perfil.

### Tests for User Story 1

- [x] T007 [P] [US1] Añadir pruebas de contrato para `GET /api/v1/advertiser/profile` en `backend/tests/contract/test_advertiser_profile_api.py`: respuesta `200` incluye `id`, `login_email`, campos de perfil nullable y `updated_at`, y excluye `password_hash` y datos de sesión (Refs: US1-AC1, FR-001, FR-002, FR-012, FR-013)
- [x] T008 [P] [US1] Añadir pruebas de integración en `backend/tests/integration/test_advertiser_profile.py` para lectura autenticada del propio perfil, cuenta antigua con campos `NULL`, sesión ausente/expirada (`401`) y aislamiento entre dos anunciantes (Refs: US1-AC1, US1-AC2, US1-AC3, FR-001, FR-011; SC-002, SC-003)
- [x] T009 [P] [US1] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserProfile.test.tsx` para ruta privada, carga, campos precargados, correo de login de solo lectura y redirección anónima sin mostrar datos (Refs: US1-AC1, US1-AC2, FR-001, FR-003, FR-012, FR-018)

### Backend implementation

- [x] T010 [US1] Crear `AdvertiserProfileResponse` en `backend/app/auth/profile_schemas.py` con `id`, `login_email` solo lectura, los tres campos de perfil nullable y `updated_at`; no cambiar `AdvertiserResponse` de registro/login/`/auth/me` (Refs: US1-AC1, FR-001, FR-012, FR-013)
- [x] T011 [US1] Implementar lectura del anunciante por ID de sesión en `backend/app/auth/repository.py` o reutilizar el `AuthContext` autenticado, y crear la serialización de consulta en `backend/app/auth/profile_service.py` sin aceptar ID del cliente (Refs: US1-AC1, US1-AC3, FR-001, FR-011, BR-001)
- [x] T012 [US1] Crear `GET /advertiser/profile` en `backend/app/auth/profile_router.py` con `AuthDependency`, respuesta `200` y registro del router en `backend/app/api/v1/router.py`; no añadir parámetro de anunciante en path o query (Refs: US1-AC1, US1-AC2, US1-AC3, FR-001, FR-011)

### Frontend implementation

- [x] T013 [US1] Crear `profile-types.ts` y `profile-api.ts` en `frontend/src/features/advertiser/` con el tipo de perfil nullable y método `profileApi.get()` mediante el cliente HTTP común (Refs: US1-AC1, FR-001, FR-003)
- [x] T014 [US1] Crear `AdvertiserProfilePage.tsx` en `frontend/src/features/advertiser/` con carga inicial mediante `LoadingState`, visualización de datos actuales/null pendientes y correo de inicio de sesión como texto no editable (Refs: US1-AC1, FR-003, FR-012, FR-018)
- [x] T015 [US1] Añadir la ruta `/anunciante/perfil` bajo `RequireAdvertiser` en `frontend/src/app/AppRouter.tsx` y el enlace accesible “Mi perfil” a la navegación de `AdvertiserLayout` en `frontend/src/app/layouts.tsx` (Refs: US1-AC1, US1-AC2, FR-001, FR-018)

### Story verification

- [x] T016 [US1] Ejecutar pruebas de contrato/integración de perfil en `backend/tests/contract/test_advertiser_profile_api.py` y `backend/tests/integration/test_advertiser_profile.py`, y pruebas frontend de `frontend/tests/unit/AdvertiserProfile.test.tsx`; verificar perfil propio, lectura null heredada y denegación anónima/ajena (Refs: US1-AC1, US1-AC2, US1-AC3; SC-002, SC-003)

**Checkpoint**: La consulta privada de perfil funciona sin modificar los contratos de autenticación.

---

## Phase 4: User Story 2 — Actualizar datos de perfil y contacto (Priority: P1)

**Goal**: El titular puede guardar su nombre y medios generales de contacto, cancelar sin escritura y
mantener inalterados los contactos de cada anuncio.

**Independent Test**: Abrir el perfil propio con datos precargados, cambiar valores válidos, guardar,
recargar y verificar persistencia del perfil y ausencia de cambios en anuncios.

### Tests for User Story 2

- [x] T017 [P] [US2] Añadir prueba de integración en `backend/tests/integration/test_advertiser_profile.py` que actualice un perfil existente autenticado y compruebe persistencia, mismo ID/titular, cuenta y sesiones intactas, y contactos `Ad` sin cambios (Refs: US2-AC1, US2-AC2, US2-AC3, FR-009, FR-014, FR-016; SC-001, SC-005)
- [x] T018 [P] [US2] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserProfile.test.tsx` para precarga, edición, envío exitoso, mensaje de éxito, valores actualizados y cancelación sin `PUT` (Refs: US2-AC1, US2-AC2, US2-AC4, FR-003, FR-009, FR-015)

### Backend implementation

- [x] T019 [US2] Añadir `AdvertiserProfileUpdate` en `backend/app/auth/profile_schemas.py` con `profile_name`, propiedades nullable `profile_phone`/`profile_contact_email` y `expected_updated_at`; configurar `extra="forbid"` y no aceptar `email`, `login_email`, `id`, `advertiser_id`, contraseña o sesión (Refs: US2-AC2, FR-009, FR-011, FR-012, FR-013)
- [x] T020 [US2] Añadir a `AdvertiserRepository` en `backend/app/auth/repository.py` una operación para bloquear y devolver únicamente la fila `Advertiser` identificada por la sesión, sin consulta por ID recibido del cliente (Refs: US2-AC2, FR-011, BR-001)
- [x] T021 [US2] Implementar actualización de los tres campos de perfil permitidos en `backend/app/auth/profile_service.py`, comparar `expected_updated_at` con `updated_at` bajo bloqueo y no mutar credenciales, titular ni anuncios (Refs: US2-AC2, US2-AC3, FR-009, FR-014, FR-016; SC-005)
- [x] T022 [US2] Añadir `PUT /advertiser/profile` en `backend/app/auth/profile_router.py` con `AuthDependency`, `CsrfDependency`, commit solo en éxito y rollback en errores conocidos; responder `200` con `AdvertiserProfileResponse` (Refs: US2-AC2, US2-AC3, US2-AC4, FR-009, FR-011, FR-016)

### Frontend implementation

- [x] T023 [US2] Añadir `profileApi.update()` en `frontend/src/features/advertiser/profile-api.ts` usando `PUT`, cuerpo completo de perfil y `expected_updated_at`, sin enviar correo login ni datos de titular (Refs: US2-AC2, FR-009, FR-011, FR-012, FR-013)
- [x] T024 [US2] Completar el formulario editable en `frontend/src/features/advertiser/AdvertiserProfilePage.tsx` con valores precargados, estado de envío, botones Guardar/Cancelar y confirmación accesible tras respuesta exitosa (Refs: US2-AC1, US2-AC2, US2-AC4, FR-003, FR-009, FR-015, FR-018)

### Story verification

- [x] T025 [US2] Ejecutar `backend/tests/integration/test_advertiser_profile.py` y `frontend/tests/unit/AdvertiserProfile.test.tsx`; comprobar actualización persistida, cancelación sin escritura y contactos de anuncios inalterados (Refs: US2-AC1, US2-AC2, US2-AC3, US2-AC4; SC-001, SC-005)

**Checkpoint**: El perfil se actualiza sin cambiar las credenciales ni los contactos específicos de anuncios.

---

## Phase 5: User Story 3 — Validar datos y proteger la cuenta (Priority: P1)

**Goal**: Rechazar datos inválidos, solicitudes no autorizadas y versiones desactualizadas sin
guardar parcialmente ni producir mensajes de éxito falsos.

**Independent Test**: Probar nombre/teléfono/correo inválidos, falta de medios, CSRF ausente, sesión
anónima, campos protegidos y versión obsoleta; verificar errores específicos y datos persistidos
intactos.

### Tests for User Story 3

- [x] T026 [P] [US3] Añadir pruebas unitarias en `backend/tests/unit/test_profile_schemas.py` para nombre vacío/espacios y límites de 1–120, teléfono de 7–20 dígitos y normalización, correo inválido/normalizado, al menos un contacto, fecha con zona y rechazo de campos extra (Refs: US3-AC1, US3-AC2, US3-AC4, FR-004, FR-005, FR-006, FR-007, FR-012, FR-013)
- [x] T027 [P] [US3] Añadir pruebas de integración en `backend/tests/integration/test_advertiser_profile.py` para `PUT` sin sesión (`401`), CSRF inválido (`403`), solicitud inválida (`422`), `profile_conflict` (`409`), campos de cuenta manipulados y falla de persistencia (`500` con rollback) (Refs: US3-AC1, US3-AC3, US3-AC4, FR-008, FR-010, FR-011, FR-012, FR-013, FR-016; SC-002, SC-003, SC-006, SC-007)
- [x] T028 [P] [US3] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserProfile.test.tsx` para errores por campo que conservan entradas, error `409` con aviso de recarga, error `500` recuperable, CSRF/session failure y ausencia de campos de credenciales editables (Refs: US3-AC1, US3-AC2, US3-AC3, US3-AC4, FR-008, FR-010, FR-012, FR-013)

### Backend validation and authorization

- [x] T029 [US3] Implementar en `backend/app/auth/profile_schemas.py` recorte del nombre de 1–120 caracteres, teléfono normalizado con 7–20 dígitos, correo de contacto válido/normalizado y regla cruzada de al menos un contacto; dejar opcionales individualmente teléfono y correo (Refs: US3-AC1, US3-AC2, FR-004, FR-005, FR-006, FR-007, BR-003, BR-004)
- [x] T030 [US3] Mapear errores de validación a `422 validation_error` y versión obsoleta a `409 profile_conflict` en `backend/app/auth/profile_router.py`; garantizar rollback y no aceptar campos extra ni datos de autenticación (Refs: US3-AC1, US3-AC3, US3-AC4, FR-008, FR-010, FR-012, FR-013, FR-016)
- [x] T031 [US3] Confirmar en `backend/app/auth/profile_service.py` que una excepción durante persistencia no confirma campos parciales y que el identificador/titular se deriva exclusivamente de la sesión (Refs: US3-AC3, US3-AC4, FR-010, FR-011, FR-016; SC-003, SC-006, SC-007)

### Frontend error handling

- [x] T032 [US3] Añadir a `frontend/src/features/advertiser/AdvertiserProfilePage.tsx` errores de campo `422`, conservación de valores, error recuperable de red/`500`, tratamiento de `409 profile_conflict` que solicita recargar y bloqueo de doble envío sin éxito falso (Refs: US3-AC1, US3-AC2, US3-AC3, FR-008, FR-010)
- [x] T033 [US3] Confirmar en `frontend/src/features/advertiser/AdvertiserProfilePage.tsx` que el correo de login se representa solo como lectura y que el payload del `PUT` contiene exclusivamente campos de perfil y versión (Refs: US3-AC4, FR-012, FR-013; SC-007)

### Story verification

- [x] T034 [US3] Ejecutar pruebas unitarias `backend/tests/unit/test_profile_schemas.py`, integración `backend/tests/integration/test_advertiser_profile.py` y UI `frontend/tests/unit/AdvertiserProfile.test.tsx`; verificar errores por campo, autorización, conflicto, rollback y persistencia intacta (Refs: US3-AC1, US3-AC2, US3-AC3, US3-AC4; SC-002, SC-003, SC-004, SC-006, SC-007)

**Checkpoint**: Validaciones de negocio y seguridad se aplican en servidor y cliente sin debilitar la autenticación.

---

## Phase 6: Integration, Accessibility and Regression

**Purpose**: Verificar el recorrido completo en viewports objetivo y preservar las funciones
existentes.

- [x] T035 [P] Crear fixture de cuenta con perfil incompleto/completo en `backend/scripts/seed_hu10_e2e.py`, idempotente y protegida para ejecutarse únicamente contra base `_test`; conectarla a `backend/scripts/reset-e2e-database.ps1` sin modificar seeds de producto (Refs: US1-AC1, US2-AC1, FR-017; SC-001, SC-007)
- [x] T036 Crear `frontend/tests/e2e/advertiser-profile-flow.spec.ts` para login → “Mi perfil” → precarga → editar → guardar → confirmación → recarga y persistencia; verificar perfil ajeno no consultable y contactos de anuncios intactos (Refs: US1-AC1, US1-AC2, US1-AC3, US2-AC1, US2-AC2, US2-AC3, US2-AC4, FR-001, FR-009, FR-014, FR-015)
- [x] T037 Añadir al flujo `frontend/tests/e2e/advertiser-profile-flow.spec.ts` recorrido por teclado, axe y ausencia de overflow en escritorio, móvil y tableta; verificar “Mi perfil” accesible desde la navegación privada (Refs: FR-018; SC-008)
- [x] T038 [P] Actualizar `README.md` para documentar la página privada “Mi perfil”, campos generales separados de anuncios, correo de acceso no editable y nueva migración (Refs: FR-012, FR-014, FR-017)
- [x] T039 Ejecutar el gate final: desde `backend/`, `uv run pytest -q`, `uv run ruff check .` y `uv run alembic check`; desde `frontend/`, `npm test`, `npm run typecheck`, `npm run build` y `npm run test:e2e`; registrar resultados en `specs/release-2/hu-10-perfil/quickstart.md` (Refs: FR-017, FR-018; SC-005, SC-008)
- [x] T040 Revisar `specs/release-2/hu-10-perfil/contracts/advertiser-profile.openapi.yaml` contra el comportamiento implementado y verificar con `backend/migrations/versions/0006_advertiser_profile.py` que no cambian correo de acceso, sesiones, contactos de anuncio ni visibilidad pública (Refs: FR-011, FR-012, FR-014, FR-017; SC-003, SC-005, SC-007)

**Final Checkpoint**: El titular puede mantener su perfil privado; autenticación, anuncios y contactos
publicados conservan sus reglas actuales.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Phase 1 — Setup**: sin dependencias; documenta el baseline.
- **Phase 2 — Foundational**: depende de T001 y bloquea todas las historias. T002/T003 son pruebas
  previas; T004/T005 implementan modelado y migración; T006 verifica compatibilidad.
- **Phase 3 — US1**: depende de T006; entrega lectura propia, ruta privada y datos precargados.
- **Phase 4 — US2**: depende de US1 para reutilizar el recurso, tipos y pantalla de perfil; añade
  persistencia de actualización.
- **Phase 5 — US3**: depende de US2 para endurecer el `PUT`, la validación y los estados de error.
  No considerar HU-10 lista para despliegue hasta completar esta fase.
- **Phase 6 — Integration**: depende de US1–US3; T038 puede realizarse en paralelo con la fixture
  E2E y el flujo cuando los contratos ya estén estables; T039/T040 cierran la entrega.

### User Story Dependencies

```text
Setup → Datos/migración → US1 (leer perfil propio)
                              ↓
                       US2 (editar perfil)
                              ↓
                       US3 (validación y seguridad)
                              ↓
                 E2E, accesibilidad y regresión
```

- **US1 (P1)**: primera entrega verificable de perfil privado precargado.
- **US2 (P1)**: depende del recurso y vista perfil de US1 para guardar/cancelar cambios.
- **US3 (P1)**: refuerza la escritura de US2; es obligatorio para una entrega segura del MVP.

### Within Each User Story

1. Añadir pruebas de contrato, integración y UI que definan los resultados esperados.
2. Implementar esquema/modelo y persistencia antes de servicio y endpoints.
3. Derivar titular desde sesión; nunca aceptar identificadores de propiedad del cliente.
4. Implementar cliente REST antes de conectar la página y navegación.
5. Verificar error paths y aislamiento antes de marcar una historia completa.

---

## Parallel Execution Examples

### Foundational

```text
T002: prueba de compatibilidad de migración en backend/tests/integration/test_advertiser_profile.py
T003: prueba de modelo/esquema en backend/tests/unit/test_profile_schemas.py

Después de ambas pruebas:
T004: modelo Advertiser
T005: migración Alembic (pueden avanzar en paralelo en archivos distintos)
T006: verificación de migración espera a T004 y T005
```

### User Story 1

```text
T007: contrato backend en backend/tests/contract/test_advertiser_profile_api.py
T008: integración PostgreSQL en backend/tests/integration/test_advertiser_profile.py
T009: UI en frontend/tests/unit/AdvertiserProfile.test.tsx

Después:
T010–T012: schema, lectura/servicio y endpoint backend, en orden
T013–T015: API, página y navegación frontend, en orden según uso del tipo/recurso
```

### User Story 2

```text
T017: integración backend de escritura y no propagación a anuncios
T018: UI de precarga, éxito y cancelación

Después:
T019–T022: esquema, repositorio, servicio y PUT backend
T023–T024: cliente PUT y formulario frontend
```

### User Story 3

```text
T026: validación unitaria backend
T027: autorización/rollback/conflicto de integración
T028: errores de formulario frontend

Después:
T029–T031: validación, mapeo y atomicidad backend
T032–T033: recuperación y límite de campos de perfil frontend
```

---

## Implementation Strategy

### MVP

Como las tres historias son P1 y el guardado no es seguro sin validar autorización y datos, el MVP
incluye **US1 + US2 + US3**:

1. Completar setup, migración compatible y modelo.
2. Entregar lectura autenticada del perfil y navegación privada (US1).
3. Entregar guardado/cancelación de perfil (US2).
4. Completar validaciones, CSRF, aislamiento, conflicto y rollback (US3) antes de habilitar la
   escritura como lista para despliegue.

### Incremental delivery

1. **Foundation + US1**: cuenta propia puede consultar valores precargados.
2. **US2**: titular actualiza campos válidos y confirma; no desplegar sin US3.
3. **US3**: autorización, validación, errores y concurrencia completan el MVP seguro.
4. **Integration**: E2E, responsive, accesibilidad y regresión.

## Notes

- Cada tarea sigue `- [ ] Tnnn [P opcional] [USn opcional] descripción con ruta exacta`.
- `[P]` se usa solo cuando archivos y dependencias permiten trabajo en paralelo.
- Los nombres de columnas/campos y límites de `data-model.md` se citan literalmente en las tareas
  del modelo y validación.
- No se modifica `Advertiser.email`, `password_hash`, el modelo `Ad`, sus contactos ni la lógica de
  autenticación.
- No implementar cambio de correo de acceso, cambio de contraseña ni sincronización de perfil con
  anuncios como parte de HU-10.
