# Implementation Plan: HU-09 Eliminación y retiro de anuncios

**Branch**: `hu-09-eliminacion` | **Date**: 2026-11-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/release-2/hu-09-eliminacion/spec.md`

## Summary

HU-09 añadirá la eliminación permanente de anuncios en borrador, iniciada y confirmada por su
propietario autenticado. El backend incorporará `DELETE /api/v1/advertiser/ads/{ad_id}` con sesión
y CSRF, consulta de propiedad acotada y bloqueo de la fila para volver a comprobar que sigue siendo
un anuncio `ADVERTISER/DRAFT`. El éxito devolverá `204 No Content`; no se aceptarán propietario o
estado desde el cliente. Los anuncios ajenos, demo e inexistentes responderán uniformemente como no
disponibles, y un anuncio propio que ya no sea borrador no se eliminará.

La persistencia hará un borrado físico de la única fila `Ad`. El modelo no tiene dependientes ni
claves foráneas entrantes; sus claves hacia anunciante y catálogos no requieren cambios al eliminar
el anuncio. No se añadirá migración, estado, tabla ni dependencia.

En “Mis anuncios”, las tarjetas de borrador ofrecerán **Eliminar**. La página gestionará un diálogo
accesible con título del anuncio, advertencia permanente, confirmar y cancelar. Solo confirmar
envía la operación. En `204`, se elimina la tarjeta localmente y se muestra éxito; ante un error se
conserva la tarjeta y no se afirma éxito. El retiro de anuncios publicados permanece fuera de
alcance y se reserva para Release 2.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript 7.0; React 19

**Primary Dependencies**: FastAPI 0.120+, Pydantic 2, SQLAlchemy 2 async, asyncpg; React Router
7, Vite 6, Tailwind CSS 4

**Storage**: PostgreSQL existente; tabla `ads`, sin cambios de esquema

**Testing**: pytest + pytest-asyncio + HTTPX sobre PostgreSQL; Vitest + Testing Library;
Playwright + axe-core

**Target Platform**: Aplicación web responsive; API y frontend desplegables por separado

**Project Type**: Aplicación web con frontend SPA y servicio REST

**Performance Goals**: La confirmación elimina una sola fila; el listado refleja el resultado
inmediatamente, sin recarga manual ni consulta de anuncios adicional en el camino de éxito

**Constraints**: Solo `ADVERTISER/DRAFT` del anunciante autenticado; confirmación explícita;
autorización y estado revalidados en servidor bajo bloqueo; transacción atómica; borrado físico;
sin migraciones ni dependencias nuevas; anuncios publicados y demos permanecen intactos

**Scale/Scope**: Un endpoint REST, un método del cliente, una acción y un diálogo en “Mis anuncios”,
y pruebas focalizadas en `ads` y el módulo frontend `advertiser`

## Constitution Check

*GATE: Evaluado antes de Phase 0 y verificado nuevamente después del diseño.*

| Gate constitucional | Evaluación pre-diseño | Evaluación post-diseño |
|---|---|---|
| Valor y criterios verificables | PASS: eliminación confirmada de borradores propios, con aceptación y éxito medible | PASS: contrato y escenarios cubren confirmación, persistencia y actualización de lista |
| Seguridad y privacidad | PASS: la especificación exige propiedad, autenticación y ocultar anuncios ajenos | PASS: sesión + CSRF; consulta restringida por ID/propietario/origen y bloqueo; errores ajenos uniformes |
| Arquitectura modular | PASS: aplica al frontend React, backend FastAPI y REST existentes | PASS: router → servicio → repositorio; tarjeta → página/lista → cliente REST |
| Pruebas automatizadas | PASS: se requieren pruebas de permisos, errores y persistencia | PASS: integración PostgreSQL, unitarias frontend y E2E accesible/responsive |
| Experiencia accesible y responsive | PASS: confirmación requiere teclado y controles identificables | PASS: diálogo modal semántico, foco gestionado, cancelación con Escape, axe y overflow |
| Límites de producto | PASS: borradores únicamente; retiro publicado se reserva para Release 2 | PASS: ninguna acción de borrar/retirar se muestra ni admite para publicaciones o demos |
| Cambios de esquema explícitos | PASS: la petición solicita evitar cambios innecesarios | PASS: borrado físico directo; no se añaden columnas, tablas ni migraciones |

**Conflicto previo de gobernanza**: la constitución v1.0 exige que los anuncios nuevos comiencen en
borrador, mientras HU-02 implementada publica inmediatamente. HU-09 no cambia esa conducta ni
añade creación de borradores. El alcance de eliminación se prueba con borradores preexistentes o
preparados en la base de pruebas y espera una decisión de producto separada para ampliar su
disponibilidad en producción.

**Decisión de Release 2**: “retirar” una publicación no se interpreta como eliminación. Un flujo
futuro debe especificar estado posterior, visibilidad, reactivación, conservación e historial.
HU-09 solo elimina físicamente borradores y mantiene publicaciones sin cambios.

## Project Structure

### Documentation (this feature)

```text
specs/release-2/hu-09-eliminacion/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── advertiser-ad-delete.openapi.yaml
└── tasks.md                                  # Se generará posteriormente
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── ads/
│   │   ├── models.py                         # Reutilizado, sin cambios
│   │   ├── repository.py                     # Reutilizar consulta propia bloqueable
│   │   ├── service.py                        # Elegibilidad y borrado de Ad
│   │   └── router.py                         # DELETE /advertiser/ads/{ad_id}
│   ├── auth/dependencies.py                  # Dependencias de sesión y CSRF existentes
│   └── core/errors.py                        # Manejador global de errores existente
├── migrations/versions/                      # Sin migraciones HU-09
└── tests/
    ├── integration/test_advertiser_ads.py    # Auth, propiedad, estado y persistencia
    └── integration/test_database_foundation.py # Relaciones y regresión si aplica

