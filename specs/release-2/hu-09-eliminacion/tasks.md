---

description: "Tareas de implementación para HU-09 Eliminación y retiro de anuncios"
---

# Tasks: HU-09 Eliminación y retiro de anuncios

**Input**: Documentos de diseño de `specs/release-2/hu-09-eliminacion/`

**Prerequisites**: `spec.md`, `plan.md`, `research.md`, `data-model.md`,
`contracts/advertiser-ad-delete.openapi.yaml`, `quickstart.md`

**Tests**: Obligatorios por los escenarios de la especificación y los principios I, II, IV y V de
la constitución: cubrir autorización, persistencia PostgreSQL, fallos, teclado y responsive.

**Organization**: Tareas agrupadas por historia de usuario y ordenadas para escribir pruebas antes
de la implementación. El retiro de anuncios publicados queda fuera de todas las fases.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede ejecutarse en paralelo porque trabaja en archivos diferentes y no depende de una
  tarea incompleta.
- **[Story]**: Historia de usuario cubierta por la tarea.
- **Refs**: Requisitos funcionales, reglas de negocio, criterios de aceptación o éxito cubiertos.

## Acceptance Scenario Aliases

- **US1-AC1**: acción Eliminar visible para un borrador propio.
- **US1-AC2**: diálogo identifica el borrador, advierte permanencia y permite confirmar/cancelar.
- **US1-AC3**: eliminación confirmada actualiza “Mis anuncios” y muestra éxito.
- **US1-AC4**: borrador eliminado deja de estar disponible en GET y edición.
- **US1-AC5**: al eliminar el último anuncio aparece el estado vacío.
- **US2-AC1**: borrador ajeno permanece intacto y no revela información.
- **US2-AC2**: anuncios publicados no ofrecen ni admiten eliminación.
- **US2-AC3**: anuncios demo son uniformemente no disponibles para borrado.
- **US2-AC4**: cambio concurrente de DRAFT a PUBLIC impide eliminar.
- **US2-AC5**: sesión ausente o expirada no permite iniciar ni confirmar.
- **US3-AC1**: cancelar o cerrar con Escape no escribe y conserva la tarjeta.
- **US3-AC2**: falla inesperada conserva anuncio y no muestra éxito.
- **US3-AC3**: borrado ya realizado por otra acción se refleja como no disponible, no éxito.
- **US3-AC4**: acción repetida no elimina otro anuncio ni genera éxito falso.

---

## Phase 1: Setup and Baseline

**Purpose**: Confirmar el estado actual de las suites y las condiciones de prueba aisladas.

- [x] T001 Ejecutar `uv run pytest -q`, `uv run ruff check .` y `uv run alembic check` desde `backend/`, además de `npm test`, `npm run typecheck` y `npm run build` desde `frontend/`; registrar resultados y cualquier fallo previo en `specs/release-2/hu-09-eliminacion/quickstart.md` (Refs: FR-016, SC-007)

**Checkpoint**: Existe una línea base antes de incorporar el borrado.

---

## Phase 2: Foundational Prerequisites

**Purpose**: Reutilizar la autorización y persistencia existentes sin introducir una base paralela.

**CRITICAL**: La consulta de propiedad, CSRF y el modelo actual son precondiciones de las historias.

- [x] T002 Revisar que HU-08 sigue proporcionando `AdRepository.get_for_owner_for_update(ad_id, advertiser_id)` y las dependencias `AuthDependency`/`CsrfDependency`; documentar en `specs/release-2/hu-09-eliminacion/plan.md` cualquier ajuste necesario antes de iniciar US1 (Refs: FR-001, FR-006, BR-001, BR-002)
- [x] T003 Preparar en `backend/tests/integration/test_advertiser_ads.py` datos de prueba independientes para borrador propio, borrador ajeno, anuncio propio público y demo, reutilizando `add_locations`, autenticación y helpers existentes sin alterar `backend/tests/conftest.py` compartido (Refs: FR-006, FR-011, FR-012, BR-001, BR-007)

**Checkpoint**: Los escenarios pueden probarse con datos aislados y la operación podrá reutilizar sesión, CSRF y bloqueo existentes.

---

## Phase 3: User Story 1 — Eliminar un borrador propio (Priority: P1) — MVP

