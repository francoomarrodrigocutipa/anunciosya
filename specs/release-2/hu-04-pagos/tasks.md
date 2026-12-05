---

description: "Tareas de implementación de HU-04 Pago simulado y publicación de anuncios"
---

# Tasks: HU-04 Pago simulado y publicación de anuncios

**Input**: Documentos de diseño de `specs/release-2/hu-04-pagos/`

**Tareas del flujo de comprobantes:** [HU-04.1](comprobantes/tasks.md).
Las tareas siguientes corresponden a la simulación anterior.

**Prerequisites**: `spec.md`, `plan.md`, `research.md`, `data-model.md`,
`contracts/advertiser-payment-simulation.openapi.yaml`, `quickstart.md`

**Tests**: Incluidas por solicitud explícita y conforme a los principios I, II y IV de la
constitución. Las pruebas PostgreSQL verifican integridad, permisos, persistencia y concurrencia.

**Organization**: Las cuatro historias P1 están separadas por resultado de usuario. La migración y
el modelo son fundacionales. La aprobación del alcance posterior a Release 1 es bloqueo obligatorio
antes de cualquier tarea de implementación.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Puede ejecutarse en paralelo, sin compartir archivos ni depender de tareas pendientes.
- **[Story]**: Historia de usuario cubierta; las fases fundacional y final no llevan etiqueta.
- **Refs**: escenarios de aceptación y requisitos de `spec.md`.

## Acceptance Scenario Aliases

- **US1-AC1**: anuncio válido se guarda como borrador propio y aparece en “Mis anuncios”.
- **US1-AC2**: borrador y contactos no aparecen en búsqueda ni detalle públicos.
- **US1-AC3**: datos inválidos no crean el anuncio y muestran errores por campo.
- **US1-AC4**: anuncios que ya eran públicos conservan estado y visibilidad sin pago retroactivo.
- **US2-AC1**: resumen muestra el anuncio, S/ 5.00, aviso de demostración y confirmar/cancelar.
- **US2-AC2**: confirmación registra una operación simulada y el momento de publicación.
- **US2-AC3**: confirmación publica el anuncio y actualiza listado y mensaje de éxito.
- **US2-AC4**: anuncio activado aparece en búsqueda y detalle públicos.
- **US2-AC5**: la operación queda asociada al anuncio/propietario sin datos financieros reales.
- **US3-AC1**: cancelar registra el resultado y mantiene el anuncio como borrador privado.
- **US3-AC2**: una cancelación permite iniciar una nueva simulación.
- **US3-AC3**: una falla no confirma ni publica y comunica un error sin éxito falso.
- **US3-AC4**: abandonar o cerrar la vista no confirma ni publica.
- **US4-AC1**: anuncio ajeno, inexistente o demo no revela información ni se modifica.
- **US4-AC2**: sesión ausente/expirada impide iniciar y confirmar.
- **US4-AC3**: anuncio publicado no recibe otro pago ni cambia su fecha.
- **US4-AC4**: confirmaciones concurrentes producen como máximo una publicación confirmada.
- **US4-AC5**: edición, borrado o cambio de estado invalida la simulación obsoleta.
- **US4-AC6**: cliente no puede alterar importe, moneda, propietario ni estado final.

---

## Phase 1: Setup and Governance Gate

**Purpose**: Confirmar autorización de alcance y fijar resultados base antes del cambio.

- [X] T001 Confirmar y dejar constancia en `specs/release-2/hu-04-pagos/plan.md` de la aprobación formal de HU-04 como mejora posterior a Release 1; si no existe aprobación, detener las tareas de implementación (Refs: Assumptions, Constitution Check)
- [X] T002 Ejecutar el baseline de backend y frontend descrito en `specs/release-2/hu-04-pagos/quickstart.md` antes de cambiar creación/publicación; registrar resultados y fallos preexistentes en el mismo archivo (Refs: FR-022, SC-010)

**Checkpoint**: No iniciar trabajo de implementación hasta completar T001.

---

## Phase 2: Foundational — Esquema, migración y modelo

**Purpose**: Habilitar persistencia compatible para todas las historias. Estas tareas bloquean
US1–US4.

