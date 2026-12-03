---

description: "Tareas de implementación para el vencimiento automático de anuncios HU-07"

---

# Tasks: HU-07 Vencimiento automático de anuncios

**Input**: Documentos de diseño en `specs/mejoras/hu-07-vencimiento/`

**Prerequisites**: `plan.md`, `spec.md`; decisiones complementarias en `research.md`,
`data-model.md` y `contracts/advertiser-ad-expiration.openapi.yaml`.

**Tests**: Incluidos porque HU-07 requiere verificar los límites temporales, la autorización, la
persistencia y la exclusión pública, y la solicitud pide explícitamente tareas de pruebas.

**Organización**: Tareas agrupadas por historia de usuario para mantener trazabilidad con los
criterios de aceptación. No se implementará hasta contar con aprobación explícita de la mejora y
del plan conforme a la constitución.

## Formato

- Cada tarea sigue `- [x] Tnnn [P?] [USn?] Descripción verificable con ruta`.
- `[P]` identifica trabajo paralelizable en archivos distintos y sin dependencias pendientes.
- `[USn]` enlaza la tarea a una historia de `spec.md`.

## Phase 1: Setup y gate de alcance

**Propósito**: Confirmar autorización SDD y preparar la validación sin modificar comportamiento de
Release 1.

- [x] T001 Registrar la aprobación explícita de `specs/mejoras/hu-07-vencimiento/spec.md` y `plan.md` antes de iniciar cualquier tarea de implementación, manteniendo HU-07 fuera de Release 1.
- [x] T002 Verificar y documentar en `specs/mejoras/hu-07-vencimiento/quickstart.md` que la base de pruebas y los fixtures E2E usan exclusivamente una base con sufijo `_test`.

---

## Phase 2: Fundacional — esquema compartido

**Propósito**: Añadir la fecha de vencimiento preservando el historial existente; esta fase bloquea
las tres historias de usuario.

- [x] T003 [P] Crear pruebas de migración en `backend/tests/integration/test_ad_expiration_migration.py` para backfill desde `published_at`, filas históricas sin fecha, demos, borradores, retirados, constraint de 360 horas, índice y downgrade.
- [x] T004 Implementar `backend/migrations/versions/0011_ad_expiration.py` descendiente de `0010`; añadir `expires_at TIMESTAMPTZ NULL`, calcular el backfill solo cuando `source='ADVERTISER' AND published_at IS NOT NULL` mediante `published_at + INTERVAL '360 hours'`, dejar nulas las demás filas, añadir constraint e índice parcial y eliminar solo estos artefactos en downgrade.
- [x] T005 Actualizar `backend/app/ads/models.py` para mapear `Ad.expires_at` como `DateTime(timezone=True) | None` y reflejar la constraint de consistencia `expires_at IS NULL OR (source='ADVERTISER' AND published_at IS NOT NULL AND expires_at = published_at + INTERVAL '360 hours')`, sin agregar `EXPIRED` a `AdStatus`.
- [x] T006 Ejecutar y corregir las pruebas de `backend/tests/integration/test_ad_expiration_migration.py` desde base vacía y desde `0010`; verificar además `uv run alembic check` sin operaciones pendientes.

**Checkpoint**: Esquema actualizado y compatible; anuncios sin `published_at` conservan sus fechas
nulas y su visibilidad histórica.

---

## Phase 3: User Story 1 — Conocer la vigencia de cada anuncio (Priority: P1)

**Meta**: El propietario ve los días restantes, estado temporal y vencimiento exacto en “Mis
anuncios”, sin reiniciar el plazo.

**Prueba independiente**: Confirmar una publicación y consultar la representación privada en
instantes controlados: vencimiento a 360 horas, redondeo de días hacia arriba, límite de 72 horas,
fecha de Perú y ausencia de valores negativos; una cuenta distinta no obtiene esos datos.

### Pruebas de User Story 1

- [x] T007 [P] [US1] Añadir pruebas unitarias en `backend/tests/unit/test_ad_expiration.py` para la duración exacta de 360 horas, redondeo `ceil` de días, `>72 h`, `==72 h`, `0<h<72 h`, `==0`, valores negativos y fechas sin zona horaria.
- [x] T008 [P] [US1] Añadir pruebas de integración en `backend/tests/integration/test_advertiser_ads.py` para que confirmar HU-04 registre `published_at` y `expires_at` en una transacción con diferencia exacta de 360 horas, y que borradores, pagos pendientes/cancelados y fallos de rollback no inicien la vigencia.
- [x] T009 [P] [US1] Añadir pruebas de contrato/privacidad en `backend/tests/contract/test_ad_expiration_api.py` que verifiquen los campos privados de vigencia y que solo el propietario autenticado recibe fecha, días y estado temporal.
- [x] T010 [P] [US1] Añadir pruebas de UI en `frontend/tests/unit/AdvertiserAds.test.tsx` para etiquetas activo/próximo/vencido, fecha y hora en `America/Lima`, días no negativos, borrador sin vigencia y retiro HU-05 preservado.