**Goal**: El propietario confirma el borrado permanente de un borrador propio y ve el listado y el
mensaje de éxito actualizados.

**Independent Test**: Iniciar sesión como propietario, abrir “Mis anuncios”, iniciar y confirmar la
eliminación de un borrador; comprobar `204`, ausencia de la fila, tarjeta retirada y mensaje de
éxito. Confirmar que cancelar no envía escritura y que el último borrador deja el estado vacío.

### Tests for User Story 1

- [x] T004 [P] [US1] Añadir prueba de integración exitosa en `backend/tests/integration/test_advertiser_ads.py`: `DELETE /api/v1/advertiser/ads/{ad_id}` autenticado devuelve `204` sin cuerpo y elimina solo la fila borrador seleccionada, conservando advertiser, catálogos, otros anuncios y conteos correspondientes (Refs: US1-AC3, US1-AC4, FR-007, FR-015, BR-004, BR-005; SC-002)
- [x] T005 [P] [US1] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserAds.test.tsx` para abrir el diálogo con título y advertencia permanente, no enviar `DELETE` antes de confirmar, y cancelar sin escritura ni desaparición de la tarjeta (Refs: US1-AC1, US1-AC2, US3-AC1, FR-003, FR-004, FR-005)

### Backend implementation

- [x] T006 [US1] Añadir `AdRepository.delete(ad)` en `backend/app/ads/repository.py`, delegando el borrado de la instancia ya seleccionada al `AsyncSession`, sin exponer borrado genérico por ID ni hacer commit en el repositorio (Refs: FR-007, FR-015, BR-005)
- [x] T007 [US1] Implementar en `AdvertiserAdService` de `backend/app/ads/service.py` una operación de eliminación que obtenga la fila con `get_for_owner_for_update`, exija `AdStatus.DRAFT` y solicite borrar esa misma fila, sin alterar otros campos o entidades (Refs: US1-AC3, FR-006, FR-007, FR-013, BR-001, BR-002, BR-005)
- [x] T008 [US1] Añadir `DELETE /{ad_id}` en `backend/app/ads/router.py` con `AuthDependency`, `CsrfDependency`, commit después del borrado, rollback de errores conocidos y respuesta `204 No Content` conforme a `specs/release-2/hu-09-eliminacion/contracts/advertiser-ad-delete.openapi.yaml` (Refs: US1-AC3, FR-001, FR-006, FR-015)

### Frontend implementation

- [x] T009 [US1] Añadir `advertiserAdsApi.delete(adId)` en `frontend/src/features/advertiser/api.ts` con método `DELETE` y respuesta `void`, reutilizando `apiRequest` para cookies de sesión y CSRF (Refs: FR-001, FR-006, FR-007)
- [x] T010 [US1] Añadir a `frontend/src/features/advertiser/MyAdCard.tsx` la acción “Eliminar” solo en tarjetas `DRAFT` y propagar un callback de selección mediante `frontend/src/features/advertiser/MyAdList.tsx`, sin mostrarla en tarjetas públicas (Refs: US1-AC1, FR-002, FR-012)
- [x] T011 [US1] Crear `frontend/src/features/advertiser/DeleteAdDialog.tsx` como confirmación modal accesible que muestre el título y la advertencia de permanencia, distinga “Cancelar” de “Eliminar anuncio” y no invoque API por apertura/cancelación (Refs: US1-AC2, US3-AC1, FR-003, FR-004, FR-005, FR-017)
- [x] T012 [US1] Integrar diálogo y `advertiserAdsApi.delete` en `frontend/src/features/advertiser/MyAdsPage.tsx`: mantener el anuncio mientras envía, bloquear doble envío y, tras `204`, retirar la tarjeta localmente, cerrar el diálogo y anunciar éxito; renderizar el estado vacío existente si era el último (Refs: US1-AC3, US1-AC5, FR-008, FR-009; SC-002)

### Story verification

- [x] T013 [US1] Ejecutar las pruebas objetivo de `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`; confirmar persistencia del borrado, actualización de lista, confirmación, cancelación y estado vacío (Refs: US1-AC1, US1-AC2, US1-AC3, US1-AC5; SC-001, SC-002)

**Checkpoint**: El borrador propio puede eliminarse explícitamente y la lista se actualiza sin
recarga manual.

---

## Phase 4: User Story 2 — Proteger anuncios ajenos y publicados (Priority: P1)

**Goal**: Aplicar autorización por sesión, propietario, origen y estado en cada solicitud; anuncios
ajenos, demo e inexistentes no se revelan, y publicaciones no se eliminan.

**Independent Test**: Intentar borrar borrador ajeno, demo, ID inexistente y anuncio propio
publicado; comprobar respuestas según contrato y que ningún registro protegido cambia. Repetir sin
sesión y sin CSRF.

### Tests for User Story 2

- [x] T014 [P] [US2] Añadir matriz de integración en `backend/tests/integration/test_advertiser_ads.py`: borrador ajeno/demo/inexistente responden el mismo `404 ad_not_available`; anuncio propio `PUBLIC` responde `409 ad_not_deletable`; sesión ausente da `401`, CSRF ausente/inválido `403`; comprobar filas intactas en cada rechazo (Refs: US2-AC1, US2-AC2, US2-AC3, US2-AC5, FR-001, FR-006, FR-011, FR-012, BR-001, BR-006, BR-007; SC-003)
- [x] T015 [P] [US2] Añadir pruebas de interfaz en `frontend/tests/unit/AdvertiserAds.test.tsx` que demuestren acción solo para `DRAFT`, ausencia de acción para publicaciones, y redirección de una ruta privada de eliminación/listado cuando no hay sesión (Refs: US2-AC2, US2-AC5, FR-001, FR-002, FR-012)

### Authorization and state enforcement

- [x] T016 [US2] Añadir en `backend/app/ads/service.py` errores de dominio distintos para no disponible y estado no eliminable; usar la consulta existente filtrada por ID, propietario de sesión y `source=ADVERTISER`, y rechazar cualquier fila propia que no esté en `DRAFT` sin solicitar su borrado (Refs: US2-AC1, US2-AC2, US2-AC3, FR-006, FR-011, FR-012, FR-013, BR-001, BR-002, BR-006, BR-007)
- [x] T017 [US2] Traducir los errores en `backend/app/ads/router.py`: ID ajeno, demo e inexistente comparten cuerpo `404 ad_not_available`; anuncio propio público responde `409 ad_not_deletable`; todos los rechazos hacen rollback y no filtran contenido (Refs: US2-AC1, US2-AC2, US2-AC3, FR-010, FR-011, FR-012)
- [x] T018 [US2] Asegurar en `frontend/src/features/advertiser/MyAdCard.tsx` y `frontend/src/features/advertiser/MyAdsPage.tsx` que el diálogo solo pueda seleccionarse para borradores de la lista privada y que no se rendericen acciones de retiro o borrado para `PUBLIC`/`DEMO` (Refs: US2-AC2, US2-AC3, FR-002, FR-012, FR-018)

### Story verification

- [x] T019 [US2] Ejecutar la matriz de autorización de `backend/tests/integration/test_advertiser_ads.py` y las pruebas relevantes de `frontend/tests/unit/AdvertiserAds.test.tsx`; verificar uniformidad de `404`, `401/403`, `409` y ausencia de cambios en persistencia (Refs: US2-AC1, US2-AC2, US2-AC3, US2-AC5; SC-003)

**Checkpoint**: Solo el propietario autenticado puede eliminar su borrador; anuncios públicos,
ajenos, demo e inexistentes permanecen protegidos.

---

## Phase 5: User Story 3 — Cancelar o recuperarse de una eliminación fallida (Priority: P2)

**Goal**: Mantener datos y trabajo de usuario ante fallos, impedir confirmaciones falsas y actualizar
la lista cuando el anuncio ya no está disponible.

**Independent Test**: Cancelar con botón y Escape; provocar error de persistencia, borrado previo y
cambio concurrente de estado; comprobar que no hay eliminación indebida ni mensaje de éxito falso.

### Tests for User Story 3

- [x] T020 [P] [US3] Añadir pruebas de integración en `backend/tests/integration/test_advertiser_ads.py` para borrado repetido (`404` tras el primer `204`), cambio `DRAFT→PUBLIC` antes de confirmar (`409` y fila intacta) y excepción de persistencia (`500` con rollback completo) (Refs: US3-AC2, US3-AC3, US3-AC4, FR-010, FR-013, FR-015; SC-003, SC-004)
- [x] T021 [P] [US3] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserAds.test.tsx` para cancelar y Escape sin `DELETE`, restauración de foco, error `500` con diálogo/tarjeta conservados, `404`/`409` sin falso éxito y prevención de doble envío (Refs: US3-AC1, US3-AC2, US3-AC3, US3-AC4, FR-005, FR-008, FR-010, FR-017; SC-004, SC-005)