- [X] T003 [P] Añadir pruebas de migración en `backend/tests/integration/test_database_foundation.py` para avanzar desde `0006` y desde base vacía, conservar anuncios `PUBLIC`/`DEMO` y no inventar pagos ni fechas históricas (Refs: US1-AC4, FR-019, BR-011; SC-010)
- [X] T004 [P] Añadir pruebas de modelo e integridad en `backend/tests/unit/test_ad_schemas.py` para `published_at` nullable y los estados `PENDING`, `CONFIRMED`, `CANCELLED`, incluido el importe `5.00` y moneda `PEN` constantes (Refs: FR-008, FR-010, FR-014, FR-021; BR-001, BR-008)
- [X] T005 Añadir `Ad.published_at` nullable y el modelo `SimulatedPayment` en `backend/app/ads/models.py`; definir `amount NUMERIC(5,2)` limitado a `5.00`, `currency CHAR(3)` limitado a `PEN`, `status VARCHAR(16)` limitado a `PENDING`/`CONFIRMED`/`CANCELLED`, `ad_updated_at` y timestamps con zona; mantener `decided_at` nulo solo para `PENDING` y obligatorio para estados terminales (Refs: FR-009, FR-010, FR-014, FR-021; BR-007–BR-009)
- [X] T006 Crear `backend/migrations/versions/0007_simulated_payments.py` posterior a `0006_advertiser_profile.py`; añadir `ads.published_at TIMESTAMPTZ NULL`, tabla/FK/CHECK e índices únicos parciales por `ad_id` para `PENDING` y `CONFIRMED`, permitiendo varios `CANCELLED`; usar cascada al eliminar borradores según HU-09 (Refs: FR-009, FR-014, FR-019, FR-021; BR-008, BR-009, BR-011)
- [X] T007 Verificar upgrade desde base vacía y desde `0006`, downgrade y `uv run alembic check` para `backend/migrations/versions/0007_simulated_payments.py`; confirmar que el upgrade no modifica `status`, fechas, sesiones, anuncios públicos ni contactos existentes (Refs: US1-AC4, FR-019; SC-010)

**Checkpoint**: Esquema y modelo soportan pagos simulados sin cambiar visibilidad histórica.

---

## Phase 3: User Story 1 — Crear anuncios como borrador (Priority: P1)

**Goal**: Los anuncios nuevos se guardan en borrador y siguen siendo privados hasta su activación.

**Independent Test**: Crear un anuncio válido como anunciante; verificarlo como `DRAFT` en el
listado propio y comprobar que búsqueda/detalle públicos no revelan anuncio ni contactos.

### Tests for User Story 1

