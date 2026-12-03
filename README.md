# AnunciosYa

Plataforma regional de anuncios generales: empleo, inmuebles, vehículos,
artículos, servicios, negocios y otros avisos cotidianos.

El catálogo demostrativo incluye Lima, Arequipa, Ayacucho, Junín,
Huancavelica y San Martín, con anuncios destacados para Huamanga.

## Estado de implementación

Release 1 se implementa por fases según `specs/release-1/tasks.md`.

- Fase 1: configuración de frontend y backend — completada.
- Fase 2: PostgreSQL, migraciones, catálogos y datos demo — completada.
- Fase 3: registro, autenticación, sesiones y panel privado — completada.
- Fase 4: publicación inmediata y listado propio de anuncios — completada.
- Fase 5: búsqueda pública, filtros y paginación — completada.
- Fase 6: detalle público y contacto — completada.
- Fase 7: integración E2E y gate de release — completada.
- Mejora HU-04: pago simulado de S/ 5 y publicación desde borrador — implementada.
- Mejora HU-05: consulta y retiro administrativo posterior a la publicación — implementada.
- Mejora HU-07: vencimiento automático después de 15 días — implementada.
- Gestión ampliada: edición de publicados y retiro voluntario — implementada.

Las mejoras posteriores a Release 1 no introducen aprobación previa: los
anuncios elegibles continúan publicándose automáticamente. No forman parte del
alcance la restauración, apelación, mensajería interna ni pagos reales.

## Requisitos locales

- Node.js 22 o superior y npm.
- Python 3.12 o superior.
- `uv` para administrar el entorno Python.
- Windows de 64 bits. PostgreSQL no necesita instalación manual.

## Frontend

Desde la raíz, con Node.js, Python y `uv` disponibles, ejecuta:

```powershell
npm run dev
```

No es necesario instalar PostgreSQL ni crear o modificar archivos `.env`. En la
primera ejecución, el comando:

- instala las dependencias que falten;
- descarga y verifica PostgreSQL portátil en
  `%LOCALAPPDATA%\AnunciosYa\postgresql`;
- crea las bases `anunciosya` y `anunciosya_test`;
- genera `backend/.env`, aplica las migraciones y carga los datos demo;
- inicia API y frontend.

La descarga inicial de PostgreSQL es de aproximadamente 370 MB, ocurre una sola
vez y queda fuera de la carpeta del proyecto, por lo que no debe copiarse ni
versionarse. Las siguientes ejecuciones reutilizan el entorno automáticamente.

Abre `http://127.0.0.1:5173`. La API queda en `http://127.0.0.1:8000`.
Detén ambos servidores con `Ctrl+C`; PostgreSQL permanece iniciado.

También puedes iniciar el frontend de forma independiente:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

La aplicación queda disponible de forma predeterminada en
`http://127.0.0.1:5173`. Usa el mismo nombre de host para frontend y backend
durante el desarrollo para conservar correctamente las cookies `SameSite`.

Validación:

```powershell
npm run typecheck
npm test
npm run build
```

## Backend

```powershell
cd backend
Copy-Item .env.example .env
uv sync
uv run alembic upgrade head
uv run python -m seed.seed_demo
uv run uvicorn app.main:app --reload
```

La API queda disponible en `http://127.0.0.1:8000`, con documentación de
desarrollo en `http://127.0.0.1:8000/docs`.

