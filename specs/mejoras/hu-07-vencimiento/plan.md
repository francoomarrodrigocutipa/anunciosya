# Implementation Plan: HU-07 Vencimiento automático de anuncios

**Branch**: `mejoras/hu-07-vencimiento` | **Date**: 2026-11-28 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/mejoras/hu-07-vencimiento/spec.md`

## Summary

HU-07 añadirá una fecha de vencimiento calculada una sola vez al publicar cada anuncio elegible:
`expires_at = published_at + 15 días exactos (360 horas)`. La fecha se guardará como
`TIMESTAMPTZ`; publicación y expiración usarán instantes UTC y la presentación privada los
convertirá a `America/Lima`.

No se añadirá un proceso cron ni un worker. PostgreSQL evaluará `expires_at` contra su reloj en
cada consulta pública, privada y de resumen. Esto hace que la exclusión pública sea efectiva en el
instante límite aunque no haya visitas ni tareas en segundo plano, y evita depender de que un
proceso local permanezca activo. El estado de flujo `PUBLIC` se conserva; el estado temporal
`ACTIVE`, `EXPIRING_SOON` o `EXPIRED` se deriva de las fechas. `RETIRED` conserva precedencia y su
auditoría de HU-05.

“Mis anuncios” incluirá fecha y hora, días restantes y estado temporal. El dashboard obtendrá un
resumen privado agregado por propietario. Una migración aditiva añadirá `expires_at`, completará
solo publicaciones con `published_at` confiable e indexará vencimientos consultados. No se
inventarán fechas para filas históricas sin timestamp.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript; React 19

**Primary Dependencies**: FastAPI, Pydantic 2, SQLAlchemy 2 async, asyncpg, Alembic; React Router,
Vite, Tailwind CSS; sin dependencia de scheduler nueva

**Storage**: PostgreSQL existente; `ads.published_at` existente y nueva columna nullable
`ads.expires_at TIMESTAMPTZ`

**Testing**: pytest / pytest-asyncio / HTTPX con PostgreSQL; Vitest / Testing Library; Playwright
con axe-core

**Target Platform**: SPA responsive y API REST locales, desplegables por separado

**Project Type**: Aplicación web existente (frontend SPA + backend modular)

**Performance Goals**: La búsqueda y el detalle públicos excluyen los anuncios vencidos en la
misma consulta después del límite temporal; el resumen de vigencia usa agregación en PostgreSQL y
no carga todos los anuncios para contarlos en React.

**Constraints**: Vigencia fija de 360 horas; persistencia en UTC mediante `TIMESTAMPTZ`; decisión
de vencimiento basada en reloj de PostgreSQL; propiedad exigida en toda lectura privada; ningún
cron/worker obligatorio; sin renovación, cobro ni republicación; sin cambiar la decisión terminal
`RETIRED`; sin backfill inferido de anuncios sin `published_at`.

**Scale/Scope**: Cambio acotado al módulo backend `ads`, una migración secuencial posterior a
`0010`, respuestas privadas y un endpoint de resumen; cambios en “Mis anuncios” y dashboard del
anunciante. Sin servicios, dependencias o infraestructura nuevos.

## Constitution Check

*GATE: Evaluado antes del diseño y verificado nuevamente después del diseño.*

| Gate constitucional | Evaluación pre-diseño | Evaluación post-diseño |
|---|---|---|
| Valor y criterios verificables | PASS: HU-07 define plazo, límites, visibilidad y acceso privado con escenarios comprobables | PASS: cada categoría y límite temporal tiene un cálculo, campo/consulta y prueba identificables |
| Seguridad y privacidad | PASS: fechas y resumen pertenecen a los datos privados del anunciante | PASS: consultas de propietario se restringen por ID de sesión; resumen agregado no acepta propietario del cliente; campos de vencimiento no se añaden a respuestas públicas |
| Arquitectura modular | PASS: React, FastAPI, PostgreSQL y REST existentes son suficientes | PASS: dominio `ads` conserva lógica de vigencia, UI `advertiser` consume el API; no hay worker ni servicio paralelo |
| Pruebas automatizadas | PASS: la especificación requiere probar límites exactos, visibilidad y no solapamiento | PASS: pruebas unitarias con reloj fijo, integración PostgreSQL, contrato, autorización, UI y E2E cubren la matriz |
| Experiencia accesible y responsive | PASS: se incorporan indicadores de estado y conteos del dashboard | PASS: etiquetas textuales acompañan color/íconos; pruebas teclado, axe y overflow para desktop/tablet/mobile |
| Límites de producto | PASS condicionado: expiración automática está fuera de Release 1; se mantiene como mejora aprobada antes de implementar | PASS condicionado a aprobación explícita de especificación y plan; no se incorporan renovación, cobros adicionales ni republicación |
| Cambios de esquema explícitos | PASS: `published_at` ya existe y `expires_at` requiere migración aditiva | PASS: revisión `0011` agrega columna, constraint e índice; backfill solo desde instantes existentes confiables, sin alterar retiro ni datos de pago |

### Governance and compatibility decision

La constitución excluye el vencimiento automático de Release 1 y exige aprobación de la especificación
y el plan para una mejora posterior. Este plan no cambia el alcance de Release 1 ni, por sí solo,
autoriza la implementación. La aprobación debe quedar documentada antes de iniciar tareas de código.

HU-04 ya fija `published_at` al confirmar la publicación. La integración añadirá la fecha de
vencimiento dentro de esa misma transición, manteniendo ambas fechas inmutables después. Las filas
existentes con `published_at` confiable recibirán un vencimiento calculado desde esa fecha; las que
no tengan timestamp conservarán `expires_at = NULL` y su comportamiento actual. HU-05 mantiene
`RETIRED` y su motivo/actor/instante: el ciclo de vencimiento no lo sustituye ni lo revierte.

## Project Structure

### Documentation (this feature)

```text
specs/mejoras/hu-07-vencimiento/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── advertiser-ad-expiration.openapi.yaml
└── tasks.md                                  # Se generará tras aprobar el plan
```

### Source Code (repository root)

```text
backend/
├── app/ads/
│   ├── models.py                             # expires_at y estado temporal derivado
│   ├── repository.py                         # filtro público temporal y resumen por propietario
│   ├── service.py                            # fecha de publicación/vencimiento y contadores
│   ├── schemas.py                            # fecha, días restantes y estado privado
│   └── router.py                             # resumen privado del dashboard
├── migrations/versions/
│   └── 0011_ad_expiration.py                 # columna, backfill confiable, constraint e índice
└── tests/
    ├── unit/                                 # límites de cálculo y contrato de salida
    ├── integration/                          # persistencia, filtros públicos, owner y agregación
    └── contract/                             # respuestas y autorización del resumen

