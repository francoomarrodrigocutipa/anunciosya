# Implementation Plan: HU-10 Actualización de perfil y datos de contacto

**Branch**: `hu-10-perfil` | **Date**: 2026-11-25 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/release-2/hu-10-perfil/spec.md`

## Summary

HU-10 permitirá al anunciante autenticado consultar y actualizar los datos generales de su perfil:
nombre personal o comercial, teléfono y correo de contacto. La identidad se deriva de la sesión
existente; el correo de inicio de sesión se devuelve solo como lectura y no forma parte de los datos
editables.

El modelo actual `Advertiser` solo contiene `email`, `password_hash` y marcas de tiempo. Por tanto,
para conservar los datos generales del perfil de forma independiente de `Ad.contact_*`, se requiere
una migración aditiva con campos nullable para compatibilidad con cuentas existentes. Se ampliarán
de forma focalizada el repositorio/servicio de anunciantes y la API autenticada. La interfaz tendrá
la ruta protegida `/anunciante/perfil`, un formulario precargado y una opción “Mi perfil” en la
navegación privada existente. El correo de contacto de perfil será información de contacto, no una
credencial ni un identificador de acceso.

## Technical Context

**Language/Version**: Python 3.12+; TypeScript 7.0; React 19

**Primary Dependencies**: FastAPI, Pydantic 2, SQLAlchemy 2 async, asyncpg, Alembic; React Router 7,
Vite 6, Tailwind CSS 4

**Storage**: PostgreSQL existente; tabla `advertisers` ampliada con datos de perfil. Los contactos
de `ads` permanecen separados y sin cambios.

**Testing**: pytest + pytest-asyncio + HTTPX/PostgreSQL; Vitest + Testing Library; Playwright +
axe-core

**Target Platform**: Aplicación web responsive; API y frontend desplegables por separado

**Project Type**: Aplicación web con frontend SPA y servicio REST

**Performance Goals**: Consulta en una lectura del perfil autenticado y guardado en una operación
transaccional, dentro de los objetivos interactivos actuales

**Constraints**: Solo la identidad de la sesión puede leer/escribir; CSRF en escritura; correo de
acceso inmutable; datos de perfil privados y separados de anuncios; compatibilidad con cuentas
anteriores; sin dependencias nuevas

**Scale/Scope**: Una pantalla privada, dos operaciones REST sobre el recurso propio, una migración
aditiva y cambios acotados al dominio `auth`/`advertiser` y a navegación privada existente

## Constitution Check

*GATE: Evaluado antes de Phase 0 y verificado nuevamente después del diseño.*

| Gate constitucional | Evaluación pre-diseño | Evaluación post-diseño |
|---|---|---|
| Valor y criterios verificables | PASS: la spec define consulta, edición, validaciones y resultados medibles | PASS: endpoints, formulario y pruebas trazan los escenarios de HU-10 |
| Seguridad y privacidad | PASS: perfil privado; el correo de acceso no se edita | PASS: identidad derivada de sesión, CSRF al guardar, sin identificador de titular en el payload y correo de acceso solo lectura |
| Arquitectura modular | PASS: se reutilizan FastAPI, React, PostgreSQL y REST existentes | PASS: router/servicio/repositorio y cliente/página separados, sin nueva capa de aplicación |
| Pruebas automatizadas | PASS: la spec exige validar límites, propiedad y errores | PASS: pruebas unitarias, integración PostgreSQL, UI y flujo E2E cubren éxito y rechazo |
| Experiencia accesible y responsive | PASS: se exige teclado y adaptación a viewports | PASS: controles etiquetados, foco visible, axe y ausencia de overflow se incluyen en validación |
| Límites de producto | PASS: HU-10 solo cambia perfil; no cambia autenticación ni anuncios | PASS: no propaga datos de perfil a anuncios ni altera HU-01, HU-02, HU-08 o HU-09 |
| Cambios de esquema explícitos | PASS: se revisará el modelo existente | PASS: una migración aditiva nullable es necesaria; no se altera correo único de acceso ni tabla `ads` |

**Límite de Release**: La constitución enumera HU-01, HU-02, HU-03 y HU-06 como alcance de Release
1; HU-10 se especifica bajo `mejoras/` y este plan no la declara por sí mismo parte de Release 1.
Si se desea incluirla formalmente en ese release, el alcance de producto debe actualizarse de forma
explícita. El conflicto existente entre la constitución y HU-02 sobre borradores/publicación no es
afectado por HU-10.

## Project Structure

### Documentation (this feature)

```text
specs/release-2/hu-10-perfil/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── advertiser-profile.openapi.yaml
└── tasks.md                                  # Se generará en la fase de tareas
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── auth/
│   │   ├── models.py                         # Advertiser incorpora datos de perfil
│   │   ├── repository.py                     # Lectura/actualización del anunciante autenticado
│   │   ├── profile_schemas.py                # Respuesta y payload de perfil
│   │   ├── profile_service.py                # Validación y conflicto de versión del perfil
│   │   └── profile_router.py                 # GET/PUT /advertiser/profile
│   ├── auth/dependencies.py                  # AuthDependency y CsrfDependency existentes
│   ├── api/v1/router.py                      # Registra el router de perfil
│   └── core/errors.py                        # Error REST uniforme existente
├── migrations/versions/
│   └── 0006_advertiser_profile.py            # Migración aditiva nullable
└── tests/
    ├── unit/test_profile_schemas.py           # Validación de campos de perfil
    ├── integration/test_advertiser_profile.py # Sesión, propiedad, escritura y persistencia
    └── contract/test_advertiser_profile_api.py # Contrato de lectura y actualización de perfil