Rutas disponibles de autenticación:

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/logout`

Rutas privadas de anuncios:

- `POST /api/v1/advertiser/ads`
- `GET /api/v1/advertiser/ads`
- `GET /api/v1/advertiser/ads/{id}`
- `PUT /api/v1/advertiser/ads/{id}`
- `DELETE /api/v1/advertiser/ads/{id}`
- `POST /api/v1/advertiser/ads/{id}/withdraw`
- `GET /api/v1/advertiser/ads/expiration-summary`
- `POST /api/v1/advertiser/ads/{id}/payment-simulations`
- `POST /api/v1/advertiser/ads/{id}/payment-simulations/{payment_id}/confirm`
- `POST /api/v1/advertiser/ads/{id}/payment-simulations/{payment_id}/cancel`

Rutas privadas del perfil:

- `GET /api/v1/advertiser/profile`
- `PUT /api/v1/advertiser/profile`

Rutas administrativas:

- `GET /api/v1/admin/ads`
- `GET /api/v1/admin/ads/{id}`
- `POST /api/v1/admin/ads/{id}/retire`

El listado y detalle requieren una sesión cuyo rol persistido sea `ADMIN`. El
retiro requiere además CSRF y un motivo de 1 a 1.000 caracteres. Guarda el estado
terminal `RETIRED`, el motivo, el administrador autenticado y el instante en una
sola transacción; conserva contenido, propietario, publicación y pagos
históricos. Un anuncio retirado desaparece de búsqueda y detalle públicos, pero
su propietario ve el estado y motivo en “Mis anuncios”.

| Identidad | Listado/detalle admin | Retiro |
|---|---:|---:|
| Sin sesión o sesión vencida/revocada | `401` | `401` |
| `ADVERTISER` | `403` | `403` |
| `ADMIN` sin CSRF válido | `200` | `403` |
| `ADMIN` con CSRF válido | `200` | `200` si no estaba retirado |

El registro y la edición de perfil no aceptan `role`. Para preparar un
administrador local, primero registra una cuenta normal y luego ejecuta desde
`backend/`:

```powershell
$env:ANUNCIOSYA_ENVIRONMENT = "local"
uv run python -m app.auth.admin_cli promote correo-elegido@example.com
```

La operación pide confirmación, no crea cuentas ni gestiona contraseñas y falla
fuera de `environment=local`. Para devolver explícitamente la cuenta a
`ADVERTISER`, usa `demote` en lugar de `promote`.

Ruta pública de búsqueda:

- `GET /api/v1/ads`
- `GET /api/v1/ads/{id}`

Acepta filtros opcionales `department_id`, `province_id` y `category`, además
de `page` y `page_size` con un máximo de 20 elementos. La consulta pública
incluye todos los registros con estado `PUBLIC`, tanto demostrativos como
creados por anunciantes.

El detalle público muestra únicamente información del anuncio y los medios de
contacto disponibles. Un borrador, anuncio retirado, anuncio vencido o
identificador inexistente responde de forma uniforme como no disponible.

Los anuncios nuevos se guardan como `ADVERTISER/DRAFT`. El propietario se deriva
de la sesión y puede publicarlos desde “Mis anuncios” mediante una simulación
explícita de S/ 5.00 PEN. La simulación no solicita ni procesa datos bancarios:
registra un intento ficticio `PENDING`, `CONFIRMED` o `CANCELLED`. Confirmar
actualiza operación, estado `PUBLIC` y `published_at` en una sola transacción;
solo entonces el anuncio aparece en búsqueda y detalle públicos.

Los endpoints de simulación requieren sesión, propiedad y CSRF. PostgreSQL
impide más de un intento pendiente o confirmado por anuncio, y el backend
bloquea y vuelve a validar estado y versión antes de publicar. Los anuncios que
ya eran públicos permanecen visibles sin pagos retroactivos ni fechas
inventadas. Cada publicación nueva vence exactamente 360 horas después de
`published_at`.

Los borradores y anuncios publicados —incluidos los vencidos— pueden editarse
desde “Mis anuncios”. La edición permite actualizar contenido, categoría,
ubicación y contacto, pero conserva identificador, propietario, procedencia,
pago, `published_at` y `expires_at`. El backend vuelve a comprobar sesión, CSRF,
propiedad, estado y la versión `updated_at` antes de guardar. Editar un vencido
no lo vuelve a publicar.

HU-08 no añade migraciones ni cambia el modelo de datos. La concurrencia se
controla de forma optimista comparando el `updated_at` recibido con la versión
bloqueada en PostgreSQL; una versión antigua recibe `409 edit_conflict` sin
sobrescribir datos.

Los borradores propios también pueden eliminarse permanentemente desde “Mis
anuncios”, siempre después de una confirmación explícita. La lista se actualiza
sin recargar la página. El backend bloquea la fila y vuelve a validar sesión,
CSRF, propietario, procedencia `ADVERTISER` y estado `DRAFT`: anuncios ajenos,
demo o inexistentes responden `404 ad_not_available`, y un anuncio propio que ya
no sea borrador responde `409 ad_not_deletable`. Un anuncio publicado vigente
puede retirarse voluntariamente después de confirmación; queda en el historial
como `WITHDRAWN`, sin confundirse con el retiro administrativo `RETIRED` y sin
posibilidad de republicación automática.

La sección privada “Mi perfil” permite consultar y actualizar el nombre personal
o comercial, teléfono general y correo general de contacto. El correo usado para
iniciar sesión se muestra como solo lectura. Los datos del perfil pertenecen a la
cuenta y se almacenan por separado de los contactos elegidos en cada anuncio:
actualizar el perfil no modifica anuncios existentes. La migración `0006` añade
los campos nullable para conservar la compatibilidad con cuentas anteriores.

Las sesiones usan una cookie opaca `HttpOnly`; el token se conserva únicamente
como hash en PostgreSQL. En un entorno HTTPS configura
`ANUNCIOSYA_SESSION_COOKIE_SECURE=true`. Las operaciones autenticadas de
escritura requieren el encabezado CSRF que administra el cliente web.

Validación:

```powershell
uv run pytest
uv run ruff check .
uv run alembic check
```

## Pruebas end-to-end

Playwright ejecuta los flujos reales de anunciante, administrador y visitante en Chromium de
escritorio y móvil contra Vite, FastAPI y PostgreSQL locales. La primera vez,
instala el navegador:

```powershell
cd frontend
npx playwright install chromium
```

Después ejecuta:

```powershell
npm run test:e2e
```

El comando inicia PostgreSQL si es necesario, comprueba que
`ANUNCIOSYA_TEST_DATABASE_URL` apunta a una base terminada en `_test`, hace
`alembic downgrade base`, migra de nuevo hasta `head` y ejecuta el seed dos
veces antes de iniciar los servidores. Nunca usa la base de desarrollo.

Los E2E cubren registro, login, creación de borrador, pago simulado, publicación,
listado propio, perfil, edición y eliminación confirmada de borradores, cancelación,
búsqueda pública, filtros, detalle, contacto, acceso por rol, retiro
administrativo y motivo visible al propietario. También comprueban WCAG A/AA con axe y
ausencia de desbordamiento horizontal en escritorio, tablet y móvil.

### PostgreSQL portátil

`npm run dev` administra automáticamente un clúster por usuario en
`%LOCALAPPDATA%\AnunciosYa\postgresql`, configurado en el puerto 5433. La suite
mantiene una base independiente terminada en `_test`. El servidor se puede
iniciar y detener manualmente con:

```powershell
backend\scripts\start-local-postgres.ps1
backend\scripts\stop-local-postgres.ps1
```

El seed es idempotente: puede ejecutarse varias veces sin duplicar catálogos ni
anuncios de demostración.

## Gate de Release 1

Con PostgreSQL local iniciado, el gate reproducible es:

```powershell
cd backend
uv run ruff check .
uv run alembic check
uv run pytest -q

cd ..\frontend
npm run typecheck
npm test
npm run build
npm audit --omit=dev
npm run test:e2e
```

El alcance verificado no incluye pagos reales, moderación previa, restauración,
apelación ni mensajería interna. Los anuncios nuevos quedan como `ADVERTISER/DRAFT`
hasta confirmar la simulación HU-04; los datos sembrados `DEMO/PUBLIC` y las
publicaciones históricas conservan su visibilidad.

`npm audit --omit=dev` no reporta vulnerabilidades en dependencias de
producción. La auditoría completa incluye actualmente un aviso alto transitivo
de `picomatch` en la cadena de herramientas Vite/Vitest; no forma parte del
bundle de producción y se debe revisar al actualizar esa herramienta.

## Configuración

Los valores configurables se documentan en `frontend/.env.example` y
`backend/.env.example`. Los archivos `.env` locales no deben versionarse ni
contenerse en registros de la aplicación.
