---

description: "Tareas de implementación para HU-08 Edición de anuncios"
---

# Tasks: HU-08 Edición de anuncios

**Input**: Documentos de diseño de `specs/release-2/hu-08-edicion/`

**Prerequisites**: `spec.md`, `plan.md`, `research.md`, `data-model.md`,
`contracts/advertiser-ad-update.openapi.yaml`, `quickstart.md`

**Tests**: Son obligatorios por solicitud del usuario, por la estrategia del plan y por el
principio IV de la constitución.

**Organization**: Las tareas se agrupan por historia para mantener incrementos verificables. Las
pruebas de cada historia se escriben antes de su implementación y deben fallar por la ausencia del
comportamiento nuevo.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede ejecutarse en paralelo porque trabaja en archivos diferentes y no depende de una
  tarea incompleta.
- **[Story]**: Historia de usuario cubierta por la tarea.
- **Refs**: Requisitos, reglas de negocio, criterios de aceptación o criterios de éxito cubiertos.

## Acceptance Scenario Aliases

- **US1-AC1**: formulario precargado para un borrador propio.
- **US1-AC2**: actualización válida del mismo anuncio, que permanece como borrador.
- **US1-AC3**: listado actualizado y confirmación de éxito.
- **US1-AC4**: cancelación sin persistencia.
- **US2-AC1**: borrador ajeno no disponible.
- **US2-AC2**: anuncio público no editable.
- **US2-AC3**: anuncios públicos sin acción Editar.
- **US2-AC4**: cambio de estado durante la edición rechazado.
- **US2-AC5**: sesión ausente o expirada redirigida a autenticación.
- **US3-AC1**: errores por campo sin actualización.
- **US3-AC2**: cambio de departamento limpia provincia incompatible.
- **US3-AC3**: falla de guardado conserva entradas y no muestra éxito.
- **US3-AC4**: versión desactualizada rechazada sin sobrescritura.

---

## Phase 1: Setup and Baseline

**Purpose**: Confirmar el punto de partida y evitar atribuir regresiones existentes a HU-08.

- [X] T001 Ejecutar el gate actual de backend y frontend y registrar comandos, resultado y cualquier fallo preexistente en `specs/release-2/hu-08-edicion/quickstart.md` (Refs: FR-018, BR-008; SC-002)

**Checkpoint**: Existe una línea base reproducible antes de modificar comportamiento.

---

## Phase 2: Foundational Prerequisites

**Purpose**: Preparar contratos de entrada, tipos y datos de prueba compartidos por las tres
historias.

**CRITICAL**: Esta fase bloquea todas las historias.

### Tests first

- [X] T002 [P] Añadir pruebas unitarias inicialmente fallidas para `AdUpdateRequest` en `backend/tests/unit/test_ad_schemas.py`: título recortado de 5–120 caracteres, descripción recortada de 20–5.000, categoría vigente, `department_id`/`province_id` UUID, `contact_name` recortado obligatorio de máximo 120, teléfono opcional de 7–20 dígitos con normalización, correo opcional válido en minúsculas, al menos un contacto, `expected_updated_at` con zona y rechazo de campos extra inmutables (Refs: FR-005, FR-006, FR-007, FR-008, FR-010, BR-004, BR-005; US3-AC1)
- [X] T003 [P] Extender las fixtures PostgreSQL en `backend/tests/conftest.py` con un anuncio `ADVERTISER/DRAFT` propio, otro ajeno y un anuncio `ADVERTISER/PUBLIC` propio, conservando el demo público existente (Refs: FR-002, FR-011, FR-012, FR-018, BR-001, BR-002, BR-007; US2-AC1, US2-AC2)
- [X] T004 [P] Definir `AdFormValues` y `UpdateAdInput` con los ocho campos editables y `expected_updated_at` en `frontend/src/features/advertiser/types.ts`, sin incluir `id`, propietario, procedencia, estado ni fecha de creación (Refs: FR-004, FR-010, BR-004; US1-AC2)

### Shared implementation

