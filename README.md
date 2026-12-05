# AnunciosYa

Plataforma regional de anuncios generales: empleo, inmuebles, vehículos,
artículos, servicios, negocios y otros avisos cotidianos.

El filtro de ubicación cubre los 24 departamentos y Callao, con 74 provincias
seleccionadas con base en las [proyecciones provinciales del INEI](https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1715/libro.pdf)
para 2020. Si el nombre de la ciudad de referencia difiere, se muestra junto a la
provincia (p. ej., «Coronel Portillo (Pucallpa)»).

## Estado de implementación

Release 1 se implementa por fases según `specs/release-1/tasks.md`.

- Fase 1: configuración de frontend y backend — completada.
- Fase 2: PostgreSQL, migraciones, catálogos y datos demo — completada.
- Fase 3: registro, autenticación, sesiones y panel privado — completada.
- Acceso con Google opcional para registro e inicio de sesión.
- Fase 4: publicación inmediata y listado propio de anuncios — completada.
- Fase 5: búsqueda pública, filtros y paginación — completada.
- Fase 6: detalle público y contacto — completada.
- Fase 7: integración E2E y gate de release — completada.
- [HU-04.1](specs/release-2/hu-04-pagos/comprobantes/spec.md): QR ficticio, envío de
  comprobante de prueba y estado «En revisión» — implementada.
- [HU-11](specs/release-2/hu-11-validacion-pagos/spec.md): bandeja privada, revisión manual
  y publicación tras la aprobación — implementada en local.
- Mejora HU-07: vencimiento automático después de 15 días — implementada.
- Gestión ampliada: edición de publicados y retiro voluntario — implementada.
- [Backlog del Release 2](specs/release-2/backlog/spec.md): búsqueda por palabras clave,
  WhatsApp, ayuda de contraseña y progreso del formulario con guardado manual.

La publicación requiere aprobación de una cuenta revisora. El cobro real queda pendiente.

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
- `GET /api/v1/advertiser/ads/{id}/payment-receipt`
- `POST /api/v1/advertiser/ads/{id}/payment-receipt`
- `GET /api/v1/advertiser/ads/{id}/payment-receipt/image`

Rutas privadas del perfil:

- `GET /api/v1/advertiser/profile`
- `PUT /api/v1/advertiser/profile`

Ruta pública de búsqueda:

- `GET /api/v1/ads`
- `GET /api/v1/ads/{id}`

Acepta los filtros opcionales `q`, `department_id`, `province_id` y `category`, además
de `page` y `page_size` con un máximo de 20 elementos. La consulta pública
incluye todos los registros con estado `PUBLIC`, tanto demostrativos como
creados por anunciantes, mientras estén vigentes. `q` admite hasta 120
caracteres: cada palabra se busca en el título o en la descripción sin
distinguir mayúsculas ni tildes vocálicas.

El detalle público muestra únicamente información del anuncio y los medios de
contacto disponibles: correo y número de teléfono, que abre WhatsApp si tiene un formato
compatible. Un borrador, anuncio retirado, anuncio vencido o
identificador inexistente responde de forma uniforme como no disponible.
Cada anuncio puede mostrar un importe opcional en soles. El anunciante puede
añadirlo, cambiarlo o quitarlo
desde «Mis anuncios». Este importe es independiente del pago de publicación.

Los anuncios nuevos se guardan como `ADVERTISER/DRAFT`. Desde «Mis anuncios»,
el propietario puede abrir **Enviar comprobante**, ver el QR ficticio y el precio de
referencia de S/ 5, y adjuntar un JPG o PNG de prueba junto con el número de operación.
El anuncio sigue privado y aparece «En revisión»; mientras tanto no se puede editar
ni eliminar. Solo el propietario y las cuentas revisoras pueden abrir el comprobante.
En **Revisar pagos** se coteja el abono y se aprueba o rechaza el envío. Tras un rechazo,
el anunciante puede corregirlo conservando el intento anterior. La simulación histórica
se usa únicamente en pruebas de regresión. Para configurar una cuenta revisora, consulta
la [guía de validación local](specs/release-2/hu-11-validacion-pagos/quickstart.md).