### Frontend recovery and concurrency

- [x] T022 [US3] Completar en `frontend/src/features/advertiser/DeleteAdDialog.tsx` gestión accesible de foco inicial, foco modal, Escape como cancelación, retorno de foco al botón disparador y estado de envío que evita doble confirmación (Refs: US3-AC1, FR-003, FR-005, FR-017; SC-006)
- [x] T023 [US3] Completar manejo de errores de eliminación en `frontend/src/features/advertiser/MyAdsPage.tsx`: `500`/red conserva tarjeta y permite reintento; `404` refresca o quita el elemento obsoleto con mensaje informativo; `409 ad_not_deletable` refresca estado sin anunciar éxito (Refs: US3-AC2, US3-AC3, US3-AC4, FR-008, FR-010, FR-013)

### Story verification

- [x] T024 [US3] Ejecutar pruebas de rollback y concurrencia de `backend/tests/integration/test_advertiser_ads.py` y pruebas de recuperación de `frontend/tests/unit/AdvertiserAds.test.tsx`; confirmar persistencia íntegra ante fallos (Refs: US3-AC1, US3-AC2, US3-AC3, US3-AC4; SC-004, SC-005)

**Checkpoint**: Ninguna cancelación o falla produce cambios parciales o éxito falso; los estados
obsoletos se comunican de forma recuperable.