- [X] T005 Implementar `AdUpdateRequest` reutilizando las validaciones de `AdCreateRequest` y prohibiendo campos extra en `backend/app/ads/schemas.py`; cumplir literalmente los límites probados en T002 y no duplicar reglas de creación (Refs: FR-005, FR-006, FR-007, FR-008, FR-010, BR-005; US3-AC1)

**Checkpoint**: El contrato de escritura y las fixtures están disponibles; no se creó migración ni
se cambió `backend/app/ads/models.py`.

---

## Phase 3: User Story 1 — Editar un anuncio propio en borrador (Priority: P1)

**Goal**: Abrir un borrador propio con datos precargados, modificarlo, guardar el mismo registro,
ver la confirmación y poder cancelar.

**Independent Test**: Iniciar sesión como propietario, abrir un borrador desde “Mis anuncios”,
cambiar campos válidos y comprobar que el mismo ID conserva propietario, procedencia y `DRAFT`,
aparece actualizado en el listado; repetir cancelando y comprobar que no se envía escritura.

### Tests for User Story 1

- [X] T006 [P] [US1] Añadir pruebas de integración inicialmente fallidas del `PUT /api/v1/advertiser/ads/{ad_id}` exitoso en `backend/tests/integration/test_advertiser_ads.py`: respuesta `200`, actualización de los ocho campos, mismo ID y cantidad de filas, propietario/source/status/created_at inmutables, `updated_at` renovado y contacto normalizado (Refs: US1-AC2, FR-004, FR-009, FR-010, BR-003, BR-004, BR-006; SC-002)
- [X] T007 [P] [US1] Añadir pruebas de interfaz inicialmente fallidas de precarga, envío `PUT`, éxito y cancelación en `frontend/tests/unit/AdvertiserAds.test.tsx`; verificar que el cuerpo contiene campos editables y `expected_updated_at`, pero no propietario, source, status, ID ni created_at (Refs: US1-AC1, US1-AC2, US1-AC3, US1-AC4, FR-003, FR-004, FR-010, FR-014, FR-017)

### Backend implementation

- [X] T008 [P] [US1] Extraer en `backend/app/ads/service.py` una validación compartida de departamento vigente y provincia perteneciente al departamento, y reutilizarla desde `create` sin cambiar la publicación inmediata existente (Refs: FR-005, FR-008, FR-018, BR-005, BR-008; US1-AC2)
- [X] T009 [P] [US1] Añadir en `backend/app/ads/repository.py` una consulta de actualización por `id`, `owner_advertiser_id` y `source=ADVERTISER` que bloquee únicamente la fila `Ad` durante la transacción (Refs: FR-002, FR-009, BR-001, BR-006; US1-AC2)
- [X] T010 [US1] Implementar en `backend/app/ads/service.py` la actualización completa del objeto `Ad` devuelto por T009, validando ubicación con T008, exigiendo `DRAFT` y coincidencia de `expected_updated_at`, sin crear registros ni asignar campos inmutables (Refs: US1-AC2, FR-002, FR-004, FR-009, FR-010, FR-013, BR-002, BR-003, BR-004, BR-006; SC-002)
- [X] T011 [US1] Añadir `PUT /advertiser/ads/{ad_id}` con sesión, CSRF, `AdUpdateRequest`, commit/rollback y `PrivateAdResponse` en `backend/app/ads/router.py` conforme a `specs/release-2/hu-08-edicion/contracts/advertiser-ad-update.openapi.yaml` (Refs: US1-AC2, FR-001, FR-002, FR-009, FR-014, BR-006)

### Frontend implementation