### Implementación de User Story 1

- [x] T011 [US1] Implementar en `backend/app/ads/repository.py` la lectura de un único `statement_timestamp()` de PostgreSQL para la operación y usarlo en consultas que necesiten clasificar vigencia; devolverlo como `as_of` para evitar mezclar relojes.
- [x] T012 [US1] Actualizar la confirmación de publicación en `backend/app/ads/service.py` para tomar el instante de PostgreSQL una sola vez y asignar `published_at = now` y `expires_at = now + 360 horas` junto con `status=PUBLIC` y la confirmación del pago en la misma transacción, sin cambiar fechas después.
- [x] T013 [US1] Implementar en `backend/app/ads/service.py` el cálculo privado `remaining_days = ceil((expires_at - as_of) / 86400)` mientras no haya vencido, cero al llegar o superar el límite, y `expiry_status` `ACTIVE`, `EXPIRING_SOON`, `EXPIRED` o `NOT_APPLICABLE`; dar precedencia visual a `RETIRED`.
- [x] T014 [US1] Extender `PrivateAdResponse` y su serialización en `backend/app/ads/schemas.py` con `expires_at`, `remaining_days` y `expiry_status`, normalizando timestamps a UTC y sin añadir estos datos a respuestas públicas.
- [x] T015 [US1] Actualizar `frontend/src/features/advertiser/types.ts` y `frontend/src/features/advertiser/MyAdCard.tsx` para mostrar días restantes y fecha exacta con `Intl.DateTimeFormat` locale `es-PE`, `timeZone: "America/Lima"` y etiqueta inequívoca de zona horaria.
- [x] T016 [US1] Actualizar `frontend/src/features/advertiser/MyAdsPage.tsx` para presentar el vencimiento al volver a cargar el listado, preservar la visibilidad privada de anuncios vencidos y evitar mensajes de vencimiento en borradores o registros sin fecha confiable.
- [x] T017 [US1] Completar las pruebas de `backend/tests/unit/test_ad_expiration.py`, `backend/tests/integration/test_advertiser_ads.py`, `backend/tests/contract/test_ad_expiration_api.py` y `frontend/tests/unit/AdvertiserAds.test.tsx`; validar los escenarios de aceptación US1-1 a US1-4 y FR-001–FR-006/FR-010/FR-013–FR-016.

**Checkpoint**: La publicación inicia una sola vigencia de 360 horas y “Mis anuncios” muestra los
datos correctos solo a su propietario.

---

## Phase 4: User Story 2 — Consultar un resumen de vigencias (Priority: P1)

**Meta**: El dashboard del anunciante muestra conteos privados y mutuamente excluyentes de activos,
próximos a vencer y vencidos.

**Prueba independiente**: Con anuncios propios y de otra cuenta en cada límite, el dashboard muestra
los tres totales; exactamente 72 horas se cuenta como próximo, el vencido como vencido y las
categorías vacías como cero.

### Pruebas de User Story 2

- [x] T018 [P] [US2] Añadir prueba de contrato en `backend/tests/contract/test_ad_expiration_api.py` para `GET /api/v1/advertiser/ads/expiration-summary`, respuesta `active`, `expiring_soon`, `expired`, acceso autenticado y rechazo de sesión ausente.
- [x] T019 [P] [US2] Añadir pruebas de agregación y aislamiento en `backend/tests/integration/test_advertiser_ads.py` para `>72 h`, `==72 h`, `0<h<=72 h`, vencimiento exacto, categorías en cero y exclusión de anuncios ajenos, demos, borradores, retirados y filas sin fecha confiable.
- [x] T020 [P] [US2] Añadir pruebas de `frontend/src/features/advertiser/AdvertiserDashboardPage.tsx` en `frontend/tests/unit/AdvertiserDashboardPage.test.tsx` para los tres conteos, cero, carga y error sin mostrar conteos falsos.

### Implementación de User Story 2

