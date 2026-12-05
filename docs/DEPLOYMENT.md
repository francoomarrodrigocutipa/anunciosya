# Despliegue gratuito de AnunciosYa

El repositorio admite el despliegue existente con React en Vercel y FastAPI en
Render, o un servicio único en Render mediante `render.yaml`. Ambos usan
PostgreSQL en Supabase.

## Actualizar un despliegue existente de Vercel y Render

- En Render conserva el directorio raíz `backend` y su `Dockerfile`. El
  contenedor aplica las migraciones pendientes y carga las ubicaciones al
  arrancar. Configura `ANUNCIOSYA_DATABASE_URL` con la conexión de Supabase,
  `ANUNCIOSYA_ENVIRONMENT=production` y `ANUNCIOSYA_SESSION_COOKIE_SECURE=true`.
- En Vercel conserva `frontend` como directorio raíz. El build usa `/api/v1`
  por defecto. Si Vercel ya tiene `VITE_API_BASE_URL`, debe valer `/api/v1`
  para que `frontend/vercel.json` reenvíe las peticiones a Render en el mismo
  origen del navegador. Ajusta el destino de la regla si cambias de servicio.
- Para habilitar Google posteriormente, usa como URI de retorno
  `https://TU_DOMINIO_WEB/api/v1/auth/google/callback`: debe ser el dominio
  público de Vercel o su dominio personalizado, servido por la misma regla de
  reenvío.

## Límites del plan gratuito

- Render suspende el servicio después de 15 minutos sin tráfico. La primera
  visita posterior puede tardar cerca de un minuto.
- Los límites de conexiones, almacenamiento y cómputo dependen del plan de Supabase.
- Render no ofrece un SLA para servicios gratuitos. Esta opción es adecuada
  para una prueba con aproximadamente 10 usuarios, no para un servicio crítico.
- No usar PostgreSQL Free de Render: la base gratuita expira después de 30 días.

## 1. Publicar el código en GitHub

Desde la raíz del proyecto:

```powershell
git init
git add .
git commit -m "Preparar AnunciosYa para producción"
git branch -M main
```

Crea en GitHub un repositorio **privado** vacío llamado `AnunciosYa`. No marques
las opciones para crear README, `.gitignore` ni licencia. Después ejecuta los
dos comandos que GitHub muestra bajo “push an existing repository”, por ejemplo:

```powershell
git remote add origin https://github.com/TU_USUARIO/AnunciosYa.git
git push -u origin main
```

`backend/.env` está ignorado y no debe agregarse. Antes del push, comprueba:

```powershell
git status
git ls-files | Select-String -Pattern '(^|/)\.env($|\.)'
```

El segundo comando solo debe mostrar archivos `.env.example`.

## 2. Crear PostgreSQL en Supabase

1. Crea un proyecto en <https://supabase.com/> y elige una región cercana a los usuarios.
2. En **Project Settings → Database → Connection string**, selecciona URI.
3. Usa la conexión directa si el host es accesible desde el proveedor del backend.
   Si necesitas IPv4, usa el **Session pooler** de Supabase (puerto `5432`), no
   el pooler en modo Transaction (puerto `6543`).
4. Conserva usuario, contraseña, host y nombre de base como secreto.

Supabase entrega una URL similar a:

```text
postgresql://postgres.PROJECT_REF:CONTRASEÑA@HOST:5432/postgres?sslmode=require
```

Configura **SSL obligatorio** y copia la URL completa a `ANUNCIOSYA_DATABASE_URL`
en Render. AnunciosYa adapta el controlador asíncrono y el parámetro SSL para
SQLAlchemy y Alembic. No uses la `service_role` key ni la `anon` key como URL de
base de datos; el backend se conecta directamente a PostgreSQL. Nunca pongas la
URL ni sus credenciales en el frontend, GitHub, `.env.example`, capturas ni
documentación.

Las migraciones Alembic crean las tablas y los índices al iniciar el servicio.
Desactiva la Data API de Supabase en los ajustes del proyecto: el navegador
consulta FastAPI y solo el servidor usa la conexión a PostgreSQL.

## 3. Crear un servicio único en Render

1. Crea una cuenta gratuita en <https://render.com/> usando GitHub.
2. Selecciona **New → Blueprint**.
3. Autoriza el repositorio privado `AnunciosYa`.
4. Render detectará `render.yaml`.
5. Cuando solicite `ANUNCIOSYA_DATABASE_URL`, pega la URL PostgreSQL de Supabase.
6. Configura `ANUNCIOSYA_PAYMENT_REVIEWER_IDS` como una lista JSON de UUID de las
   cuentas revisoras autorizadas, por ejemplo `["UUID_DE_LA_CUENTA"]`.
7. Confirma el despliegue.

El contenedor realiza automáticamente:

1. build del frontend;
2. instalación del backend;
3. `alembic upgrade head`;
4. carga idempotente del catálogo de departamentos y provincias;
5. inicio de FastAPI y entrega de la SPA.

En producción no se cargan anuncios de demostración automáticamente. Solo se
cargan las ubicaciones necesarias para crear anuncios y buscar. El seed local de
anuncios demo sigue disponible mediante `uv run python -m seed.seed_demo`.

Render asignará una dirección similar a:

```text
https://anunciosya.onrender.com
```

No es necesario comprar dominio. HTTPS y las cookies seguras quedan activos.

## 4. Validar producción

Comprueba:

- `https://TU_SERVICIO.onrender.com/api/v1/health` responde `{"status":"ok"}`;
- la portada abre y permite navegar;
- registro, login y cierre de sesión funcionan;
- un borrador se puede crear, editar y eliminar;
- un comprobante de prueba deja el borrador «En revisión» y fuera del catálogo público;
- las publicaciones existentes conservan su vencimiento;
- un anuncio retirado o vencido no aparece públicamente.

## 5. Activar acceso con Google (opcional)

En el cliente de tipo **Aplicación web** de Google Auth Platform añade la
URL HTTPS de retorno de tu servicio entre las **URI de redireccionamiento
autorizadas**. Ejemplo:

```text
https://TU_SERVICIO.onrender.com/api/v1/auth/google/callback
```

En **Environment** de Render configura `ANUNCIOSYA_GOOGLE_CLIENT_ID`,
`ANUNCIOSYA_GOOGLE_CLIENT_SECRET` y `ANUNCIOSYA_GOOGLE_REDIRECT_URI`, con la misma
URL exacta. React y FastAPI comparten origen, así que no hace falta definir
`ANUNCIOSYA_GOOGLE_FRONTEND_ORIGIN`. Las cookies HTTPS deben estar activas.
Tras el despliegue, verifica el registro, el inicio de sesión y la vinculación
desde **Mi perfil** con una cuenta admitida por la audiencia de Google.

## Operación y datos

- Cada push a `main` inicia un despliegue automático.
- Las migraciones se aplican antes de iniciar el servidor.
- Los datos viven en Supabase y sobreviven reinicios y despliegues de Render.
- Exporta periódicamente una copia con Supabase o `pg_dump`; un plan gratuito no
  sustituye una estrategia de respaldo.
- Los comprobantes se guardan como `BYTEA` en PostgreSQL para mantenerlos privados
  y servirlos solo tras autorización del backend. Es compatible con Supabase; si
  el volumen crece, conviene migrar esos binarios a un bucket privado de Supabase
  Storage antes de aumentar los límites de archivo.
- Si el proyecto deja de ser una prueba o necesita respuesta inmediata, cambia
  el servicio Render a un plan sin suspensión.