---

## Phase 6: Integration, Accessibility and Regression

**Purpose**: Validar el flujo E2E, la accesibilidad y que Release 1 no cambie.

- [x] T025 Añadir fixture E2E idempotente y exclusiva de base `_test` en `backend/scripts/seed_hu09_e2e.py` y conectarla desde `backend/scripts/reset-e2e-database.ps1`; crear borradores separados por proyecto Playwright para evitar que un viewport consuma el dato de otro (Refs: FR-016, FR-017; SC-006, SC-007)
- [x] T026 Crear `frontend/tests/e2e/advertiser-delete-flow.spec.ts` con login → “Mis anuncios” → eliminar → confirmar → mensaje y tarjeta ausente; cubrir cancelación, persistencia, ausencia de acción para anuncios públicos, y usar el borrador E2E asignado al proyecto (Refs: US1-AC1, US1-AC2, US1-AC3, US1-AC5, US2-AC2, US3-AC1, FR-008, FR-012, FR-017; SC-001, SC-002, SC-006)
- [x] T027 Añadir al flujo `frontend/tests/e2e/advertiser-delete-flow.spec.ts` activación por teclado, análisis axe y comprobación de overflow en escritorio, móvil y tableta (Refs: FR-017; SC-006)
- [x] T028 [P] Actualizar `README.md` para documentar el borrado confirmado y exclusivo de borradores, autorización/errores, ausencia de migración y retiro de anuncios públicos reservado para Release 2 (Refs: FR-011, FR-012, FR-016, FR-018, FR-019; BR-007, BR-008, BR-009)
- [x] T029 Ejecutar `uv run ruff check .`, `uv run alembic check` y `uv run pytest -q` desde `backend/`; ejecutar `npm run typecheck`, `npm test`, `npm run build` y `npm run test:e2e` desde `frontend/`; registrar los resultados en `specs/release-2/hu-09-eliminacion/quickstart.md` (Refs: FR-016, FR-017, FR-019; SC-006, SC-007)
- [x] T030 Revisar el contrato implementado contra `specs/release-2/hu-09-eliminacion/contracts/advertiser-ad-delete.openapi.yaml` y registrar en `specs/release-2/hu-09-eliminacion/quickstart.md` cualquier desviación resuelta, confirmando ausencia de migraciones y retiro publicado (Refs: FR-001, FR-006, FR-007, FR-010, FR-011, FR-012, FR-018; BR-001, BR-002, BR-008)