- [x] T021 [US2] Añadir a `backend/app/ads/repository.py` una agregación de los anuncios computables filtrada por `owner_advertiser_id` autenticado y clasificada con un único reloj PostgreSQL; excluir `DRAFT`, `RETIRED`, `DEMO` y `expires_at IS NULL`.
- [x] T022 [US2] Añadir el esquema de resumen en `backend/app/ads/schemas.py` y `GET /advertiser/ads/expiration-summary` en `backend/app/ads/router.py`; declarar la ruta estática antes de `/{ad_id}` y no aceptar identificador de anunciante del cliente.
- [x] T023 [US2] Añadir tipos y llamada autenticada al resumen en `frontend/src/features/advertiser/types.ts` y `frontend/src/features/advertiser/api.ts`, alineados con `specs/mejoras/hu-07-vencimiento/contracts/advertiser-ad-expiration.openapi.yaml`.
- [x] T024 [US2] Actualizar `frontend/src/features/advertiser/AdvertiserDashboardPage.tsx` para cargar y mostrar contadores activos (>72 h), próximos a vencer (>0 y ≤72 h) y vencidos (≤0), con estados accesibles de carga/error y valores cero.
- [x] T025 [US2] Ejecutar pruebas de `backend/tests/contract/test_ad_expiration_api.py`, `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/unit/AdvertiserDashboardPage.test.tsx`; validar US2-1 a US2-5 y FR-007–FR-008/FR-016/FR-022–FR-023.

**Checkpoint**: Dashboard y API cuentan solo anuncios del anunciante actual y ubican cada anuncio
computable en una única categoría.

---

## Phase 5: User Story 3 — Aplicar el vencimiento automáticamente (Priority: P1)

**Meta**: Un anuncio desaparece de búsqueda y detalle públicos exactamente al vencer, sin depender
de visitas, scheduler ni eliminación física.

**Prueba independiente**: Consultar búsqueda y detalle antes, exactamente en y después de
`expires_at`; el anuncio aparece antes y se trata como no disponible desde el instante límite,
mientras el propietario conserva su vista privada de vencido.

### Pruebas de User Story 3

- [x] T026 [P] [US3] Añadir pruebas de integración en `backend/tests/integration/test_public_ads.py` para que búsqueda, conteo, paginación y detalle incluyan anuncios vigentes, excluyan anuncios en `expires_at == statement_timestamp()` o posteriores, y conserven anuncios históricos públicos con `expires_at IS NULL`.
- [x] T027 [P] [US3] Añadir pruebas de regresión en `backend/tests/integration/test_advertiser_ads.py` para que un vencido permanezca consultable por su propietario, no se elimine y no vuelva a publicarse mediante edición, simulación o flujos de HU-04/HU-08/HU-09; verificar que `RETIRED` y su auditoría HU-05 no cambian.
- [x] T028 [P] [US3] Añadir el flujo E2E en `frontend/tests/e2e/advertiser-expiration-flow.spec.ts` con fixtures temporales en `_test`: vista privada vencida, exclusión de búsqueda/detalle públicos, resumen y aislamiento entre propietario y visitante.

### Implementación de User Story 3

- [x] T029 [US3] Actualizar `AdRepository.public_query`, `_public_record_query`, `search_public`, `get_public` y `get_public_record` en `backend/app/ads/repository.py` para aplicar en listado, count y detalle `status=PUBLIC AND (expires_at IS NULL OR expires_at > statement_timestamp())`.
- [x] T030 [US3] Actualizar `backend/app/ads/public_router.py` para conservar la respuesta pública uniforme de anuncio no disponible cuando el repositorio excluya un anuncio vencido por ID, sin exponer fechas, estado privado ni motivo de retiro.
- [x] T031 [US3] Ejecutar `backend/tests/integration/test_public_ads.py`, `backend/tests/integration/test_advertiser_ads.py` y `frontend/tests/e2e/advertiser-expiration-flow.spec.ts`; validar US3-1 a US3-5, FR-009–FR-021 y SC-001–SC-007.

**Checkpoint**: Búsqueda/detalle públicos aplican vencimiento en el instante exacto; el dueño conserva
el anuncio y el retiro administrativo conserva precedencia.

---

## Phase 6: Polish y validación transversal

**Propósito**: Verificar calidad, contrato, compatibilidad y experiencia responsive de HU-07.

