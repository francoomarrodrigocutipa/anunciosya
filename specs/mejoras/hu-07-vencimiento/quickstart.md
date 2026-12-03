# Quickstart: Validación de HU-07

## Prerrequisitos

- PostgreSQL local de AnunciosYa disponible y configuración backend apuntando a la base local.
- Entorno Python/dependencias del backend instalado con `uv`.
- Dependencias frontend instaladas con npm.
- Datos E2E aislados en una base con sufijo `_test`; no ejecutar los scripts de reset/seed sobre
  bases compartidas.

## Aplicar y revisar la migración

Desde `backend/`:

```powershell
uv run alembic upgrade head
uv run alembic check
```

Esperado: revisión `0011` aplicada; autogenerate no reporta operaciones pendientes.

Verificar con fixtures:

- publicación con `published_at` recibe `expires_at` exactamente 360 horas después;
- publicación histórica sin `published_at` permanece con `expires_at=NULL`;
- borradores, demos y decisiones `RETIRED` mantienen su estado y datos HU-05;
- no se crea fecha basada en `created_at` ni pago.

## Ejecutar pruebas

Desde `backend/`:

```powershell
uv run pytest -q
uv run ruff check .
```

Desde `frontend/`:

```powershell
npm test -- --run
npm run typecheck
npm run build
npm run test:e2e
```

Las pruebas de tiempo usan fechas controladas; no esperan 15 días reales. El E2E debe probar
desktop, tableta y móvil, el límite de 72 horas, la igualdad exacta del vencimiento, búsqueda y
detalle públicos, visibilidad privada del propietario y el resumen sin datos de otra cuenta.

## Resultado esperado

- Antes del vencimiento, búsqueda/detalle públicos muestran el anuncio.
- En `expires_at` exacto y después, búsqueda y detalle público responden como no disponible aunque
  ningún anunciante haya abierto su dashboard.
- “Mis anuncios” conserva el registro, muestra fecha exacta en hora de Perú y estado/días correctos.
- El dashboard cuenta cada publicación propia computable en exactamente una categoría.
- DRAFT, RETIRED, demos y legacy sin publicación confiable no empiezan/reinician una vigencia.
- HU-04 no renueva ni cobra otra vez; HU-05 conserva la decisión y auditoría de retiro.

## Dependencias de aprobación

HU-07 es una mejora posterior a Release 1. La solicitud explícita de implementación aprobó la
especificación y el plan antes de iniciar cambios de código; esta mejora no altera el alcance
histórico de Release 1.

## Registro de ejecución

- Migración local aplicada: `0010 → 0011`; `uv run alembic check` sin operaciones pendientes.
- Backend final: `177 passed`; `ruff` sin hallazgos.
- Frontend final: `64 passed`; `typecheck` y build de producción completados.
- Playwright final: `27 passed` en escritorio, móvil y tableta, incluidos axe y overflow.
- El reset E2E ejecutó dos veces la fixture HU-07 y confirmó su aislamiento a base `_test`.
