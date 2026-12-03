# Quickstart de validación: HU-05 Administración de anuncios

Este documento define las comprobaciones de aceptación de HU-05 implementada. No
instala una cuenta privilegiada por defecto ni contiene credenciales. La solicitud
explícita de implementación registró la aprobación formal de esta mejora posterior
a Release 1.

## Prerrequisitos

- Entorno local ya preparado según `README.md`: PostgreSQL local, `backend/.env`, `uv`, Node.js y
  dependencias frontend.
- La base de desarrollo debe estar identificada como local; no usar la base `_test` como destino de
  promoción.
- Migraciones aplicadas hasta `head`.
- Una cuenta de prueba normal creada por `/registro` con credencial elegida localmente.

## Preparar una cuenta de administrador local

1. Iniciar los servicios con `npm run dev` y registrar una cuenta desde la interfaz normal.
2. En `backend/`, ejecutar `uv run python -m app.auth.admin_cli promote correo@example.com`,
   proporcionando el correo de esa cuenta y confirmando la acción interactivamente.
3. La herramienta debe rechazar cualquier `ANUNCIOSYA_ENVIRONMENT` distinto de `local`, no crear
   cuentas y no solicitar ni imprimir contraseñas.
4. Iniciar sesión con esa cuenta; `/auth/me` debe informar `role=ADMIN`. Una cuenta registrada sin
   promoción debe continuar como `ADVERTISER`.

No se debe crear un usuario/contraseña conocido en seeds, scripts E2E o documentación.

## Validación API

Usar las rutas definidas en [contrato OpenAPI](contracts/admin-advertisements.openapi.yaml).

1. `GET /api/v1/admin/ads` autenticado como ADMIN devuelve página, total y estados; probar `q`,
   `status`, `source`, `category`, `department_id`, `province_id` y combinaciones.
2. `GET /api/v1/admin/ads/{id}` devuelve contenido para moderación y atribución mínima, nunca
   credenciales, hashes o tokens.
3. `POST /api/v1/admin/ads/{id}/retire` con CSRF y `{ "reason": "..." }` devuelve estado `RETIRED`,
   razón, instante y actor.
4. Repetir `GET /api/v1/ads` y `GET /api/v1/ads/{id}`: el anuncio retirado no aparece y el detalle
   responde no disponible, sin motivo.
5. Iniciar sesión como propietario: `GET /api/v1/advertiser/ads` muestra el anuncio retirado y la
   razón. Una cuenta distinta no puede consultarlo.
6. Repetir la confirmación de retiro y enviar motivo vacío, solo espacios o de más de 1.000
   caracteres: se rechaza sin reemplazar la decisión ni cambiar datos.

## Matriz mínima de autorización

| Identidad | Listado/Detalle admin | Retiro con CSRF |
|---|---:|---:|
| Sin sesión | `401` | `401` |
| Sesión expirada/revocada | `401` | `401` |
| Anunciante | `403` | `403` |
| Admin sin CSRF válido | No aplica a GET | `403` |
| Admin con sesión y CSRF | `200` | `200` si no retirado |

También intentar inyectar `role`, `retired_by_administrator_id`, `status` y marcas temporales:
registro/perfil no deben promover roles y el endpoint de retiro debe rechazar campos extra.

## Migraciones y regresión

Desde `backend/`:

```powershell
uv run alembic upgrade head
uv run alembic check
uv run pytest -q
uv run ruff check .
```

Verificar migración desde `0007` y desde base vacía, downgrade documentado, roles previos
`ADVERTISER`, anuncios históricos sin estado/motivo inventado, pagos preservados y constraints
para metadata de retiro.

Desde `frontend/`:

```powershell
npm run typecheck
npm test
npm run build
npm run test:e2e
```

Playwright debe demostrar el flujo de administración y las denegaciones para visitante/anunciante
en escritorio, tableta y móvil; verificar teclado, axe, ausencia de overflow, búsqueda pública y
vista privada del propietario. La configuración E2E debe continuar usando exclusivamente la base
con sufijo `_test`.

## Resultado esperado

Un usuario con rol ADMIN consulta todos los anuncios y puede retirar uno solo tras confirmar con
motivo. La decisión se conserva junto con actor y hora; el público deja de verlo; el propietario
puede consultar el motivo. HU-04 sigue publicando automáticamente anuncios elegibles al confirmar
la simulación y no requiere aprobación previa.

## Registro de ejecución

- Baseline previo a HU-05: backend `133 passed`; frontend `51 passed`.
- Migraciones aplicadas localmente: `0007 → 0008 → 0009 → 0010`.
- `uv run alembic check`: sin operaciones nuevas detectadas tras implementar los modelos.
- Backend final: `160 passed`; `ruff` sin hallazgos; `alembic check` sin
  operaciones pendientes.
- Frontend final: `61 passed`; `typecheck` y build de producción completados.
- Playwright: `24 passed` en Chromium de escritorio, móvil y tableta, con axe y
  comprobación de overflow en el flujo HU-05.
- El reset automatizado vacía explícitamente solo la base con sufijo `_test`
  antes del downgrade. El downgrade normal continúa rechazando la eliminación
  de auditoría si existen anuncios `RETIRED`.