- [X] T012 [P] [US1] Añadir `advertiserAdsApi.update(adId, payload)` con método `PUT` en `frontend/src/features/advertiser/api.ts`, reutilizando `apiRequest` para cookies y CSRF (Refs: US1-AC2, FR-001, FR-004; SC-002)
- [X] T013 [US1] Generalizar `frontend/src/features/advertiser/AdForm.tsx` para aceptar valores iniciales, etiquetas configurables de envío y una acción opcional de cancelar, manteniendo compatibilidad con `CreateAdPage` y reutilizando `LocationSelect`, `ContactFields` y `FieldErrorSummary` (Refs: US1-AC1, US1-AC4, FR-003, FR-005, FR-017, FR-018)
- [X] T014 [US1] Crear `frontend/src/features/advertiser/EditAdPage.tsx` para cargar el anuncio con el GET privado, transformar contactos nullable y IDs de ubicación a `AdFormValues`, conservar `updated_at`, guardar mediante T012 y cancelar sin petición de escritura (Refs: US1-AC1, US1-AC2, US1-AC4, FR-002, FR-003, FR-004, FR-017)
- [X] T015 [US1] Registrar `anunciante/anuncios/:id/editar` dentro de `RequireAdvertiser` en `frontend/src/app/AppRouter.tsx` y renderizar `EditAdPage` (Refs: US1-AC1, FR-001, FR-003)
- [X] T016 [US1] Añadir inicialmente la acción de navegación “Editar” a las tarjetas de borrador en `frontend/src/features/advertiser/MyAdCard.tsx`, enlazando a `/anunciante/anuncios/{id}/editar` (Refs: US1-AC1, FR-002, FR-003; SC-001)
- [X] T017 [US1] Manejar `state.updated` y mostrar “El anuncio se actualizó correctamente” al recargar el listado en `frontend/src/features/advertiser/MyAdsPage.tsx`, sin alterar el mensaje de creación existente (Refs: US1-AC3, FR-014, FR-018; SC-002)

### Story verification

- [X] T018 [US1] Ejecutar las pruebas objetivo de `backend/tests/integration/test_advertiser_ads.py`, `backend/tests/unit/test_ad_schemas.py` y `frontend/tests/unit/AdvertiserAds.test.tsx` y confirmar precarga, guardado, invariantes y cancelación (Refs: US1-AC1, US1-AC2, US1-AC3, US1-AC4; SC-001, SC-002)

**Checkpoint**: El propietario puede completar el flujo funcional sobre un borrador y el mismo
registro permanece `DRAFT`.

---

## Phase 4: User Story 2 — Proteger anuncios ajenos y públicos (Priority: P1)

**Goal**: Impedir lectura o modificación desde el flujo de edición cuando falta sesión, el anuncio
es ajeno/inexistente/demo o el anuncio propio ya es público.

**Independent Test**: Intentar cargar y guardar con dos anunciantes, un ID inexistente, un demo, un
anuncio público propio y una sesión ausente; solo el borrador propio debe admitir edición y ningún
rechazo debe modificar datos ni revelar un anuncio ajeno.

### Tests for User Story 2

- [X] T019 [P] [US2] Añadir pruebas de integración inicialmente fallidas para sesión ausente `401`, CSRF inválido `403`, borrador ajeno/demo/inexistente con `404` uniforme, público propio con `409` y cambio `DRAFT→PUBLIC` antes del guardado en `backend/tests/integration/test_advertiser_ads.py`; comparar valores antes/después de cada rechazo (Refs: US2-AC1, US2-AC2, US2-AC4, US2-AC5, FR-001, FR-002, FR-011, FR-012, FR-013, BR-001, BR-002, BR-007; SC-003)
- [X] T020 [P] [US2] Añadir pruebas de interfaz inicialmente fallidas para ausencia de “Editar” en tarjetas `PUBLIC`, rechazo de una URL de edición pública, estado no disponible para `404` y redirección sin sesión en `frontend/tests/unit/AdvertiserAds.test.tsx` (Refs: US2-AC1, US2-AC2, US2-AC3, US2-AC5, FR-001, FR-011, FR-012)

### Backend authorization and state enforcement

- [X] T021 [US2] Definir errores de dominio distintos para anuncio no disponible, estado no editable y cambio de versión en `backend/app/ads/service.py`, sin incluir ID, propietario ni contenido ajeno en sus mensajes (Refs: US2-AC1, US2-AC2, US2-AC4, FR-011, FR-012, FR-013, BR-007)
- [X] T022 [US2] Completar la revalidación bajo bloqueo en `backend/app/ads/service.py`: propietario/source antes de acceso, `status=DRAFT` inmediatamente antes de asignar y rechazo sin cambios si el estado varió (Refs: US2-AC1, US2-AC2, US2-AC4, FR-002, FR-011, FR-012, FR-013, BR-001, BR-002, BR-006, BR-007; SC-003)
- [X] T023 [US2] Traducir en `backend/app/ads/router.py` los errores de T021 a `404 ad_not_available`, `409 ad_not_editable` y `409 edit_conflict`, haciendo rollback y manteniendo los `401/403` existentes de sesión/CSRF (Refs: US2-AC1, US2-AC2, US2-AC4, US2-AC5, FR-001, FR-011, FR-012, FR-013)