- [X] T008 [P] [US1] Añadir pruebas de integración en `backend/tests/integration/test_advertiser_ads.py` para creación válida como `DRAFT`, error inválido sin inserción, propietario derivado de sesión y conservación de un anuncio histórico `PUBLIC` (Refs: US1-AC1, US1-AC3, US1-AC4, FR-001, FR-002, FR-019)
- [X] T009 [P] [US1] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserAds.test.tsx` para aviso de “se guardará como borrador”, navegación a “Mis anuncios”, estado visible y errores de creación sin confirmar publicación (Refs: US1-AC1, US1-AC3, FR-002, FR-003, FR-022)
- [X] T010 [US1] Añadir pruebas de búsqueda y detalle a `backend/tests/integration/test_public_ads.py` que demuestren que un anuncio recién creado `DRAFT` no aparece por filtros ni por consulta directa de identificador, incluidos sus contactos (Refs: US1-AC2, FR-004; SC-002)

### Implementation for User Story 1

- [X] T011 [US1] Cambiar `AdvertiserAdService.create()` en `backend/app/ads/service.py` para crear anuncios `ADVERTISER/DRAFT` y no aceptar estado, propietario ni datos de pago desde `AdCreateRequest` en `backend/app/ads/schemas.py` (Refs: US1-AC1, US1-AC3, FR-001, FR-002, BR-003)
- [X] T012 [US1] Actualizar `frontend/src/features/advertiser/CreateAdPage.tsx` para indicar que guardar crea un borrador y que la activación posterior es una simulación de S/ 5.00; conservar errores y validación existentes (Refs: US1-AC1, US1-AC3, FR-002, FR-006, FR-023)
- [X] T013 [US1] Ajustar `frontend/src/features/advertiser/MyAdsPage.tsx` y `frontend/src/features/advertiser/MyAdCard.tsx` para mostrar borrador/publicado de forma inequívoca y actualizar el texto de estado vacío sin afirmar que un borrador ya está publicado (Refs: US1-AC1, FR-003, FR-022, FR-023)
- [X] T014 [US1] Ejecutar pruebas de `backend/tests/integration/test_advertiser_ads.py`, `backend/tests/integration/test_public_ads.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`; verificar creación privada, validación y compatibilidad histórica (Refs: US1-AC1–US1-AC4; SC-002, SC-010)

**Checkpoint**: Crear y consultar un borrador funciona; anuncios previos siguen públicos.

---

## Phase 4: User Story 2 — Confirmar simulación y publicar (Priority: P1)

**Goal**: El propietario confirma un resumen de demostración de S/ 5.00 y activa una única
publicación asociada a un registro simulado.

**Independent Test**: Iniciar la activación de un borrador propio; confirmar y verificar operación
`CONFIRMED`, importe `5.00 PEN`, `published_at` único, estado `PUBLIC`, listado privado actualizado
y presencia en búsqueda/detalle públicos.

### Tests for User Story 2

- [X] T015 [P] [US2] Añadir pruebas de contrato para inicio y confirmación en `backend/tests/contract/test_advertiser_payment_api.py`, según `specs/release-2/hu-04-pagos/contracts/advertiser-payment-simulation.openapi.yaml`: respuesta fija `5.00 PEN`, `PENDING` al iniciar y `CONFIRMED` más anuncio público al confirmar (Refs: US2-AC1–US2-AC5, FR-006–FR-013)
- [X] T016 [US2] Añadir pruebas PostgreSQL en `backend/tests/integration/test_advertiser_ads.py` para iniciar intento, confirmar y verificar persistencia atómica de pago, `Ad.status=PUBLIC`, `published_at` y visibilidad pública por búsqueda/detalle (Refs: US2-AC2–US2-AC5, FR-010–FR-013, FR-021; SC-003, SC-007)
- [X] T017 [P] [US2] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserAds.test.tsx` para resumen con título, S/ 5.00 y advertencia no bancaria; confirmar una vez, actualizar estado y mostrar éxito accesible (Refs: US2-AC1, US2-AC3, FR-006, FR-007, FR-012, FR-023)

### Backend implementation

- [X] T018 [US2] Añadir esquemas de respuesta de operación simulada y activación en `backend/app/ads/schemas.py`; exponer solo id, ad_id, amount, currency, status, marcas temporales, aviso de demostración y anuncio actualizado, sin datos financieros (Refs: US2-AC1, US2-AC2, US2-AC5, FR-010, FR-018)
- [X] T019 [US2] Añadir a `AdRepository` en `backend/app/ads/repository.py` operaciones para obtener/bloquear el intento por `payment_id` + `ad_id`, consultar el pendiente del anuncio, insertar/flushear el intento y devolver el anuncio con ubicación; las consultas siempre se acotan por el propietario autenticado (Refs: US2-AC1, US2-AC2, FR-005, FR-015, FR-016)
- [X] T020 [US2] Implementar inicio de simulación en `backend/app/ads/service.py`: aceptar solo anuncio propio `ADVERTISER/DRAFT`, fijar servidor `5.00 PEN`, guardar `ad_updated_at`, recuperar el pendiente si coincide la versión y reemplazarlo como `CANCELLED` si quedó obsoleto tras una edición (Refs: US2-AC1, FR-005, FR-008–FR-010, FR-015; BR-001, BR-004, BR-007)
- [X] T021 [US2] Implementar confirmación en `backend/app/ads/service.py` con bloqueo en orden anuncio→operación; comprobar propietario, estado `DRAFT`, estado `PENDING` y versión `Ad.updated_at == payment.ad_updated_at`; actualizar `CONFIRMED`, `decided_at`, `Ad.status=PUBLIC` y `published_at` en la misma transacción (Refs: US2-AC2, US2-AC3, FR-010–FR-015, FR-021; BR-003–BR-005, BR-009)
- [X] T022 [US2] Añadir `POST /advertiser/ads/{ad_id}/payment-simulations` y `POST /advertiser/ads/{ad_id}/payment-simulations/{payment_id}/confirm` en `backend/app/ads/router.py` con `AuthDependency`, `CsrfDependency`, commit solo tras éxito y rollback/error envelope común (Refs: US2-AC1–US2-AC5, FR-005–FR-016)
- [X] T023 [US2] Actualizar `PrivateAdResponse` en `backend/app/ads/schemas.py` para incluir `published_at` nullable, y asegurar que anuncios con fecha histórica desconocida responden `null` sin inferirla (Refs: US2-AC2, US2-AC3, FR-019, FR-021)