frontend/
├── src/
│   ├── app/
│   │   ├── AppRouter.tsx                     # Ruta protegida /anunciante/perfil
│   │   └── layouts.tsx                       # Enlace “Mi perfil” en navegación privada
│   └── features/advertiser/
│       ├── AdvertiserProfilePage.tsx         # Carga, formulario, éxito y errores
│       ├── profile-api.ts                    # profileApi.get/update
│       └── profile-types.ts                  # Tipos de consulta y actualización
└── tests/
    ├── unit/AdvertiserProfile.test.tsx
    └── e2e/advertiser-profile-flow.spec.ts
```

**Structure Decision**: Se conserva la SPA y el servicio REST existentes. La nueva pantalla se
ubica en el módulo privado `features/advertiser`; la persistencia y validación reutilizan `app.auth`.
Se separan esquemas/servicio/router de perfil del flujo de credenciales dentro del mismo módulo y se
registra el router con la API v1 existente. Esto evita mezclar perfil con login/registro sin crear
una capa o paquete nuevo. No se añade un servicio genérico ni se reutiliza `Ad.contact_*` como
almacenamiento del perfil.

## Existing Model and Data Review

`backend/app/auth/models.py` define actualmente `Advertiser` con:

- `id`: UUID de cuenta;
- `email`: correo único y normalizado, usado para iniciar sesión;
- `password_hash`: credencial protegida;
- `created_at` y `updated_at`.

El modelo no posee nombre ni teléfono/dirección de contacto generales. `Ad` sí almacena
`contact_name`, `contact_phone` y `contact_email`, pero son elegidos individualmente por anuncio y
pueden exponerse en el detalle público de ese anuncio. Reutilizarlos para el perfil fusionaría
conceptos con reglas y visibilidad distintas.

`Advertiser.updated_at` ya existe y puede servir como versión de perfil para detectar envíos
desactualizados, sin añadir una columna de concurrencia. Los datos nuevos serán:

- `profile_name`: nullable en almacenamiento para soportar cuentas existentes;
- `profile_phone`: nullable y guardado normalizado;
- `profile_contact_email`: nullable, validado y normalizado, sin unicidad global.

La obligatoriedad del nombre y la regla de al menos un medio de contacto se aplicarán en el
contrato de actualización. Las cuentas antiguas pueden seguir consultándose antes de completar
HU-10; la consulta representa valores ausentes como `null` y la UI indica que el perfil necesita
completarse. No se copiará automáticamente `email` a `profile_contact_email`, porque son datos con
funciones distintas.

## REST Design

### Profile resource

Recurso propio sin ID de anunciante:

- `GET /api/v1/advertiser/profile`
- `PUT /api/v1/advertiser/profile`

El recurso se determina únicamente por `AuthDependency`. No se ofrece una ruta para consultar
perfiles ajenos ni se acepta `advertiser_id` en path o cuerpo.

`GET` responde `200` con `id`, `login_email` (solo lectura), `profile_name`, `profile_phone`,
`profile_contact_email` y `updated_at`. Campos de perfil ausentes de una cuenta antigua son `null`.

`PUT` reemplaza la representación editable completa: `profile_name`, `profile_phone`,
`profile_contact_email` y `expected_updated_at`. La API rechaza campos extra, incluyendo `email`,
`login_email`, `password_hash`, `id` y `advertiser_id`. Devuelve `200` con la representación
actualizada. Se usa `PUT`, no `PATCH`, porque el formulario envía los tres campos editables y valida
el estado completo de contacto.

### Authentication, authorization and transaction

1. FastAPI exige la sesión existente en `GET`; `PUT` exige además la dependencia CSRF existente.
2. El servicio usa `auth.advertiser.id`; nunca toma identidad o titularidad del cuerpo.
3. El repositorio carga/actualiza solamente esa fila `Advertiser`. El guardado bloquea esa fila
   durante la transacción y compara `expected_updated_at` con `updated_at`.
4. Un valor desactualizado responde `409 profile_conflict` y no sobrescribe la versión más reciente.
5. El servicio aplica solo los tres campos del perfil permitidos; no modifica `email`,
   `password_hash`, sesiones ni IDs.
6. El router hace commit en éxito y rollback en errores conocidos. La dependencia de sesión existente
   y el handler global cubren errores inesperados sin confirmar cambios parciales.

No se distingue ni se busca la cuenta por un ID enviado por cliente. El correo de acceso único no se
acepta en el `PUT`, por lo que no hay cambio de identidad, verificación de correo ni invalidación de
sesiones en HU-10.

### Validation and email handling

- `profile_name`: requerido; recortar espacios externos; 1–120 caracteres.
- `profile_phone`: opcional; aceptar el formato ya usado por HU-02/HU-08; validar 7–20 dígitos y
  persistir normalizado.
- `profile_contact_email`: opcional; validar con `EmailStr`, recortar espacios y normalizar a
  minúsculas conforme al patrón existente.
- Debe venir al menos uno de `profile_phone` o `profile_contact_email` con valor válido.
- El correo de contacto de perfil no es el correo de autenticación: no se usa para login, búsqueda
  de cuenta, recuperación de contraseña o autorización. No exige unicidad y no debe filtrarse en
  páginas públicas o anuncios a menos que se copie de forma explícita al contacto de un anuncio.
- Errores de formato/reglas responden `422 validation_error` con errores por campo. El payload no
  acepta campos desconocidos (`extra="forbid"`).

### Error contract

| Estado | Código estable | Caso |
|---|---|---|
| `200` | — | Perfil consultado o actualizado |
| `401` | `http_error` | Sesión ausente, expirada o revocada |
| `403` | `http_error` | CSRF ausente o inválido en `PUT` |
| `409` | `profile_conflict` | Versión de perfil desactualizada |
| `422` | `validation_error` | Nombre, teléfono, correo de contacto o medios inválidos; campos protegidos extra |
| `500` | `internal_error` | Falla inesperada con rollback |

## Backend Design

### Schemas and domain

- Añadir esquemas de lectura y reemplazo en `backend/app/auth/profile_schemas.py`, siguiendo
  `ConfigDict(extra="forbid")`, sin alterar `AdvertiserResponse` usado por login/registro.
- Mantener separados `login_email` (respuesta de solo lectura, tomado de `Advertiser.email`) y
  `profile_contact_email` (editable y sin unicidad).
- Compartir las reglas de teléfono/correo actuales de `AdCreateRequest` donde sea posible mediante
  helpers puros reutilizables; no duplicar reglas de normalización.
- Añadir validación de `expected_updated_at` con zona horaria, siguiendo el patrón de HU-08.
- Añadir una excepción de dominio para conflicto de perfil y mapearla a `409`.

### Repository and service

- Extender `AdvertiserRepository` con operación acotada por `advertiser_id` para actualizar la fila
  autenticada bajo `SELECT ... FOR UPDATE`; no introducir búsqueda de perfil arbitrario.
- Añadir `AdvertiserProfileService` focalizado en `backend/app/auth/profile_service.py` que valide
  contacto, compare versión y asigne solo campos de perfil; `AuthService` y sus flujos de
  credenciales permanecen sin cambios.
- Conservar responsabilidad del router de sesión/CSRF, traducción REST y commit/rollback.
- `GET` puede serializar la entidad autenticada recibida por `AuthDependency`; si se usa consulta al
  repositorio, debe estar limitada al ID de esa sesión.

## Database Impact

**Una migración es necesaria** porque el esquema `advertisers` no contiene nombre ni medios de
contacto generales. Añadir una migración Alembic posterior a `0005` que agregue `profile_name`,
`profile_phone` y `profile_contact_email` como columnas nullable de longitudes compatibles con los
límites existentes (`120`, `32` y `320` respectivamente).

- No renombrar ni alterar `advertisers.email`, su índice único ni `password_hash`.
- No copiar el correo de acceso a correo de contacto ni poblar datos de perfil inventados.
- Las columnas permanecen nullable para que la migración no requiera interrumpir cuentas previas;
  las reglas de completar nombre y un medio de contacto se hacen cumplir al guardar por HU-10.
- No agregar una restricción global de unicidad al correo de contacto.
- No modificar la tabla `ads`, sus contactos, contratos públicos o reglas de HU-02/HU-08/HU-09.
- Probar upgrade/downgrade, compatibilidad con cuentas existentes y `alembic check`.

## Frontend Design

### Navigation and route

- Añadir “Mi perfil” a la navegación privada de `AdvertiserLayout` en
  `frontend/src/app/layouts.tsx`, conservando su patrón de `NavLink`, icono, foco visible y
  desplazamiento horizontal existente en móvil.
- Registrar `/anunciante/perfil` bajo `RequireAdvertiser` y `AdvertiserLayout` en
  `frontend/src/app/AppRouter.tsx`.
- La guarda protege el acceso visual; FastAPI sigue siendo la autoridad para leer/actualizar.

### Profile page and form

- Crear `AdvertiserProfilePage` en `frontend/src/features/advertiser/`; mantener el formulario
  local a la página mientras no exista un segundo consumidor que justifique otro componente.
- `AdvertiserProfilePage` consulta `profileApi.get()` al montar, muestra `LoadingState`, luego renderiza los
  campos con sus valores actuales. Una cuenta antigua con campos `null` ve los campos vacíos y una
  indicación para completar el perfil.
- Mostrar el correo de acceso como texto informativo de solo lectura, no como control editable.
- El formulario incluye nombre personal o comercial requerido, teléfono y correo general; texto
  ayuda que requiere al menos un medio de contacto. Usar `ay-input`, etiquetas, `aria-invalid`,
  `aria-describedby` y el formato de error existente; no reutilizar los nombres `contact_*` de
  formularios de anuncio.
- Guardar envía el recurso completo con `expected_updated_at`; mientras guarda desactiva doble envío
  y comunica espera. Éxito actualiza la representación del formulario y anuncia confirmación
  mediante `role="status"`.
- Error `422` muestra errores de campo y conserva las entradas. `401` usa el flujo de sesión
  existente; `409` informa que el perfil cambió y solicita volver a cargar; `500`/red muestra error
  sin éxito falso y conserva el formulario.
- Cancelar vuelve al panel o al estado consultado sin emitir `PUT` ni persistir entradas locales.
- No actualizar `SessionContext` para mutar email, porque el email de sesión no cambia en HU-10.

## Test Strategy

### Backend unit tests

- Nombre: vacío/espacios, límites 1 y 120, recorte.
- Teléfono: vacío opcional, formatos permitidos, normalización y límites 7/20 dígitos.
- Correo de contacto: inválido, espacios, normalización y longitud.
- Rechazar ambos medios vacíos y campos no permitidos (`email`, `id`, contraseña, titular).
- Rechazar `expected_updated_at` sin zona horaria.

### Backend integration and contract tests

- `GET` autenticado devuelve el perfil propio y correo de acceso solo de lectura.
- `GET`/`PUT` sin sesión responden `401`; `PUT` sin CSRF responde `403`.
- `PUT` válido persiste solo los campos de perfil y conserva email de acceso, hash, ID y sesiones.
- Error de versión `409 profile_conflict` no pisa datos recientes.
- Errores `422` no persisten datos parciales; excepción de persistencia devuelve `500` y rollback.
- No hay endpoint con ID de titular; payload manipulado no cambia otra cuenta ni revela datos.
- Cambiar perfil deja sin cambios las filas `Ad` y sus medios de contacto.
- Upgrade de cuenta existente deja perfil nulo y permite lectura; tras completar perfil, la lectura
  devuelve lo persistido.

### Frontend unit tests

- Ruta requiere sesión y “Mi perfil” aparece en navegación de anunciante.
- Carga inicial muestra espera, precarga nombre/teléfono/correo y presenta correo login de solo
  lectura.
- Guardado válido envía los datos de perfil y versión; éxito presenta mensaje y valores vigentes.
- Validación y errores `422`, `409`, `500` conservan entradas y no muestran éxito falso.
- No se ofrece ni envía cambio de correo de login; cancelación no invoca `PUT`.
- Campos etiquetados, navegación por teclado y responsive sin overflow.

### End-to-end and regression

- Preparar cuenta de perfil en fixture exclusiva de base `_test`.
- Login → “Mi perfil” → comprobar valores precargados → cambiar y guardar → éxito → recarga y
  persistencia.
- Verificar la misma cuenta y dos cuentas distintas para demostrar aislamiento; sin login,
  redirección a autenticación.
- Verificar que anuncios preexistentes conservan contacto y que búsqueda/detalle públicos no
  revelan datos de perfil.
- Ejecutar axe y comprobación de overflow en escritorio, tableta y móvil.
- Ejecutar suites existentes de auth, creación, edición, eliminación, búsqueda y detalle; Ruff,
  typecheck, build, `alembic check` y migraciones desde base vacía.

## Implementation Sequence

1. Fijar contrato y pruebas de esquema para perfil, incluyendo correo de acceso inmutable.
2. Añadir migración aditiva y campos al modelo, conservando compatibilidad con cuentas existentes.
3. Extender repositorio/servicio del anunciante con autorización propia, normalización y control de
   versión.
4. Añadir `GET`/`PUT /advertiser/profile`, CSRF para escritura y transacciones.
5. Añadir cliente REST, tipos y pantalla/formulario precargado en React.
6. Proteger ruta y enlazar “Mi perfil” desde navegación privada.
7. Completar manejo de carga, éxito, errores, cancelación y accesibilidad.
8. Ejecutar pruebas backend/frontend/E2E, migración desde base vacía y regresión de anuncios.

## Complexity Tracking

No se propone ninguna excepción constitucional ni una nueva capa arquitectónica. La migración se
limita a tres campos nullable requeridos para datos que hoy no existen; la lectura/escritura sigue
el patrón de cuenta autenticada y mantiene los contactos de anuncio separados.