**Final Checkpoint**: Solo se borran borradores propios tras confirmación; los anuncios publicados
siguen visibles e intactos y creación, edición, búsqueda y detalle conservan su comportamiento.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Phase 1 — Setup**: sin dependencias; establece el baseline.
- **Phase 2 — Foundational**: depende de T001 y bloquea el uso de fixtures y la implementación.
- **Phase 3 — US1**: depende de T001–T003; entrega el flujo funcional mínimo completo.
- **Phase 4 — US2**: depende del endpoint y UI base de US1; fortalece autorización y límites antes
  de considerar desplegable el MVP.
- **Phase 5 — US3**: depende de la semántica de errores y el flujo de confirmación de US1/US2.
- **Phase 6 — Integration**: depende de US1, US2 y US3; T025 puede prepararse después de Phase 2,
  T028 puede realizarse en paralelo con las pruebas E2E y T029/T030 cierran la entrega.

### User Story Dependencies

```text
Setup → Foundational → US1 (borrado confirmado de borrador propio)
                              ↓
                        US2 (autorización y estado) → MVP seguro
                              ↓
                        US3 (fallos y recuperación)
                              ↓
                 Integración, accesibilidad y regresión
```

- **US1 (P1)**: primer incremento funcional; implementa confirmación, borrado y actualización de
  lista para propietario.
- **US2 (P1)**: se completa antes de considerar el MVP desplegable; prueba propiedad, estado,
  sesión, CSRF y confidencialidad.
- **US3 (P2)**: añade cancelación accesible, recuperación, idempotencia observada y concurrencia.

### Within Each User Story

1. Escribir pruebas y comprobar que fallan por la ausencia de HU-09.
2. Reutilizar consulta bloqueable antes de borrar y aplicar primero reglas de servicio.
3. Implementar endpoint después del servicio; el router controla commit/rollback.
4. Implementar cliente antes de integrar UI; la confirmación precede a la solicitud de borrado.
5. Actualizar la lista solo después de respuesta exitosa y verificar errores antes de pasar de fase.

---

## Parallel Execution Examples

### User Story 1

```text
T004: integración backend en backend/tests/integration/test_advertiser_ads.py
T005: UI frontend en frontend/tests/unit/AdvertiserAds.test.tsx

Después de las pruebas:
T006–T008: repositorio/servicio/router, en orden por dependencia
T009: cliente DELETE en frontend/src/features/advertiser/api.ts

Los cambios backend (T006–T008) y cliente frontend (T009) pueden avanzar en paralelo;
T010–T012 esperan el cliente y el contrato de respuesta.
```

### User Story 2

```text
T014: matriz de autorización PostgreSQL
T015: visibilidad de acciones y guard de sesión en React

Después:
T016–T017: errores y traducción backend
T018: límites del diálogo y tarjetas en frontend
```

### User Story 3

```text
T020: rollback, estado concurrente y segunda solicitud en integración backend
T021: cancelación, errores y doble envío en pruebas frontend

Después:
T022: accesibilidad y estado de envío del diálogo
T023: recuperación de lista en MyAdsPage
```

### Final Integration

```text
T025: fixture E2E aislada
T028: documentación en README.md
```

---

## Implementation Strategy

### MVP seguro

El primer MVP desplegable cubre US1 y US2 conjuntamente:

1. Completar baseline y prerequisitos fundacionales.
2. Implementar US1 y validar el flujo de confirmación, borrado y refresco de lista.
3. Completar US2 antes de desplegar: ninguna acción puede borrar anuncios ajenos, públicos o demo.
4. Detenerse y ejecutar T013 y T019, además de la matriz de autorización.
5. No habilitar la acción mientras la protección de US2 no esté completa.

### Entrega incremental

1. **US1 + US2**: borrado funcional y seguro de borradores propios.
2. **US3**: manejo de cancelación, fallos y concurrencia.
3. **Integración**: E2E, accesibilidad, responsive, documentación y regresión.

## Notes

- Cada tarea sigue `- [ ] Tnnn [P opcional] [USn opcional] descripción con ruta`.
- `[P]` se reserva para tareas que no comparten archivos ni dependen de cambios incompletos.
- No se crea tarea para eliminar o retirar anuncios `PUBLIC`; ese alcance requiere especificación de
  Release 2.
- No se modifica `Ad`, no se crea migración y no se cambia la publicación inmediata de HU-02.