frontend/src/features/advertiser/
├── api.ts                                    # lectura privada del resumen
├── types.ts                                  # fechas, días y estado de vigencia
├── MyAdCard.tsx                              # estado y vencimiento por anuncio
├── MyAdsPage.tsx                             # actualización y presentación del listado
└── AdvertiserDashboardPage.tsx               # resumen de conteos

frontend/tests/
├── unit/                                     # cálculo/presentación, vacío y fallos
└── e2e/                                      # expiración, resumen y exclusión pública
```

**Structure Decision**: Se mantiene el monolito modular y la SPA actual. La fecha y reglas de
vigencia pertenecen al agregado `Ad`; el backend calcula las representaciones privadas y conserva
el aislamiento por propietario. React presenta los valores recibidos sin convertirse en autoridad
para decidir la visibilidad. No se añade servicio, cola, cron, scheduler ni nueva dependencia.

## Design Decisions

### 1. Modelo temporal y transición de publicación

- Reutilizar `Ad.published_at` como origen temporal y añadir `Ad.expires_at`, nullable,
  `TIMESTAMPTZ`.
- En la transacción existente de confirmación HU-04, obtener un único instante desde PostgreSQL
  (`statement_timestamp()`), normalizarlo a UTC y asignar `published_at = now`,
  `expires_at = now + 360 horas`. Ambos campos se escriben junto al estado `PUBLIC` y el pago
  confirmado; un rollback no deja una fecha parcial.
- Definir duración como 15 × 24 horas, no como días calendario en hora local. PostgreSQL compara
  instantes `TIMESTAMPTZ`; Python trabaja con datetimes conscientes de zona horaria en UTC. Ningún
  valor local-naive se acepta para cálculos.
- No modificar estas fechas en edición, retiro, listados, reintentos ni cancelaciones. Un borrador
  o simulación pendiente/cancelada permanece con ambas fechas nulas.
- No añadir `EXPIRED` al enum `ad_status`: esa columna representa el flujo existente
  (`DRAFT`/`PUBLIC`/`RETIRED`). Para respuestas privadas se calcula `expiry_status`:
  `ACTIVE`, `EXPIRING_SOON`, `EXPIRED` o `NOT_APPLICABLE`. La etiqueta de ciclo de vida no reescribe
  `status=PUBLIC` ni altera la terminalidad de `RETIRED`.
- En un anuncio `RETIRED`, prevalece “Retirado”; no se incluye en los tres grupos del resumen. Si
  fue publicado, se conservan `published_at` y `expires_at` originales; si fue retirado desde
  borrador, ambos siguen nulos. El vencimiento no modifica datos de auditoría HU-05.

### 2. Migración y compatibilidad histórica

Crear `backend/migrations/versions/0011_ad_expiration.py`, descendiente de `0010`:

1. Añadir `expires_at TIMESTAMPTZ NULL`.
2. Para anuncios de anunciante con `published_at IS NOT NULL`, completar
   `expires_at = published_at + INTERVAL '360 hours'`. Incluir filas publicadas o posteriormente
   retiradas: la fecha documenta la vigencia que comenzó al publicar y no cambia su estado actual.
3. Dejar nulo `expires_at` cuando no exista `published_at`; no deducir el inicio desde `created_at`,
   `updated_at` ni pagos.
4. Añadir una constraint que permita `expires_at` nulo y, cuando tenga valor, exija
   `published_at IS NOT NULL`, procedencia `ADVERTISER` y diferencia de exactamente 360 horas.
   No exigir fechas para todas las filas históricas por compatibilidad.
5. Añadir índice parcial sobre `expires_at` para filas `source=ADVERTISER AND status=PUBLIC AND
   expires_at IS NOT NULL`, útil para el filtro por vigencia.
6. El downgrade elimina índice y constraint antes de columna; no borra ni reescribe las fechas
   originales de publicación ni estados de anuncios.

### 3. Evaluación automática y consultas públicas

- El vencimiento es una condición temporal derivada y no requiere job: en cada sentencia relevante
  PostgreSQL evalúa `expires_at` frente a `statement_timestamp()` (instante consistente durante
  esa consulta).
- Las consultas de búsqueda, conteo y detalle público añaden a `status=PUBLIC` la condición
  `(expires_at IS NULL OR expires_at > statement_timestamp())`. Así, una fila con fecha vencida deja
  de aparecer a la hora exacta sin esperar una visita del propietario ni una tarea periódica.
- `expires_at IS NULL` conserva la visibilidad histórica de anuncios públicos sin fecha confiable,
  según la especificación; no se debe sustituir por `published_at`, `created_at` ni un default.
- La consulta de detalle por ID aplica el mismo predicado que el listado para responder no
  disponible, sin revelar fecha, estado privado o existencia de una publicación vencida.
- No se materializa una transición SQL `PUBLIC → EXPIRED`: evitar un scheduler elimina latencia,
  coordinación de múltiples workers y tareas de arranque. La “detección” es la clasificación
  temporal derivada en cada lectura; la disponibilidad pública no depende de persistir esa
  clasificación.
- El servidor usa el mismo reloj PostgreSQL para fijar publicación, filtrar vigencia y agrupar
  conteos. En una respuesta privada, toma un solo `as_of` desde PostgreSQL y lo reutiliza al
  serializar todos los elementos, evitando categorías inconsistentes en el límite. Serializa los
  instantes de respuesta normalizados a UTC.

### 4. Cálculo privado y API

- Extender `PrivateAdResponse` con `expires_at`, `remaining_days` y `expiry_status`, además de los
  campos existentes. `expires_at` conserva su instante ISO-8601 con offset UTC; el cliente lo
  presenta en `America/Lima`.
- Para anuncio publicado y computable, calcular `remaining_seconds = expires_at - as_of`. Si es
  positivo, `remaining_days = ceil(remaining_seconds / 86400)`; si llegó el límite, cero. No
  mostrar negativos. `expiry_status` es `EXPIRED` si `expires_at <= as_of`, `EXPIRING_SOON` si
  queda hasta 72 horas inclusive, y `ACTIVE` si queda más de 72 horas. `DRAFT`, `RETIRED` y una
  publicación histórica sin vencimiento calculable reciben `NOT_APPLICABLE`; `RETIRED` continúa
  mostrando primero su estado y motivo de retiro.
- Toda respuesta privada procede de una consulta acotada por `owner_advertiser_id` de la sesión.
  El cliente no puede elegir `as_of`, `remaining_days`, fechas ni categoría.
- Añadir `GET /api/v1/advertiser/ads/expiration-summary`, sesión requerida, respuesta con enteros
  `active`, `expiring_soon` y `expired`. La consulta agrega únicamente anuncios `ADVERTISER`
  pertenecientes al usuario autenticado; excluye `DRAFT`, `RETIRED`, anuncios sin fecha confiable y
  demos. El orden de rutas debe evitar colisión con `/{ad_id}` (por ejemplo, declarar la ruta
  estática antes de la ruta dinámica, o montarla en el router de anunciante).
- Las listas paginadas de “Mis anuncios” conservan el mismo contrato de paginación y muestran los
  datos de vigencia por ítem. El detalle privado reutiliza la misma representación. Los endpoints
  públicos no incluyen `published_at`, `expires_at`, `remaining_days` ni `expiry_status`.
- Errores de lectura del resumen/listado se manejan como los errores existentes; no usar valores
  de fallback que presenten conteos falsos como datos válidos.

### 5. Presentación de “Mis anuncios” y dashboard

- En `MyAdCard`, conservar el estado de flujo y añadir etiqueta temporal textual para las
  publicaciones computables: “Activo”, “Próximo a vencer” o “Vencido”. Estado y categoría se
  distinguen también por texto/semántica, no solo por color.
- Mostrar “Vence el …” con día, mes, año, hora y zona “hora de Perú”; usar `Intl.DateTimeFormat`
  con locale `es-PE` y `timeZone: "America/Lima"`. Mostrar días restantes en anuncios no vencidos;
  para expirados usar “Vencido el …”, cero días restantes solo si el diseño acordado lo requiere,
  nunca un número negativo.
- Para borradores y retiros desde borrador no mostrar fechas o contador. En retirados ya publicados,
  mostrar el retiro y motivo HU-05 por encima de cualquier dato temporal, sin cambiarlo a estado
  visual “Vencido”.
- Ampliar el dashboard actual con tres contadores enlazados o presentados como tarjetas: activos
  (>72 h), próximos a vencer (0<restante≤72 h) y vencidos (restante≤0). Cero se representa sin
  errores; estados de carga y fallo son explícitos.
- El resumen se obtiene por API privada al cargar dashboard; volver a abrir o refrescar permite ver
  los límites temporales actuales. No depender de un temporizador de navegador para garantizar
  visibilidad o conteo correcto; el API y PostgreSQL son la autoridad.
- Mantener controles, etiquetas, foco, contraste, texto accesible y layouts adaptables sin
  desbordamiento horizontal en móviles, tabletas y escritorio.

### 6. Pruebas y compatibilidad

- Usar un reloj inyectable para pruebas puras de aritmética; no dormir ni esperar 15 días reales. En
  pruebas PostgreSQL, modificar `published_at`/`expires_at` de fixtures y obtener `as_of` del mismo
  reloj de base de datos usado en producción.
- Cubrir justo antes del límite, igualdad exacta y justo después; exactamente 72 horas, más de 72
  horas, 24 h + fracción, menos de 24 h, y cero/no negativos.
- Verificar que el timestamp se fija solo al confirmar publicación, dentro de la transacción, y no
  con borrador, inicio/cancelación de simulación, consulta, edición no permitida, ni retiro.
- Integrar pruebas de búsqueda pública, total paginado y detalle directo: vigente aparece; en
  igualdad con vencimiento y después se excluye; histórica con `expires_at=NULL` conserva el
  comportamiento; no se expone metadata privada.
- Verificar que dueño ve contenido/fechas/estado vencido, otra cuenta recibe el mismo `404` que
  cualquier anuncio ajeno, y el resumen no incluye anuncios de otra cuenta.
- Probar migración desde `0010` y base vacía; backfill de `published_at` existente, nulos
  históricos, demo, borradores y retirados; constraints, índice y downgrade.
- Frontend: tarjetas para cada estado, representación hora Perú, resumen con ceros, carga/error,
  límites de 72 h y 0, teclado/axe/overflow. E2E usa exclusivamente `_test` y prepara fixtures
  vencidos con fechas controladas.
- Regresión: HU-04 sigue publicando una sola vez, HU-05 no pierde auditoría ni re-publica retirados,
  y HU-08/HU-09 mantienen sus restricciones. Ejecutar gates backend, frontend, migración,
  `alembic check`, lint, typecheck, build y Playwright.

## Database Impact

La revisión `0011_ad_expiration.py` se agrega después de `0010_ad_retirement.py`. No hay nueva
tabla ni enum. Se añade nullable `ads.expires_at TIMESTAMPTZ`; la fecha de publicación existente
permanece en `published_at`. El detalle de constraints, backfill e índice está en
[data-model.md](data-model.md).

El backfill es determinístico únicamente para `published_at IS NOT NULL`: añade 360 horas a ese
instante. Filas con `published_at IS NULL` quedan fuera del cálculo automático y preservan su
comportamiento público histórico. Downgrade elimina solamente los artefactos añadidos por HU-07.

## Test Strategy

### Backend unit tests

- Función de cálculo: 360 horas exactas, aritmética consciente de zona horaria y `ceil` para días
  restantes sin negativos.
- Clasificación privada en límites: `>72 h`, `==72 h`, `0<h<72 h`, `==0`, `<0`, null y estados
  `DRAFT`/`RETIRED`.
- Construcción de respuesta no acepta fechas, propietario, conteos ni estado temporal aportados por
  el cliente.

### Backend integration/contract/security tests

- Confirmación de simulación persiste `published_at` y `expires_at` en la misma transacción,
  exactamente separados por 360 horas; error/rollback no guarda transición incompleta.
- Búsqueda pública y detalle directo filtran por estado y `expires_at > statement_timestamp()`;
  igualdad ya es vencido. Verificar total y página además de filas.
- Histórico sin fecha mantiene `expires_at=NULL`; demo/draft no adquieren vigencia; retiro conserva
  estado y auditoría; un retirado no entra a los conteos.
- Respuesta del propietario da fechas/estado correctos; usuario distinto y anónimo no leen
  información; summary siempre usa ID autenticado y solo devuelve conteos.
- Contrato OpenAPI incluye endpoint privado, sesión, forma de respuesta, errores, nullable y
  exclusión de metadata en endpoints públicos.
- Migración desde base vacía y revisión `0010`, backfill acotado, constraint 360 horas, índice y
  downgrade.

### Frontend unit and end-to-end tests

- “Mis anuncios” muestra estado temporal, días y fecha exacta convertida a hora de Perú; borrador,
  retirado y legacy sin fecha evitan etiquetas engañosas.
- Dashboard renderiza los tres conteos no solapados, incluyendo ceros, carga y fallo.
- E2E con reloj/fixtures controlados demuestra anuncio público inmediatamente antes del límite,
  ausente al vencimiento exacto, presente para su propietario como vencido, con 72 h en
  “Próximos a vencer” y >72 h en “Activos”.
- Probar aislamiento entre cuentas, responsive desktop/tablet/mobile, teclado, axe y overflow.

## Implementation Sequence

1. **Gate de alcance**: documentar aprobación de HU-07 y este plan como mejora fuera de Release 1.
2. **Contrato y esquema**: acordar campos privados y resumen; probar y aplicar migración `0011`
   incluyendo backfill y compatibilidad de filas sin timestamp.
3. **Publicación y cálculo backend**: fijar las dos fechas atómicamente al confirmar HU-04; agregar
   cálculo de estado/días y summary privado usando una única hora de referencia.
4. **Consultas públicas**: añadir el predicado temporal idéntico a listado, count y detalle; probar
   igualdad exacta y preservación de histórico sin fecha.
5. **Interfaz anunciante**: añadir expiración en `MyAdCard`/`MyAdsPage` y conteos en dashboard con
   estados accesibles de carga/error.
6. **Pruebas y regresión**: completar migraciones, límites, autorización, HU-04/HU-05, UI y E2E.
7. **Gates finales**: `alembic check`, suites pytest/Vitest, ruff, typecheck, build, Playwright y
   revisión de axe/overflow; todas las pruebas E2E limitadas a base `_test`.

## Complexity Tracking

No hay violaciones constitucionales ni nuevos subsistemas. La evaluación por fecha elimina la
necesidad de un job periódico o dependencia scheduler: el filtro público es inmediato y la interfaz
privada calcula una representación derivada. La única complejidad persistente necesaria es una
columna e índice, dado que HU-07 exige conservar y consultar el instante de vencimiento.