- [x] T032 [P] Actualizar `specs/mejoras/hu-07-vencimiento/contracts/advertiser-ad-expiration.openapi.yaml` para que refleje exactamente los esquemas, ruta de resumen, autenticación, campos privados y errores implementados.
- [x] T033 [P] Actualizar `specs/mejoras/hu-07-vencimiento/quickstart.md` con comandos y resultados reales para migración, pruebas unitarias/integración, frontend y Playwright, manteniendo fixtures confinados a `_test`.
- [x] T034 [P] Ampliar las pruebas E2E en `frontend/tests/e2e/advertiser-expiration-flow.spec.ts` para escritorio, tableta y móvil; verificar teclado, axe y ausencia de overflow horizontal.
- [x] T035 Ejecutar desde `backend/` `uv run alembic check`, `uv run pytest -q` y `uv run ruff check .`; corregir fallos de migración, persistencia, autorización o regresión vinculados a HU-07.
- [x] T036 Ejecutar desde `frontend/` `npm test -- --run`, `npm run typecheck`, `npm run build` y `npm run test:e2e`; confirmar accesibilidad y responsive de los flujos de anunciante y visitante.
- [x] T037 Revisar `specs/mejoras/hu-07-vencimiento/spec.md`, `plan.md`, `data-model.md`, el contrato OpenAPI y `quickstart.md` para asegurar trazabilidad FR/SC, límites de HU-04/HU-05 y ausencia de alcance de renovación o cobros adicionales.

---

## Dependencias y orden de ejecución

### Dependencias entre fases

- **Setup (Phase 1)**: sin dependencias. T001 es un gate: no iniciar trabajo de implementación hasta
  que la aprobación quede registrada.
- **Fundacional (Phase 2)**: depende del gate T001 y bloquea las tres historias. T003 precede a
  T004; T005 y T006 requieren que T004 haya aplicado el esquema.
- **US1 (Phase 3)**: depende del esquema fundacional. Las pruebas T007–T010 pueden prepararse en
  paralelo; la lógica de cálculo/publicación precede a la serialización y UI.
- **US2 (Phase 4)**: depende de que `expires_at` y el cálculo temporal estén disponibles desde US1.
  Pruebas de contrato, agregación y UI pueden prepararse en paralelo; el endpoint depende de la
  agregación y el dashboard depende del contrato.
- **US3 (Phase 5)**: depende de los campos temporales de Phase 2 y la publicación calculada de US1.
  Pruebas públicas/regresión/E2E pueden prepararse en paralelo; el filtro público no requiere que el
  dashboard US2 esté terminado.
- **Polish (Phase 6)**: depende de las tres historias deseadas; las tareas documentales y responsive
  pueden paralelizarse con archivos distintos, pero los gates finales siguen a la integración.

### Grafo de dependencias

```text
T001 → T003 → T004 → T005/T006
                    └→ US1 (T007–T017)
                           ├→ US2 (T018–T025)
                           └→ US3 (T026–T031)
                                  US2 y US3 pueden avanzar en paralelo tras US1
US1 + US2 + US3 → Polish (T032–T037)
```

## Oportunidades de paralelización

- Tras el gate y el esquema, preparar en paralelo las pruebas unitarias, integración, contrato y UI
  de US1 (T007–T010); la implementación de una misma historia conserva el orden descrito.
- Después de US1, las pruebas/agregación/UI del dashboard (US2) y las pruebas/filtros públicos
  (US3) pueden trabajarse en paralelo en archivos distintos.
- En Polish, contrato, quickstart y E2E responsive (T032–T034) son paralelizables; los gates T035 y
  T036 se pueden ejecutar en paralelo cuando la integración esté congelada.

## Ejemplos de ejecución paralela

```text
# Tras completar la base de datos, preparar las pruebas independientes de US1:
T007 backend/tests/unit/test_ad_expiration.py
T008 backend/tests/integration/test_advertiser_ads.py
T009 backend/tests/contract/test_ad_expiration_api.py
T010 frontend/tests/unit/AdvertiserAds.test.tsx

# Tras US1, avanzar en paralelo en dashboard y visibilidad pública:
US2: T018–T025 (resumen privado)
US3: T026–T031 (exclusión pública y conservación del anuncio)
```

## Estrategia de implementación

1. Completar y registrar el gate de aprobación; no implementar antes.
2. Completar migración y compatibilidad histórica.
3. Entregar **MVP: US1**, verificando persistencia, cálculo y presentación privada de fecha/días.
4. Incorporar US2 para conteos agregados del dashboard.
5. Incorporar US3 para exclusión pública exacta y validar el flujo integral.
6. Ejecutar Polish y todos los gates documentados.

## Validación del formato

- Todas las tareas tienen casilla sin completar, ID secuencial y ruta concreta.
- Las tareas de historias incluyen etiqueta `[US1]`, `[US2]` o `[US3]`.
- `[P]` se usa solo para tareas de prueba/documentación independientes o preparables en archivos
  distintos.
- No se incluye trabajo de renovación, cobro adicional, scheduler ni republicación.