### Frontend implementation

- [X] T024 [US2] Añadir tipos `PaymentSimulation` y `ActivationResult` en `frontend/src/features/advertiser/types.ts`, incluyendo estados `PENDING`/`CONFIRMED`/`CANCELLED`, `amount`, `currency`, `decided_at` y `published_at` nullable (Refs: US2-AC1–US2-AC3, FR-010–FR-012, FR-021)
- [X] T025 [US2] Añadir métodos `beginPaymentSimulation()` y `confirmPaymentSimulation()` en `frontend/src/features/advertiser/api.ts` usando el cliente REST compartido, sin enviar monto, moneda, propietario ni estado final (Refs: US2-AC1–US2-AC3, FR-005, FR-008, FR-010)
- [X] T026 [US2] Añadir acción “Activar publicación” solo para borradores en `frontend/src/features/advertiser/MyAdCard.tsx` y registrar la ruta privada `/anunciante/anuncios/:id/activar` en `frontend/src/app/AppRouter.tsx` bajo `RequireAdvertiser` (Refs: US2-AC1, FR-003, FR-005, FR-023)
- [X] T027 [US2] Crear `frontend/src/features/advertiser/PaymentSimulationPage.tsx` para iniciar/recuperar el pendiente y mostrar anuncio, importe S/ 5.00, disclaimer persistente, botones distintos de confirmar/cancelar, estados loading/submitting y bloqueo de doble envío (Refs: US2-AC1, FR-006–FR-008, FR-023, FR-024)
- [X] T028 [US2] Integrar la respuesta confirmada en `frontend/src/features/advertiser/PaymentSimulationPage.tsx` y `frontend/src/features/advertiser/MyAdsPage.tsx`: mostrar éxito, refrescar o actualizar a `PUBLIC` y retirar las acciones exclusivas de borrador (Refs: US2-AC3, US2-AC4, FR-012, FR-013, FR-020)
- [X] T029 [US2] Ejecutar contrato, integración y UI de `backend/tests/contract/test_advertiser_payment_api.py`, `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`; confirmar atomicidad, estado y aparición pública tras commit (Refs: US2-AC1–US2-AC5; SC-003, SC-007)

**Checkpoint**: La confirmación publica y el anuncio aparece en listado, búsqueda y detalle.

---

## Phase 5: User Story 3 — Cancelar o recuperar la simulación (Priority: P1)

**Goal**: Cancelar mantiene el borrador privado; los fallos no producen operaciones confirmadas ni
mensajes de éxito y permiten reintentar.

**Independent Test**: Cancelar una simulación, verificar estado `CANCELLED` y anuncio `DRAFT`;
iniciar otra; forzar error en confirmación y verificar rollback completo, sin publicación.

### Tests for User Story 3

