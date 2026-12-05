# Implementation Plan: HU-04 Pago simulado y publicación de anuncios

**Branch**: `hu-04-pagos` | **Date**: 2026-11-27 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/release-2/hu-04-pagos/spec.md`

**Plan vigente del flujo de pago:** [HU-04.1 — Envío de comprobante](comprobantes/plan.md).
Este plan documenta la simulación anterior.

## Summary

HU-04 cambiará el flujo de creación de anuncios de anunciante: los anuncios nuevos se guardarán
como `DRAFT` y permanecerán privados hasta que su propietario complete una simulación explícita
por S/ 5.00. El sistema mostrará que no existe cobro real, registrará tanto los intentos pendientes
como las decisiones confirmadas o canceladas, y publicará el anuncio solo al confirmar.

Se añadirá `published_at` nullable al modelo existente `Ad` y una tabla dedicada
`simulated_payments`, con importe/moneda del lado servidor, estado, propietario, versión del
anuncio y marcas temporales. La activación será una transacción PostgreSQL atómica. La fila `Ad`
se bloqueará antes que la operación simulada, se revalidarán propiedad, estado y versión, y los
índices únicos parciales garantizarán como máximo una operación pendiente y una confirmada por
anuncio. Los anuncios públicos anteriores y los demos conservarán su estado; no habrá backfill de
pagos ni alteración de su fecha.

FastAPI extenderá los módulos `ads` existentes con endpoints privados de inicio, confirmación y
cancelación. React ampliará el formulario de creación y “Mis anuncios” con un resumen accesible
de demostración y estados actualizados. La búsqueda y el detalle públicos ya consultan por
`status=PUBLIC`, por lo que seguirán funcionando sin cambios de contrato.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript 7.0; React 19

**Primary Dependencies**: FastAPI 0.120+, Pydantic 2, SQLAlchemy 2 async, asyncpg; React Router
7, Vite 6, Tailwind CSS 4

**Storage**: PostgreSQL existente; `ads` ampliada con `published_at`, nueva tabla
`simulated_payments`; `advertisers` sin cambios

**Testing**: pytest + pytest-asyncio + HTTPX sobre PostgreSQL; Vitest + Testing Library;
Playwright + axe-core

**Target Platform**: Aplicación web responsive; API y frontend desplegables por separado

**Project Type**: Aplicación web con frontend SPA y servicio REST

**Performance Goals**: Tras confirmar, el estado del anuncio y su visibilidad pública deben
actualizarse en menos de 5 segundos (SC-007). El éxito se obtiene de la respuesta transaccional,
sin una segunda consulta de lectura obligatoria.

**Constraints**: S/ 5.00 PEN constante; simulación sin integración financiera; propietario
derivado de sesión; sesión + CSRF en escritura; transición única `DRAFT → PUBLIC`; control
optimista por versión; transacción atómica; sin pagos retroactivos; HU-07 solo consume
`published_at`, no se implementa vencimiento.

**Scale/Scope**: Cambio acotado al módulo backend `ads`, una migración aditiva, flujo de creación,
tarjetas y activación en el feature frontend `advertiser`, contrato REST y pruebas de regresión.

## Constitution Check

*GATE: Evaluado antes de Phase 0 y verificado nuevamente después del diseño.*

| Gate constitucional | Evaluación pre-diseño | Evaluación post-diseño |
|---|---|---|
| Valor y criterios verificables | PASS: HU-04 define borrador, confirmación/cancelación y publicación con criterios medibles | PASS: cada transición tiene respuesta, persistencia y criterio de visibilidad verificable |
| Seguridad y privacidad | PASS: exige sesión, propiedad y ausencia de datos financieros reales | PASS: sesión + CSRF; cada query se limita por propietario; se bloquea y valida el anuncio antes de escribir |
| Arquitectura modular | PASS: reutiliza React, FastAPI, PostgreSQL y REST existentes | PASS: router → servicio → repositorio; página/lista → cliente REST; no se añade proveedor externo |
| Pruebas automatizadas | PASS: especificación incluye errores, duplicidad, concurrencia y búsquedas | PASS: tests de esquema, integración PostgreSQL, contrato, frontend, autorización y E2E |
| Experiencia accesible y responsive | PASS: confirmación/cancelación accesibles, con teclado y viewports definidos | PASS: el plan reutiliza componentes del anunciante y requiere axe/overflow en escritorio, tableta y móvil |
| Límites de producto | PASS condicionado: HU-04 está en `mejoras/`; pagos fuera de Release 1 requieren aprobación de especificación y plan antes de implementar | PASS condicionado al mismo gate; no se incorpora HU-04 al alcance de Release 1 ni se añaden Yape, pasarelas, recibos o vencimiento |
| Cambios de esquema explícitos | PASS: los registros y `published_at` son necesarios para los requisitos de auditoría funcional y HU-07 | PASS: migración aditiva `0007`, sin backfill destructivo ni cambios a sesiones, anunciantes o datos de anuncios existentes |

### Governance and compatibility decision

La constitución v1.0 ubica pagos fuera de Release 1 y exige una especificación y un plan aprobados
para trabajo posterior. HU-04 permanece bajo `specs/release-2/`; este plan no modifica la constitución
ni incluye pagos en Release 1. El alcance y este plan fueron aprobados como mejora posterior mediante
la solicitud explícita de implementación del 27 de noviembre de 2026.

La regla de la constitución de crear anuncios como borradores coincide con HU-04, pero contradice
la HU-02 implementada, que crea anuncios públicos inmediatamente. Para HU-04, los nuevos anuncios
se crearán en borrador; la política se aplicará a creaciones posteriores al despliegue. No se
convertirán a borrador ni se alterarán los anuncios públicos ya existentes, y no se generarán
pagos retroactivos. La transición solicitada es aditiva y respeta las reglas existentes de
visibilidad `status=PUBLIC`.

## Project Structure

### Documentation (this feature)

```text
specs/release-2/hu-04-pagos/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── advertiser-payment-simulation.openapi.yaml
└── tasks.md                                      # Se generará después de aprobar el plan
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── ads/
│   │   ├── models.py                             # Ad.published_at y SimulatedPayment
│   │   ├── schemas.py                            # AdCreateRequest y respuestas de activación
│   │   ├── repository.py                         # locks y persistencia de pago
│   │   ├── service.py                            # borrador, elegibilidad y transición de publicación
│   │   └── router.py                             # inicio, confirmación y cancelación
│   ├── auth/dependencies.py                      # AuthDependency y CsrfDependency existentes
│   └── api/v1/router.py                          # router de ads existente
├── migrations/versions/
│   └── 0007_simulated_payments.py                # published_at, tabla, constraints e índices
└── tests/
    ├── unit/test_ad_schemas.py                   # validación y defaults de estado
    ├── integration/test_advertiser_ads.py        # propiedad, estados, transacciones y atomicidad
    ├── integration/test_database_foundation.py   # migración y constraints
    └── contract/test_advertiser_payment_api.py   # contrato de activación