### Frontend authorization experience

- [X] T024 [US2] Restringir en `frontend/src/features/advertiser/MyAdCard.tsx` la acción “Editar” estrictamente a `status === "DRAFT"` y mantener las tarjetas públicas sin enlace de edición (Refs: US2-AC3, FR-011, BR-002, BR-008)
- [X] T025 [US2] Completar en `frontend/src/features/advertiser/EditAdPage.tsx` los estados de carga protegida: no renderizar el formulario para un anuncio `PUBLIC`, mostrar no disponible para `404`, informar estado no editable para `409` y no mostrar contenido antes de validar la respuesta (Refs: US2-AC1, US2-AC2, US2-AC4, US2-AC5, FR-002, FR-011, FR-012; SC-003)

### Story verification

- [X] T026 [US2] Ejecutar las pruebas objetivo de permisos en `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`, verificando que todos los rechazos conservan la base de datos y que respuestas ajenas/inexistentes son indistinguibles (Refs: US2-AC1, US2-AC2, US2-AC3, US2-AC4, US2-AC5; SC-003)

**Checkpoint**: El flujo completo P1 es seguro; únicamente un anunciante autenticado puede editar
su propio borrador.

---

## Phase 5: User Story 3 — Corregir errores de edición (Priority: P2)

**Goal**: Mostrar errores accionables, conservar los valores introducidos, limpiar ubicación
incompatible y evitar sobrescrituras o confirmaciones falsas.

**Independent Test**: Enviar campos inválidos, provocar una falla de persistencia y guardar desde
una versión antigua; comprobar errores por campo o conflicto, entradas conservadas, cero cambios
parciales y ausencia de mensaje de éxito.

### Tests for User Story 3

- [X] T027 [P] [US3] Ampliar las pruebas unitarias en `backend/tests/unit/test_ad_schemas.py` para demostrar que creación y edición comparten exactamente límites, trim, normalización, categorías y regla de contacto, y que `expected_updated_at` sin zona o campos inmutables producen validación (Refs: US3-AC1, FR-005, FR-006, FR-007, FR-010, BR-004, BR-005; SC-004)
- [X] T028 [P] [US3] Añadir pruebas de integración inicialmente fallidas para ubicación inexistente/incompatible `422`, anuncio eliminado antes de guardar `404`, token antiguo `409 edit_conflict` y falla simulada de persistencia `500` con rollback completo en `backend/tests/integration/test_advertiser_ads.py` (Refs: US3-AC1, US3-AC3, US3-AC4, FR-008, FR-013, FR-015, FR-016, BR-006; SC-004, SC-005)
- [X] T029 [P] [US3] Añadir pruebas de interfaz inicialmente fallidas para errores por campo, conservación de entradas, limpieza de provincia al cambiar departamento, conflicto con acción de recarga y error `500` sin confirmación en `frontend/tests/unit/AdvertiserAds.test.tsx` (Refs: US3-AC1, US3-AC2, US3-AC3, US3-AC4, FR-008, FR-013, FR-015, FR-016; SC-004, SC-005)

### Backend validation and atomicity

- [X] T030 [US3] Completar en `backend/app/ads/service.py` la comparación exacta `payload.expected_updated_at == ad.updated_at` antes de asignar campos y devolver `edit_conflict` sin sobrescribir la versión vigente (Refs: US3-AC4, FR-013, BR-006; SC-005)
- [X] T031 [US3] Completar en `backend/app/ads/router.py` la respuesta `422 validation_error` con `error.fields`, rollback de validaciones de catálogo y ausencia de commit ante excepciones, conservando el manejador global `500` sin falso éxito (Refs: US3-AC1, US3-AC3, FR-015, FR-016, BR-006; SC-004, SC-005)