- [X] T030 [US3] Añadir pruebas en `backend/tests/integration/test_advertiser_ads.py` para cancelar, reintentar, abandonar sin confirmar y forzar excepción durante confirmación; verificar `CANCELLED`/`PENDING` coherente, ad `DRAFT` y ausencia pública (Refs: US3-AC1–US3-AC4, FR-009, FR-011, FR-017; SC-004)
- [X] T031 [P] [US3] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserAds.test.tsx` para cancelación explícita sin publicación, retorno al listado, abandono/recarga sin confirmar, errores 409/500 recuperables y ausencia de éxito falso (Refs: US3-AC1–US3-AC4, FR-007, FR-009, FR-017, FR-023)

### Implementation for User Story 3

- [X] T032 [US3] Implementar transición `PENDING → CANCELLED` en `backend/app/ads/service.py`, persistir `decided_at`, dejar el anuncio `DRAFT` y permitir nuevos intentos sin alterar publicación ni versión del anuncio (Refs: US3-AC1, US3-AC2, FR-009, FR-017; BR-006, BR-007)
- [X] T033 [US3] Añadir `POST /advertiser/ads/{ad_id}/payment-simulations/{payment_id}/cancel` en `backend/app/ads/router.py` con sesión, CSRF, verificación del pendiente, commit y rollback comunes; no aceptar un estado del cliente (Refs: US3-AC1, US3-AC2, FR-005, FR-009, FR-017)
- [X] T034 [US3] Añadir `cancelPaymentSimulation()` a `frontend/src/features/advertiser/api.ts` y conectar el botón Cancelar de `frontend/src/features/advertiser/PaymentSimulationPage.tsx` para registrar cancelación, volver a “Mis anuncios” y comunicar que el anuncio sigue como borrador (Refs: US3-AC1, US3-AC2, US3-AC4, FR-007, FR-009, FR-017)
- [X] T035 [US3] Manejar en `frontend/src/features/advertiser/PaymentSimulationPage.tsx` errores de sesión, no disponibilidad, conflicto, validación, red y servidor; conservar el contexto, ofrecer reintento/recarga cuando proceda y no mostrar éxito tras fallo (Refs: US3-AC3, US3-AC4, FR-015–FR-017)
- [X] T036 [US3] Ejecutar pruebas de cancelación/fallo en `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`; verificar persistencia del resultado y que ninguna ruta de fallo publica (Refs: US3-AC1–US3-AC4; SC-004)

**Checkpoint**: Cancelar, abandonar o fallar preserva borrador privado y permite reintento.

---

## Phase 6: User Story 4 — Proteger propiedad y evitar duplicados (Priority: P1)

**Goal**: Solo propietario autenticado puede activar su borrador; repetir o concurrir no crea una
segunda confirmación ni altera el momento publicado.

**Independent Test**: Probar acceso anónimo, anunciante ajeno, demo, anuncio eliminado, publicación
ya confirmada, cambio de versión y dos confirmaciones concurrentes; comprobar un único resultado
confirmado y ninguna divulgación/alteración indebida.

### Tests for User Story 4

- [X] T037 [US4] Añadir matriz de integración de sesión ausente/expirada/revocada, CSRF inválido, anunciante A contra ad/pago B, demo, inexistente y `PUBLIC` en `backend/tests/integration/test_advertiser_ads.py`; exigir `401`/`403`, `404` uniforme o conflicto especificado y filas intactas (Refs: US4-AC1–US4-AC3, FR-005, FR-015, FR-016; SC-005)
- [X] T038 [US4] Añadir prueba PostgreSQL concurrente en `backend/tests/integration/test_advertiser_ads.py` que confirme dos veces el mismo pendiente en paralelo y compruebe exactamente un `CONFIRMED`, un `PUBLIC`, un `published_at` y una respuesta no exitosa controlada (Refs: US4-AC3, US4-AC4, FR-014, FR-015; SC-006)
- [X] T039 [P] [US4] Añadir pruebas de contrato/unidad en `backend/tests/contract/test_advertiser_payment_api.py` para campos extra de `amount`, `currency`, `advertiser_id`, `status` y propietario: rechazar con `422` o ignorar sin cambiar los valores fijos del servidor; confirmar que respuestas/logs no exponen secretos financieros (Refs: US4-AC6, US2-AC5, FR-008, FR-018)
- [X] T040 [US4] Añadir pruebas en `backend/tests/integration/test_advertiser_ads.py` para edición del borrador tras iniciar pago, borrado vía HU-09 y cambio a publicado antes de confirmar; verificar rechazo sin cambios parciales y cascada al eliminar borrador con intentos no confirmados (Refs: US4-AC5, FR-014–FR-017, FR-020; BR-004, BR-009)
- [X] T041 [P] [US4] Añadir pruebas frontend en `frontend/tests/unit/AdvertiserAds.test.tsx` para doble clic bloqueado, error `already_published`/`payment_conflict`, anuncio ajeno sin datos y ausencia de acciones de pago en tarjetas `PUBLIC` (Refs: US4-AC1, US4-AC3–US4-AC6, FR-003, FR-012, FR-014–FR-016)

### Implementation for User Story 4

- [X] T042 [US4] Completar en `backend/app/ads/service.py` los rechazos uniformes de recurso ajeno/inexistente/demo, `already_published`, `ad_not_activatable`, `payment_conflict` y `payment_already_decided`; revalidar dueño/estado/versión bajo bloqueo antes de cada escritura (Refs: US4-AC1–US4-AC6, FR-005, FR-014–FR-017; BR-003–BR-005)
- [X] T043 [US4] Mapear errores de servicio y colisiones de índices únicos en `backend/app/ads/router.py` al envelope común sin filtrar detalles PostgreSQL; ejecutar rollback en 404/409/500 y no devolver éxito falso (Refs: US4-AC1, US4-AC3–US4-AC6, FR-011, FR-014–FR-018)
- [X] T044 [US4] Revisar inicio/confirmación/cancelación en `backend/app/ads/repository.py` y `backend/app/ads/service.py` para conservar orden de locks anuncio→operación, reutilizar solo pendiente de versión vigente y cancelar/sustituir un pendiente obsoleto por edición (Refs: US4-AC4, US4-AC5, FR-014, FR-015; BR-008, BR-009)
- [X] T045 [US4] Ejecutar pruebas de autorización y concurrencia en `backend/tests/integration/test_advertiser_ads.py`, contrato en `backend/tests/contract/test_advertiser_payment_api.py` y UI en `frontend/tests/unit/AdvertiserAds.test.tsx`; confirmar constraints e idempotencia efectiva (Refs: US4-AC1–US4-AC6; SC-005, SC-006)

**Checkpoint**: Seguridad por propietario, deduplicación y control de versión pasan bajo concurrencia real.

---

## Phase 7: Integration, Accessibility and Regression

**Purpose**: Validar el recorrido completo y conservar HU-01/HU-08/HU-09/HU-03/HU-06.

- [X] T046 [P] Crear fixture idempotente protegida para base `_test` en `backend/scripts/seed_hu04_e2e.py` con dos anunciantes y anuncios `DRAFT`/`PUBLIC`, y conectarla en `backend/scripts/reset-e2e-database.ps1` sin alterar seeds de producto (Refs: US1-AC1, US1-AC4, US4-AC1; FR-019)
- [X] T047 Crear `frontend/tests/e2e/advertiser-payment-flow.spec.ts` para login → crear borrador → verificar invisibilidad pública → iniciar → confirmar → listado público y detalle; cubrir un anunciante ajeno y repetición de confirmación en desktop, móvil y tableta (Refs: US1-AC1, US1-AC2, US2-AC1–US2-AC4, US4-AC1–US4-AC4; SC-001–SC-007)
- [X] T048 Añadir al flujo `frontend/tests/e2e/advertiser-payment-flow.spec.ts` la cancelación y recorrido por teclado; verificar aviso de demostración, acciones etiquetadas, axe y ausencia de overflow en desktop, móvil y tableta (Refs: US3-AC1, US3-AC2, FR-023; SC-008, SC-009)
- [X] T049 [P] Actualizar `README.md` con creación en borrador, endpoints de simulación, protección de sesión/CSRF, `published_at` para HU-07 y exclusión de transacciones reales (Refs: FR-002, FR-006, FR-018, FR-021, FR-024)
- [X] T050 Revisar `specs/release-2/hu-04-pagos/contracts/advertiser-payment-simulation.openapi.yaml` y `specs/release-2/hu-04-pagos/data-model.md` contra implementación, incluyendo estados, códigos de error, campos fijos y compatibilidad histórica (Refs: FR-008–FR-021)
- [X] T051 Ejecutar gate final desde `backend/` (`uv run pytest -q`, `uv run ruff check .`, `uv run alembic check`) y `frontend/` (`npm test`, `npm run typecheck`, `npm run build`, `npm run test:e2e`); registrar resultados en `specs/release-2/hu-04-pagos/quickstart.md` (Refs: FR-022, FR-023; SC-009, SC-010)

**Final Checkpoint**: Solo anuncios nuevos de HU-04 esperan una simulación confirmada; publicaciones existentes no cambian y no se procesa dinero real.

---

## Dependencies and Execution Order

### Phase Dependencies

- **Phase 1 — Setup/Governance**: sin dependencias. T001 es gate obligatorio; si la aprobación no
  está documentada, detener implementación.
- **Phase 2 — Foundational**: depende de T001; modelo/migración bloquean todas las historias.
  T003/T004 establecen las pruebas; T005/T006 se implementan en archivos separados; T007 verifica
  compatibilidad de ambos.
- **Phase 3 — US1**: depende de T007; cambia creación a borrador y comprueba privacidad sin pago.
- **Phase 4 — US2**: depende de US1; exige borradores nuevos para comenzar simulación y confirmación.
- **Phase 5 — US3**: depende de US2; cancela o recupera intentos existentes y preserva el borrador.
- **Phase 6 — US4**: depende de los endpoints de US2/US3; completa pruebas de límites y concurrencia.
- **Phase 7 — Integration**: depende de US1–US4; T049 puede ejecutarse en paralelo con fixture/E2E;
  T050/T051 cierran contrato y gates.

### User Story Dependencies

```text
Gate → Modelo/migración → US1: crear DRAFT
                            ↓
                 US2: confirmar y publicar
                            ↓
                 US3: cancelar/recuperar
                            ↓
                 US4: autorización y deduplicación
                            ↓
                 E2E, accesibilidad y regresión