frontend/
├── src/
│   ├── app/AppRouter.tsx                         # ruta privada de simulación
│   └── features/advertiser/
│       ├── CreateAdPage.tsx                      # informa que guardar crea un borrador
│       ├── MyAdsPage.tsx                         # éxito, error y actualización local
│       ├── MyAdCard.tsx                          # acción Activar solo en borradores
│       ├── PaymentSimulationPage.tsx             # resumen y decisión explícita
│       ├── api.ts                                # begin/confirm/cancel
│       └── types.ts                              # estado, respuesta y simulación
└── tests/
    ├── unit/AdvertiserAds.test.tsx               # creación borrador y flujo de activación
    └── e2e/advertiser-payment-flow.spec.ts       # flujo por viewport y regresión pública
```

**Structure Decision**: Se conserva la SPA React y el API FastAPI existentes. La operación se
añade al dominio `ads`, porque el anuncio determina elegibilidad, titularidad y transición de
visibilidad. No se crea un microservicio, módulo de gateway, proveedor de pago ni frontend
separado. La tabla de pagos es el único nuevo agregado de persistencia.

## Design Decisions

### 1. Modelo de datos y estados

#### `ads`

- Reutilizar `status` existente (`DRAFT`/`PUBLIC`), `owner_advertiser_id`, `source`,
  `updated_at`, filtros y serialización privada existentes.
- Añadir `published_at TIMESTAMPTZ NULL`.
- Para anuncios creados bajo HU-04:
  - `DRAFT` → `published_at = NULL`.
  - `PUBLIC` tras pago confirmado → `published_at` fijado una sola vez por el servidor.
- Los demos y publicaciones existentes mantienen sus valores y pueden conservar
  `published_at = NULL`; no se rellena con fechas inferidas.
- No añadir `PAYMENT_PENDING` al enum de anuncio: el anuncio sigue siendo borrador durante toda
  la simulación pendiente.

#### `simulated_payments`

Registro por anuncio e intento de activación. Campos previstos:

| Campo | Regla |
|---|---|
| `id` | UUID generado por el servidor; identificador del intento |
| `ad_id` | FK a `ads.id`, requerido; eliminación en cascada solo junto al borrador eliminado según HU-09 |
| `advertiser_id` | FK a `advertisers.id`, requerido; propietario que inició el intento |
| `amount` | `NUMERIC(5,2)`, requerido y limitado por constraint a `5.00` |
| `currency` | Código fijo `PEN`; no se acepta desde el cliente |
| `status` | `PENDING`, `CONFIRMED` o `CANCELLED` |
| `ad_updated_at` | Versión del anuncio revisada al iniciar, requerida para confirmar |
| `created_at` | Inicio del intento |
| `decided_at` | Nullable mientras `PENDING`; requerido al confirmar o cancelar |

Reglas de integridad:

- CHECK de importe y moneda fijos; CHECK de coherencia entre estado y `decided_at`.
- FK de `ad_id` y `advertiser_id`; el servicio vuelve a comprobar que el anunciante de la
  operación coincide con `Ad.owner_advertiser_id`.
- Índice único parcial por `ad_id` para `PENDING`: como máximo un intento abierto por anuncio.
- Índice único parcial por `ad_id` para `CONFIRMED`: como máximo una activación pagada por anuncio.
- Índice por `ad_id, created_at` para recuperar el intento vigente y, si se requiere, el historial
  interno de la operación.
- Varios intentos `CANCELLED` son válidos y no bloquean un intento nuevo.
- No almacenar método financiero, token, tarjeta, teléfono, código de autorización, comprobante ni
  respuesta de un proveedor.

#### Política de borrado compatible con HU-09

HU-09 permite eliminar borradores. La FK de simulación a anuncio usa `ON DELETE CASCADE`, de modo
que eliminar permanentemente el borrador retire también sus intentos pendientes/cancelados. Un
anuncio publicado no es eliminable por HU-09 y, una vez confirmado, la operación permanece asociada.
Esta política respeta el ciclo de vida vigente y no introduce una retención/auditoría financiera
que HU-04 no solicita.

### 2. Estados y transiciones

**Anuncio**

```text
Nuevo → DRAFT
DRAFT + pago PENDING → DRAFT
DRAFT + pago CANCELLED → DRAFT
DRAFT + pago CONFIRMED → PUBLIC (published_at se fija una vez)
PUBLIC → PUBLIC (HU-04 no permite reactivar, republicar ni cobrar de nuevo)
```

**Operación simulada**

```text
PENDING → CONFIRMED
PENDING → CANCELLED
CONFIRMED y CANCELLED son terminales
```

- Crear/consultar un intento pendiente nunca cambia la visibilidad.
- Una falla técnica durante la confirmación revierte la transacción; el intento permanece
  `PENDING`, no genera confirmación y puede reintentarse o cancelarse.
- Una repetición de confirmación después de una confirmación exitosa responde conflicto
  `409 already_published`; no crea otra operación ni modifica `published_at`.
- Una confirmación obsoleta por edición devuelve `409 payment_conflict` y no publica. El propietario
  vuelve a “Mis anuncios” para iniciar un intento ligado a la versión vigente; el backend cierra el
  pendiente obsoleto al abrir el nuevo.
- Cancelar un intento `PENDING` lo marca `CANCELLED`; repetir la cancelación del mismo intento
  puede responder con su representación terminal sin crear nuevos registros.

### 3. Operaciones REST

Todos los paths se encuentran bajo `/api/v1`. El anunciante se deriva exclusivamente de
`AuthDependency`; nunca se aceptan `advertiser_id`, propietario, estado, importe ni moneda como
autoridad del cliente.

| Método y ruta | Acceso | Propósito y respuestas principales |
|---|---|---|
| `POST /advertiser/ads` | Sesión + CSRF | Crear anuncio `DRAFT`; `201 PrivateAdResponse` |
| `GET /advertiser/ads/{ad_id}` | Sesión | Consultar anuncio propio, incluyendo estado y `published_at` |
| `POST /advertiser/ads/{ad_id}/payment-simulations` | Sesión + CSRF | Iniciar o recuperar el único intento `PENDING`; `201` nuevo o `200` ya existente |
| `POST /advertiser/ads/{ad_id}/payment-simulations/{payment_id}/confirm` | Sesión + CSRF | Confirmar el intento y publicar atómicamente; `200 ActivationResponse` |
| `POST /advertiser/ads/{ad_id}/payment-simulations/{payment_id}/cancel` | Sesión + CSRF | Cancelar el pendiente; `200 PaymentSimulationResponse` |
| `GET /ads` y `GET /ads/{id}` | Público | Sin cambio de contrato; siguen filtrando `status=PUBLIC` |

#### Inicio

- Body vacío; la ruta identifica el anuncio.
- Query de repositorio filtra `id`, `source=ADVERTISER` y `owner_advertiser_id` de sesión.
- El servicio bloquea la fila del anuncio, verifica `DRAFT`, reutiliza el pendiente existente si su
  versión coincide o crea uno con `amount=5.00`, `currency=PEN` y `ad_updated_at=Ad.updated_at`.
- Si existe un pendiente ligado a una versión anterior, lo marca `CANCELLED` y crea el nuevo
  intento; una simulación obsoleta no se reabre.
- `201` cuando se crea, `200` cuando se recupera un pendiente válido: el reintento no multiplica
  intentos abiertos.
- Respuesta incluye `payment_id`, importe, moneda, estado `PENDING`, resumen mínimo del anuncio,
  versión guardada y advertencia fija “Demostración: no se realizará ningún cobro real”.

#### Confirmación

- Body vacío; importe, moneda, propietario y resultado son solo del servidor.
- Bloqueo en orden consistente: primero anuncio (ID + propietario + procedencia), luego operación
  (ID + `ad_id`).
- Validar que el anuncio sigue en borrador, que la operación está pendiente, que su propietario
  coincide y que `Ad.updated_at == payment.ad_updated_at`.
- En una transacción: fijar pago `CONFIRMED` y `decided_at`; cambiar anuncio a `PUBLIC` y asignar
  `published_at` una vez; flush y commit conjunto.
- `200 ActivationResponse` devuelve operación confirmada y anuncio privado actualizado, incluido
  estado público y `published_at`.

#### Cancelación

- Bloquear anuncio y operación; exigir titularidad, relación correcta y estado `PENDING`.
- Cambiar únicamente la operación a `CANCELLED` y guardar `decided_at`; el anuncio continúa
  `DRAFT`, sin tocar `updated_at` o `published_at`.
- No se expone una acción de cancelar sobre operaciones terminales, salvo respuesta idempotente
  de la misma cancelación.

#### Errores comunes

- `401 http_error`: falta sesión o expiró/revocó.
- `403 http_error`: CSRF ausente o inválido.
- `404 ad_not_available`: anuncio ajeno, inexistente, demo o no legible; respuesta uniforme.
- `404 payment_not_available`: operación ajena, inexistente o asociada a otro anuncio.
- `409 ad_not_activatable`: anuncio dejó de ser borrador.
- `409 payment_conflict`: versión editada desde que se inició la simulación.
- `409 payment_already_decided`: intento cancelado u otro estado terminal.
- `409 already_published`: segunda activación de un anuncio público.
- `422 validation_error`: UUID malformado o body con campos no admitidos, según el manejador común.
- `500 internal_error`: error no esperado; rollback completo y sin mensaje de éxito.

No se agrega `GET` de historial ni se exponen pagos en rutas públicas; no son requisitos de HU-04.

### 4. Autorización, CSRF y deduplicación

- Todas las rutas de inicio/confirmación/cancelación llevan `AuthDependency` y `CsrfDependency`.
- Cada acceso usa el anunciante en la sesión y una consulta acotada por `Ad.id`, `Ad.source` y
  `Ad.owner_advertiser_id`; no se confía en el guard de React.
- El `POST` de inicio bloquea el anuncio. Si ya está público, rechaza; si existe un pendiente
  vigente para ese anuncio, devuelve el mismo intento; si quedó obsoleto por una edición, lo
  cancela y sustituye. Así, doble clic o reintento de red no crea intentos pendientes duplicados.
- Confirmar/cancelar siempre vuelve a consultar y bloquear los registros; no se autoriza con
  datos precargados de UI.
- Las constraints parciales de PostgreSQL son la defensa final de concurrencia. El servicio mapea
  colisión única a un resultado controlado y no filtra SQL ni datos de otro propietario.
- Las operaciones usan transacciones de sesión existentes. Todo error de servicio produce rollback;
  no se confirma por separado el pago o el estado público.
- CSRF se administra por el cliente REST común mediante la cookie/header existentes; CORS y
  cookies no cambian.

### 5. Flujo React

- En `CreateAdPage`, sustituir la promesa de publicación inmediata por una indicación clara: guardar
  crea un borrador y la activación posterior es una simulación de S/ 5.00.
- El endpoint de creación devuelve `DRAFT`; navegar a “Mis anuncios” con estado `createdDraft`.
- `MyAdCard` muestra el estado actual. Solo tarjetas `DRAFT` muestran **Editar**, **Eliminar** y
  **Activar publicación**; una tarjeta `PUBLIC` no muestra acciones de borrador ni activación.
- La acción **Activar publicación** navega a una ruta privada
  `/anunciante/anuncios/:id/activar`, que obtiene/crea el intento pendiente y muestra:
  - título del anuncio y resumen;
  - precio fijo S/ 5.00;
  - aviso prominente de demostración/no cobro real;
  - botones **Confirmar simulación** y **Cancelar**;
  - estados loading, submitting, success y error; el doble envío se bloquea.
- Confirmar actualiza la representación del anuncio desde la respuesta, informa éxito y vuelve a
  “Mis anuncios”; el listado refrescado/local se muestra como público y elimina la acción de pago.
- Cancelar usa el endpoint explícito, retorna al listado, mantiene `DRAFT` y presenta confirmación de
  que no se publicó; el intento queda registrado como cancelado.
- Errores `401` redirigen al login; `404` explica que el anuncio no está disponible; `409` informa
  que el estado cambió y ofrece regresar/recargar o volver a iniciar sobre la versión actual;
  `422` muestra errores; fallos de red/`500` conservan el contexto sin éxito falso.
- La interfaz nunca presenta campos para método de pago, tarjeta, cuenta, teléfono de billetera o
  comprobante.
- Se conserva el cliente REST existente, el componente de errores, la navegación protegida,
  semántica/teclado y estilos responsive.

### 6. Publicación y HU-07

- No cambiar búsqueda/detalle pública: `AdRepository.public_query`,
  `_public_record_query` y `get_public*` ya exigen `status=PUBLIC`.
- La confirmación actualiza la misma fila; después del commit el anuncio aparece en los endpoints
  públicos existentes y en el listado privado.
- `published_at` se escribe solo en el primer paso exitoso `DRAFT → PUBLIC`. Para anuncios antiguos
  permanece nullable; no fabricar una fecha histórica.
- HU-07 podrá calcular sus 15 días usando este timestamp UTC. HU-04 no define el comportamiento al
  vencer ni incluye cron, retiro, renovación o publicación automática posterior.

## Database Impact

Se requiere migración aditiva `backend/migrations/versions/0007_simulated_payments.py`, posterior a
`0006_advertiser_profile.py`:

1. Añadir `ads.published_at TIMESTAMPTZ NULL`.
2. Crear `simulated_payments` con las columnas, FK y CHECK descritas en
   [data-model.md](data-model.md).
3. Añadir índices de consulta y dos índices únicos parciales: uno para `PENDING` y otro para
   `CONFIRMED` por `ad_id`.
4. No actualizar `status` ni fechas de filas existentes; no crear pagos retroactivos.
5. `downgrade` elimina primero la tabla/índices y luego `published_at`; se advierte que downgrade
   descarta el registro de simulaciones del alcance HU-04.

Verificar migración desde base vacía y desde `0006`; pruebas deben insertar anuncios históricos
`PUBLIC`, anuncios nuevos `DRAFT`, múltiples cancelados, un único pendiente y un confirmado, y
reproducir colisiones de constraints. No alterar la constraint de visibilidad existente:
`ads` ya admite `ADVERTISER/DRAFT` y `ADVERTISER/PUBLIC`.

## Test Strategy

### Backend unit tests

- `AdCreateRequest` mantiene validación de contenido, ubicación y contacto; omite `status`,
  propietario e importe del input.
- Construcción de nuevos anuncios produce `DRAFT`.
- Respuestas de pago fijan `5.00`, `PEN`, disclaimer y estados sin permitir override.
- Tabla de transiciones para `PENDING → CONFIRMED/CANCELLED`, y terminalidad de estados finales.

### Backend integration/contract/security tests

- Creación válida persiste `DRAFT`; un error de validación no crea anuncio.
- DRAFT no aparece en búsqueda ni detalle; tras confirmación sí aparece en filtro coincidente y
  tiene detalle público.
- Confirmación persiste anuncio, operación y timestamp; fallo forzado durante flush/commit revierte
  los tres.
- Prueba de cada estado y rechazo: `DRAFT`, `PUBLIC`, `DEMO`, borrado, edición después del inicio,
  pago cancelado y pago confirmado.
- Autorización para anunciante A contra anuncio/pago B, sesión ausente/expirada/revocada y CSRF
  ausente/inválido; uniformidad `404` para anuncio ajeno/inexistente/demo.
- Enviar importe, moneda, propietario o estado en request produce `422` por `extra="forbid"` o no
  tiene efecto; ninguna respuesta/log contiene datos financieros.
- Inicio repetido devuelve el mismo pending; confirmación/cancelación repetida no duplica efecto.
- Ejecutar dos confirmaciones realmente concurrentes sobre PostgreSQL con barrera: exactamente un
  `CONFIRMED`, un anuncio `PUBLIC`, una sola fecha y como máximo un resultado exitoso.
- Constraints prueban unicidad parcial y FK/cascade al borrar un borrador permitido por HU-09.
- Contrato OpenAPI cubre auth, CSRF, casos 201/200/401/403/404/409/422/500 y advertencia de
  demostración.

### Frontend unit and end-to-end tests

- Creación comunica “borrador”; respuesta lo lleva a “Mis anuncios”.
- Acción Activar solo para `DRAFT`; navegación privada e intentos anónimos no revelan anuncio.
- Resumen evidencia S/ 5.00 y demostración; Confirmar envía una sola solicitud y actualiza el
  listado a `PUBLIC`; Cancelar mantiene `DRAFT`.
- Errores 404/409/500 y doble clic no muestran éxito falso y preservan el anuncio.
- E2E propietario crea → borrador invisible públicamente → activa → listado público/detalle visible;
  otro anunciante no obtiene acceso; una segunda confirmación no duplica la operación.
- Regresión HU-08 (editar borrador), HU-09 (eliminar borrador), autenticación, búsqueda y detalle.
- Axe/teclado y ausencia de overflow en viewports desktop, mobile y tablet.

## Implementation Sequence

1. **Gate de alcance**: aprobar esta especificación y plan como mejora posterior a Release 1 antes
   de iniciar implementación.
2. **Contrato y datos**: revisar estados/errores; añadir pruebas de contrato y esquema; implementar
   migración `0007`, modelo, constraints e índices.
3. **Creación en borrador**: cambiar la creación de anuncios nuevos a `DRAFT`, adaptar texto y
   pruebas. Validar que anuncios públicos anteriores continúan intactos.
4. **Servicio/REST de simulación**: inicio idempotente, cancelación, confirmación y transacción con
   bloqueo; controles de propiedad, CSRF, versión, atomicidad y colisiones únicas.
5. **Interfaz privada**: actualizar tarjeta/listado y crear resumen accesible; sincronizar el
   estado desde la respuesta confirmada.
6. **Pruebas de integración**: completar matriz de errores, aislamiento, persistencia, concurrencia,
   búsquedas y regresión HU-08/HU-09.
7. **E2E y gates**: fixture exclusivamente `_test`, recorrido desktop/mobile/tablet, axe, overflow,
   lint, tipos, build y revisión de OpenAPI/migración.

## Complexity Tracking

No se proponen proyectos, servicios externos ni dependencias nuevos. La tabla de intentos y el
timestamp de publicación son complejidad requerida por el registro explícito de simulaciones, la
unicidad concurrente y la futura integración con HU-07.