### Frontend validation and recovery

- [X] T032 [US3] Ajustar `frontend/src/features/advertiser/AdForm.tsx` para conservar los valores tras errores, limpiar `provinceId` únicamente cuando el usuario cambia `departmentId`, mantener la provincia precargada durante la carga inicial y presentar los errores mediante `FieldErrorSummary` y campos accesibles (Refs: US3-AC1, US3-AC2, US3-AC3, FR-008, FR-015, FR-019; SC-004, SC-006)
- [X] T033 [US3] Completar en `frontend/src/features/advertiser/EditAdPage.tsx` el manejo de `422`, `409 edit_conflict` y fallas inesperadas: conservar el formulario, ofrecer recarga cuando corresponda y navegar con éxito solo después de un `200` (Refs: US3-AC1, US3-AC3, US3-AC4, FR-013, FR-015, FR-016; SC-004, SC-005)

### Story verification

- [X] T034 [US3] Ejecutar las pruebas objetivo de `backend/tests/unit/test_ad_schemas.py`, `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`, confirmando validación compartida, rollback, conservación del formulario y conflicto optimista (Refs: US3-AC1, US3-AC2, US3-AC3, US3-AC4; SC-004, SC-005)

**Checkpoint**: Los errores son recuperables y ninguna falla o concurrencia produce cambios
parciales ni confirmaciones falsas.

---

## Phase 6: Integration, Accessibility and Regression

**Purpose**: Validar HU-08 de extremo a extremo y demostrar compatibilidad con Release 1.

- [X] T035 [P] Crear una utilidad idempotente que inserte exclusivamente en la base terminada en `_test` una cuenta E2E y un anuncio `ADVERTISER/DRAFT` en `backend/scripts/seed_hu08_e2e.py`, rechazando cualquier otra base y sin modificar `backend/seed/seed_demo.py` (Refs: FR-018, BR-008; US1-AC1, US2-AC2)
- [X] T036 Integrar la utilidad T035 después de migraciones y seed demo en `backend/scripts/reset-e2e-database.ps1`, manteniendo las comprobaciones de seguridad de la base `_test` (Refs: FR-018, BR-008; SC-003)
- [X] T037 Crear el recorrido real login → Mis anuncios → precarga → edición → confirmación → borrador actualizado, más cancelación y ausencia de “Editar” en públicos, en `frontend/tests/e2e/advertiser-edit-flow.spec.ts` después de integrar la fixture T036 (Refs: US1-AC1, US1-AC2, US1-AC3, US1-AC4, US2-AC3, FR-003, FR-011, FR-014, FR-017; SC-001, SC-002, SC-003)
- [X] T038 Añadir al recorrido `frontend/tests/e2e/advertiser-edit-flow.spec.ts` navegación completa por teclado, análisis axe y comprobación de ausencia de overflow en proyectos de escritorio y móvil mediante `frontend/tests/e2e/helpers.ts` (Refs: FR-019; SC-006)
- [X] T039 [P] Actualizar las rutas privadas, comportamiento exclusivo de borradores, contrato `PUT`, concurrencia y ausencia de migración en `README.md` (Refs: FR-002, FR-011, FR-013, FR-018, BR-002, BR-008)
- [X] T040 Ejecutar `uv run ruff check .`, `uv run alembic check` y `uv run pytest -q` desde `backend/`, y registrar resultados finales en `specs/release-2/hu-08-edicion/quickstart.md` (Refs: FR-005, FR-009, FR-010, FR-012, FR-013, FR-016, FR-018; SC-002, SC-003, SC-004, SC-005)
- [X] T041 Ejecutar `npm run typecheck`, `npm test`, `npm run build` y `npm run test:e2e` desde `frontend/`, y registrar resultados finales en `specs/release-2/hu-08-edicion/quickstart.md` (Refs: FR-001, FR-003, FR-011, FR-014, FR-015, FR-017, FR-018, FR-019; SC-001, SC-002, SC-003, SC-004, SC-005, SC-006)
- [X] T042 Revisar el contrato implementado contra `specs/release-2/hu-08-edicion/contracts/advertiser-ad-update.openapi.yaml` y documentar cualquier desviación resuelta en `specs/release-2/hu-08-edicion/quickstart.md` (Refs: FR-001, FR-002, FR-004, FR-009, FR-010, FR-011, FR-012, FR-013; BR-004, BR-006, BR-007)