```

- **US1 (P1)**: valor verificable de borrador privado, pero no habilita todavía publicación.
- **US2 (P1)**: depende de creación de borradores; entrega activación exitosa.
- **US3 (P1)**: depende de un intento existente; cubre cancelación y recuperación segura.
- **US4 (P1)**: endurece y prueba propiedad, versiones, repetición y concurrencia del flujo.
- **MVP desplegable**: US1 + US2 + US3 + US4. No desplegar el cambio de creación por separado si
  deja a los anunciantes sin una forma segura de activar sus borradores.

### Within Each User Story

1. Escribir pruebas contractuales, unitarias, integración y UI antes de implementar los resultados.
2. Completar modelo/migración fundacional antes de servicios de simulación.
3. Derivar propietario del contexto autenticado y revalidar en backend.
4. Mantener un orden de locks común: anuncio y después operación.
5. Commit de confirmación solo cuando operación, anuncio y `published_at` se pueden guardar juntos.
6. Verificar estados de error y regresión antes de marcar la historia completa.

---

## Parallel Execution Examples

### Foundational

```text
T003: pruebas de migración en backend/tests/integration/test_database_foundation.py
T004: pruebas de modelo en backend/tests/unit/test_ad_schemas.py

Después de ambas:
T005: modelo ORM en backend/app/ads/models.py
T006: migración backend/migrations/versions/0007_simulated_payments.py
T007: verificación depende de T005 y T006
```

### User Story 1

```text
T008: integración backend de creación en backend/tests/integration/test_advertiser_ads.py
T009: frontend de creación en frontend/tests/unit/AdvertiserAds.test.tsx
T010: visibilidad pública en backend/tests/integration/test_public_ads.py