Los anuncios que ya eran públicos conservan su fecha y visibilidad. La vigencia de
las publicaciones de anunciantes es de 360 horas desde `published_at`.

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
como `WITHDRAWN`, fuera del catálogo público y sin posibilidad de republicación.

Al actualizar una base anterior, la migración `0013` conserva las cuentas y los
pagos. Los avisos ya retirados siguen fuera del catálogo, conservando su contenido
y fecha de retiro. Los roles, motivos y autores del retiro se eliminan del
esquema; solo un respaldo previo permite recuperar esos datos.

En «Mi perfil» se puede actualizar el nombre y guardar varios teléfonos o correos
de contacto. Al crear un anuncio, un contacto único se preselecciona; si hay varios,
el anunciante elige uno. Si aún no tiene ninguno, puede guardarlo desde el mismo
formulario. El correo de inicio de sesión no se ofrece automáticamente como contacto.
El anuncio conserva una copia del medio elegido, así que modificar los contactos
guardados no cambia publicaciones anteriores. La migración `0017` conserva los datos
generales de contacto que ya estaban guardados.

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

Playwright ejecuta los flujos reales de anunciante y visitante en Chromium de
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

Los E2E cubren registro, login, creación de borrador, QR ficticio y comprobante privado,
listado propio, perfil, edición y eliminación confirmada de borradores,
búsqueda pública, filtros, detalle, contacto, vencimiento y retiro voluntario.
También comprueban WCAG A/AA con axe y ausencia de desbordamiento horizontal en
escritorio, tablet y móvil.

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

## Activar el registro y el inicio de sesión con Google en local

1. En [Google Auth Platform](https://console.cloud.google.com/auth/overview),
   configura la pantalla de consentimiento para AnunciosYa. Si la audiencia es
   **Externa** y el proyecto está en modo de prueba, añade las cuentas que lo
   probarán en **Audiencia → Usuarios de prueba**.
2. En **Clientes**, crea un cliente OAuth de tipo **Aplicación web**. Añade esta
   **URI de redireccionamiento autorizada**:
   `http://127.0.0.1:8000/api/v1/auth/google/callback`.
3. Configura las variables de Google en `backend/.env` tomando como referencia
   `backend/.env.example`. Completa `ANUNCIOSYA_GOOGLE_CLIENT_ID` y
   `ANUNCIOSYA_GOOGLE_CLIENT_SECRET` con los datos del cliente. Usa
   `http://127.0.0.1:5173` para abrir la aplicación; `localhost` no comparte las
   cookies con `127.0.0.1`.
4. Reinicia `npm run dev`. Aparecerán «Registrarse con Google» en Registro e
   «Iniciar sesión con Google» en Iniciar sesión. La primera vez crea la cuenta
   y abre el panel; las siguientes abre esa misma cuenta.

El acceso con contraseña sigue disponible. Si ya tienes cuenta con ese correo,
entra con tu contraseña y elige **Vincular Google** en **Mi perfil**. Google
solo comparte la identidad y el correo. El secreto se configura únicamente
en el backend.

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

Los anuncios nuevos quedan como `ADVERTISER/DRAFT` incluso después de enviar un
comprobante de prueba. Los datos sembrados `DEMO/PUBLIC` y las publicaciones
históricas conservan su visibilidad.

`npm audit --omit=dev` no reporta vulnerabilidades en dependencias de
producción. La auditoría completa incluye actualmente un aviso alto transitivo
de `picomatch` en la cadena de herramientas Vite/Vitest; no forma parte del
bundle de producción y se debe revisar al actualizar esa herramienta.

## Configuración

Los valores configurables se documentan en `frontend/.env.example` y
`backend/.env.example`. Los archivos `.env` locales no deben versionarse ni
contenerse en registros de la aplicación.