**Final Checkpoint**: HU-08 cumple todos los escenarios, no introduce migraciones y conserva
autenticación, creación/publicación inmediata, listado, búsqueda y detalle existentes.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Phase 1 — Setup**: sin dependencias.
- **Phase 2 — Foundational**: depende de T001 y bloquea todas las historias.
- **Phase 3 — US1**: depende de T002–T005.
- **Phase 4 — US2**: depende del endpoint y la página base de US1; por seguridad debe completarse
  antes de considerar desplegable el MVP.
- **Phase 5 — US3**: depende de US1 para el flujo y de US2 para los errores de dominio.
- **Phase 6 — Integration**: depende de las tres historias; T035 puede prepararse después de Phase
  2 y T039 puede ejecutarse en paralelo con las pruebas E2E.

### User Story Dependencies

```text
Setup → Foundational → US1 (flujo funcional)
                          ↓
                        US2 (límites de seguridad) → MVP desplegable
                          ↓
                        US3 (recuperación de errores)
                          ↓
                   Integración y regresión
```

- **US1 (P1)**: primer incremento funcional; prueba el borrador propio.
- **US2 (P1)**: depende de los puntos de extensión de US1, pero se prueba con una matriz negativa
  independiente. Es obligatoria para desplegar por seguridad.
- **US3 (P2)**: amplía el flujo ya protegido con validación recuperable, atomicidad y concurrencia.

### Within Each Story

1. Escribir pruebas y confirmar que fallan por el comportamiento aún ausente.
2. Implementar repositorio/esquemas antes del servicio.
3. Implementar servicio antes del endpoint.
4. Implementar tipos/cliente antes de la página React.
5. Ejecutar las pruebas objetivo antes de avanzar de fase.

---

## Parallel Execution Examples

### Foundational

```text
T002: pruebas del esquema backend en backend/tests/unit/test_ad_schemas.py
T003: fixtures PostgreSQL en backend/tests/conftest.py
T004: tipos frontend en frontend/src/features/advertiser/types.ts
```

### User Story 1

```text
T006: pruebas de integración backend
T007: pruebas unitarias frontend

Después de las pruebas:
T008: validación de ubicación en service.py
T009: consulta bloqueable en repository.py
T012: cliente PUT en api.ts
```

### User Story 2

```text
T019: matriz de autorización backend
T020: restricciones de interfaz frontend
```

### User Story 3

```text
T027: pruebas unitarias de esquema
T028: pruebas de integración/atomicidad
T029: pruebas de recuperación en React
```

### Final Integration

```text
T035: fixture E2E segura
T039: documentación de rutas y comportamiento
```

---

## Implementation Strategy

### Secure MVP

El MVP mínimo seguro incluye ambas historias P1:

1. Completar Setup y Foundational.
2. Completar US1 y validar el flujo funcional.
3. Completar US2 y validar permisos/estado.
4. Detenerse y ejecutar T018 y T026.
5. No desplegar US1 sin US2, aunque el flujo feliz funcione.

### Incremental Delivery

1. **US1 + US2**: edición funcional y segura de borradores propios.
2. **US3**: validación recuperable, rollback y protección contra concurrencia.
3. **Integration**: E2E, accesibilidad, responsive, documentación y regresión completa.

## Notes

- No crear migraciones ni modificar el modelo SQLAlchemy salvo que un hallazgo contradiga el plan;
  cualquier cambio de esquema requiere volver a planificación.
- No cambiar `AdvertiserAdService.create`: HU-02 implementada continúa publicando inmediatamente.
- No añadir edición de anuncios públicos, publicación, eliminación, historial, pagos o moderación.
- Cada tarea con código debe conservar nombres claros, módulos focalizados y errores accionables.
- La marca `[P]` solo autoriza paralelismo cuando no se modifica el mismo archivo.