frontend/
├── src/
│   ├── features/advertiser/
│   │   ├── MyAdsPage.tsx                     # Estado del diálogo/lista y feedback
│   │   ├── MyAdCard.tsx                      # Acción condicional de borrador
│   │   ├── MyAdList.tsx                      # Propagación de callback de eliminación
│   │   ├── DeleteAdDialog.tsx                # Confirmación accesible y cancelación
│   │   └── api.ts                            # delete(adId)
│   └── lib/api/client.ts                     # Reutilizado para sesión y CSRF
└── tests/
    ├── unit/AdvertiserAds.test.tsx           # Diálogo, API y estados de lista
    └── e2e/advertiser-delete-flow.spec.ts    # Flujo de borrado por viewports
```

**Structure Decision**: Se conserva la aplicación web existente. La funcionalidad se añade al
dominio backend `ads` y al feature frontend `advertiser`. El diálogo será un componente pequeño
reutilizable dentro del feature, sin introducir una biblioteca modal. `MyAdsPage` seguirá siendo
propietaria de la lista y de sus mensajes para mantener una sola fuente de estado.

## REST Design

### Delete endpoint

`DELETE /api/v1/advertiser/ads/{ad_id}`

- Requiere sesión válida del anunciante y el mecanismo CSRF existente.
- Recibe el UUID por ruta. No recibe propietario, estado, origen ni contenido en un cuerpo.
- Deriva la identidad exclusivamente de la sesión.
- Devuelve `204 No Content` al completar el borrado físico.
- No ejecuta ni permite retirar/eliminar anuncios `PUBLIC` o `DEMO`.
- La confirmación es requisito de experiencia de usuario; el servidor siempre revalida propiedad y
  estado y no confía en que la UI haya confirmado.

Contrato: [contracts/advertiser-ad-delete.openapi.yaml](contracts/advertiser-ad-delete.openapi.yaml).

### Authorization, locking, and transaction

1. FastAPI valida el UUID y ejecuta las dependencias de sesión y CSRF antes de entrar al servicio.
2. El servicio solicita al repositorio el `Ad` que coincida con `id`, `owner_advertiser_id` de la
   sesión y `source=ADVERTISER`, usando `SELECT ... FOR UPDATE` solo sobre la fila `Ad`.
3. Si no existe una coincidencia, el servicio eleva el error de no disponible. No se busca por ID
   sin propietario para responder sobre la existencia de anuncios ajenos o demos.
4. Si la fila propia no está en `DRAFT`, el servicio rechaza con conflicto sin mutarla.
5. Si es elegible, el servicio solicita borrar esa instancia; el router confirma la transacción.
   Ningún otro anuncio, cuenta o registro de ubicación se modifica.
6. Los errores conocidos hacen rollback explícito. Excepciones inesperadas deben seguir el
   manejador global y el rollback de la dependencia de sesión; no se devuelve `204` sin commit.

El bloqueo serializa el borrado frente a la edición HU-08, que ya usa la misma consulta
bloqueable. Si edición obtiene el bloqueo primero, su actualización termina antes de borrar; si
borrado lo obtiene primero, la edición posterior encuentra el ID ausente. Un cambio a `PUBLIC`
antes de la confirmación es visto bajo bloqueo y rechazado. No se necesita `expected_updated_at`:
la operación comprueba el estado actual, no reemplaza campos cargados anteriormente.

### Error contract

| Estado | Código estable | Caso |
|---|---|---|
| `204` | — | Borrador propio eliminado; cuerpo vacío |
| `401` | `http_error` | Sesión ausente, expirada o revocada |
| `403` | `http_error` | Token CSRF ausente o inválido |
| `404` | `ad_not_available` | ID inexistente, ajeno o demo; mensaje uniforme |
| `409` | `ad_not_deletable` | Anuncio propio que ya no está en `DRAFT` |
| `500` | `internal_error` | Falla inesperada; transacción revertida |

Una repetición después de un borrado completado responde `404`, no éxito idempotente: la segunda
petición no efectuó el borrado. La UI debe actualizar el listado como estado obsoleto y no mostrar
un mensaje que atribuya el borrado a esa segunda petición.

## Backend Design

### Repository and service

- Reutilizar `AdRepository.get_for_owner_for_update(ad_id, advertiser_id)` añadido por HU-08; su
  filtro ya incluye `AdSource.ADVERTISER` y bloquea únicamente `Ad`.
- Añadir al repositorio una operación focalizada `delete(ad)` que delegue en `AsyncSession.delete`
  y deje el `flush`/commit bajo el control transaccional existente. No exponer una operación de
  borrado genérica por ID.
- Añadir un método de dominio a `AdvertiserAdService` que:
  - obtiene la fila mediante consulta acotada al propietario;
  - transforma ausencia en `PrivateAdNotFoundError`/error reutilizable de no disponible;
  - exige `AdStatus.DRAFT`, usando un error de dominio específico `AdNotDeletableError`;
  - solicita borrar la misma fila y no cambia sus campos antes de la eliminación.
- El router mantiene la responsabilidad de auth/CSRF, `commit` y traducción de errores siguiendo
  el patrón de `update_ad`.
- No eliminar mediante cascada de anunciante; no borrar ubicaciones, sesiones ni cuenta.

### Database impact

No se crea migración. La estructura existente confirma:

- `ads.id` identifica la fila objetivo.
- `owner_advertiser_id` referencia al anunciante con `ON DELETE CASCADE` en dirección
  anunciante → anuncio; borrar un anuncio no activa esa cascada inversa.
- `department_id` y la referencia compuesta de provincia/departamento usan `ON DELETE RESTRICT`.
  Protegen catálogos referenciados si se intentara eliminarlos; no prohíben borrar la fila `Ad`.
- No hay claves foráneas entrantes a `ads.id`, otras tablas dependientes ni relaciones ORM de
  `Ad` que requieran limpieza.

La estrategia es `DELETE` físico porque la regla de negocio establece eliminación permanente,
sin papelera/restauración. No se añade estado `DELETED`, soft-delete, tabla de historial, índice,
columna de auditoría ni nueva dependencia.

## Frontend Design

### Draft-only action and confirmation dialog

- Extender `MyAdCard` para mostrar “Eliminar” solo con `ad.status === "DRAFT"`, junto a “Editar”.
  Las tarjetas públicas no muestran eliminación ni retiro.
- Propagar un callback tipado por `MyAdList`; `MyAdsPage` conserva el anuncio seleccionado y
  controla si el diálogo está abierto.
- Crear `DeleteAdDialog` dentro del feature `advertiser`, sin dependencia modal externa:
  - usar `<dialog>` nativo o patrón equivalente semántico con `role="alertdialog"` y
    `aria-modal="true"` si el entorno de pruebas o estilos no permiten el nativo;
  - título y advertencia incluyen el título del borrador y expresan permanencia;
  - botones diferenciados “Cancelar” y “Eliminar anuncio”; cancelar es la acción segura y no
    envía petición;
  - el foco entra al diálogo, permanece contenido mientras está abierto, Escape cancela, y al
    cancelar se devuelve al botón que lo abrió;
  - mientras se envía, evitar confirmación doble y comunicar el estado de espera.

La confirmación no reemplaza autorización del backend. No se ofrecerá acción de eliminación en una
URL o interfaz para anuncios publicados.

### API client and list state

- Añadir `advertiserAdsApi.delete(adId)` en `frontend/src/features/advertiser/api.ts`, usando
  `apiRequest<void>` con método `DELETE`. `apiRequest` ya incluye credenciales y envía el token
  CSRF en métodos no seguros.
- Al confirmar, `MyAdsPage`:
  1. conserva el anuncio en el listado mientras la petición está en curso;
  2. bloquea confirmaciones repetidas;
  3. ante `204`, quita el elemento del resultado actual, cierra el diálogo y anuncia éxito mediante
     `role="status"`;
  4. si era el último, deja que se renderice el estado vacío existente;
  5. ante error de red/`500`, mantiene fila y diálogo, presenta error accionable y permite reintento
     o cancelación;
  6. ante `404`, trata el dato como obsoleto: quita/refresca el anuncio de la lista, cierra el
     diálogo y muestra una notificación de no disponibilidad, no de éxito;
  7. ante `409 ad_not_deletable`, cierra o invalida la confirmación, refresca el listado y comunica
     que el anuncio ya no se puede eliminar.

`MyAdsPage` actualmente muestra la primera respuesta de la lista y no presenta controles de
paginación. La actualización local produce el estado inmediato y el estado vacío correcto. Si se
incorpora paginación después, esta interacción deberá refetch de la página válida o ir a la página
anterior al quedar vacía.

## Test Strategy

### Backend unit and repository tests

- El servicio solicita por ID, propietario y `source=ADVERTISER`, bajo bloqueo, y elimina solo
  cuando el estado es `DRAFT`.
- ID ausente/ajeno/demo se traduce a no disponible; `PUBLIC` propio da no eliminable sin llamar a
  delete.
- El repositorio elimina la instancia seleccionada y no ejecuta borrado genérico sin filtro de
  propiedad.

### Backend integration and contract tests

- El propietario autenticado elimina un `ADVERTISER/DRAFT`: `204`, respuesta sin cuerpo y la fila
  deja de existir.
- Se verifica que desaparece solo esa fila; otro borrador, anuncios públicos, advertiser y
  departamentos/provincias permanecen.
- Borrador ajeno, demo e inexistente producen el mismo `404 ad_not_available`; se compara
  persistencia para demostrar que no hubo cambios.
- Anuncio propio público produce `409 ad_not_deletable` y continúa presente.
- Sesión ausente: `401`; CSRF ausente/inválido: `403`; no se altera el anuncio.
- Una segunda eliminación del mismo ID produce no disponible, no `204`.
- Simular error de persistencia/commit y comprobar rollback y ausencia de éxito falso.
- Verificar que el GET privado posterior y la ruta de edición HU-08 muestran no disponible; las
  rutas públicas y el comportamiento de anuncios públicos no cambian.

### Frontend unit tests

- “Eliminar” aparece solo en tarjetas `DRAFT`; publicaciones carecen de eliminar y retirar.
- Activar “Eliminar” abre confirmación con título y aviso de permanencia; no se envía petición
  hasta confirmar.
- Cancelar o Escape cierra el diálogo, restaura foco y no envía `DELETE`.
- Confirmar ejecuta `DELETE` una vez y no incluye propietario ni estado en la solicitud.
- `204` quita la tarjeta y muestra éxito; borrar la última tarjeta muestra el estado vacío.
- `404` y `409` actualizan estado obsoleto sin éxito falso; `500`/error de red conserva el anuncio
  y permite recuperación.
- Visitante es redirigido por el guard existente; no se representa contenido privado.
- La creación, edición, los mensajes existentes y las tarjetas públicas siguen sin cambios.

### End-to-end and regression

- Preparar anunciante propietario y borrador únicamente en `anunciosya_test`, como fixture
  idempotente separada del seed público.
- Login → “Mis anuncios” → activar “Eliminar” → confirmar → mensaje de éxito → tarjeta ausente.
- Recorrer cancelación y verificar persistencia; verificar ausencia del botón en un anuncio público.
- Ejecutar confirmación y cancelación por teclado; validar semántica/foco de diálogo, axe y ausencia
  de overflow en escritorio, móvil y tableta.
- Ejecutar suites de autenticación, creación/publicación, edición, búsqueda y detalle, además de
  typecheck, build, Ruff y `alembic check`.

## Implementation Sequence

1. Revisar el contrato y escribir pruebas backend de elegibilidad, autenticación y persistencia.
2. Añadir la operación de borrado acotada al repositorio y la regla de dominio del estado al
   servicio.
3. Añadir `DELETE` al router con sesión, CSRF, transacción y respuestas documentadas.
4. Escribir pruebas frontend y añadir `advertiserAdsApi.delete`.
5. Añadir acción solo para borradores y callback desde tarjeta/lista.
6. Crear y validar el diálogo accesible; gestionar cancelar, Escape y foco.
7. Actualizar “Mis anuncios” en éxito, y recuperar estados obsoletos y fallos sin éxito falso.
8. Añadir fixture E2E aislada y flujo Playwright por viewports; ejecutar el gate de regresión sin
   cambios de esquema.

## Complexity Tracking

No hay violaciones constitucionales que requieran excepciones. Se reutilizan las dependencias de
sesión/CSRF, el repositorio bloqueable de HU-08 y la lista existente. El diálogo es un componente
local sin librería nueva; el borrado físico usa únicamente la fila existente y no crea una capa de
persistencia paralela.