Después, T011–T013 actualizan servicio y pantallas; T014 verifica la historia completa.
```

### User Story 2

```text
T015: contrato en backend/tests/contract/test_advertiser_payment_api.py
T016: integración PostgreSQL en backend/tests/integration/test_advertiser_ads.py
T017: frontend en frontend/tests/unit/AdvertiserAds.test.tsx

Estas pruebas pueden prepararse en paralelo; backend schema/repository/service/router (T018–T023)
y cliente/página/listado frontend (T024–T028) se integran respetando el contrato.
```

### User Stories 3 and 4

```text
T030: integración de cancelación/falla en backend/tests/integration/test_advertiser_ads.py
T031: UI cancelación/error en frontend/tests/unit/AdvertiserAds.test.tsx

US4:
T037/T038: seguridad y concurrencia backend (archivo de integración compartido: secuencial)
T039: contrato/campos protegidos (archivo distinto)
T041: UI duplicada/ajena (frontend)
```

---

## Implementation Strategy

### Delivery

1. Cumplir el gate de aprobación de alcance antes de implementar.
2. Migrar y modelar registro simulado/timestamp conservando publicaciones existentes.
3. Entregar creación como borrador y verificar invisibilidad pública (US1).
4. Añadir confirmación atómica y búsqueda pública inmediata (US2).
5. Completar cancelación, fallos y reintento (US3).
6. Cerrar autorización, deduplicación concurrente y regresión (US4).
7. Ejecutar E2E, accesibilidad, responsive y gates de proyecto.

### MVP

Las cuatro historias tienen prioridad P1 y el objetivo de HU-04 depende de todas: el MVP incluye
**US1–US4**. Aunque US1 puede probarse independientemente, no debe desplegarse sola porque dejaría
anuncios como borradores sin la capacidad autorizada de activarlos.

## Notes

- Cada tarea usa `- [ ] Tnnn [P opcional] [USn opcional] descripción y path exacto`.
- `[P]` solo se usa en tareas sin conflicto de archivo ni dependencia incompleta.
- Los límites de campo, estados, importe, moneda, constraints e índices se especifican literalmente
  para evitar decisiones ad hoc durante implementación.
- HU-04 no incluye proveedor financiero, Yape, recibos, comprobantes, vencimiento ni reactivación.
- HU-07 es responsable de definir y ejecutar la vigencia de 15 días; HU-04 solo fija `published_at`.
