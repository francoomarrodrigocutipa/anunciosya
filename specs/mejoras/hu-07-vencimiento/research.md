# Research: HU-07 Vencimiento automático de anuncios

## Decisiones

### Evaluación temporal en consultas, sin cron ni worker

- **Decisión**: El vencimiento se deriva comparando `expires_at` con `statement_timestamp()` de
  PostgreSQL. Las búsquedas y el detalle públicos incluyen el predicado temporal; las respuestas
  privadas y el resumen calculan el estado temporal usando el mismo reloj.
- **Rationale**: La visibilidad pública se vuelve incorrecta inmediatamente al cumplirse el límite,
  incluso con cero visitas del propietario. No se requiere que un proceso local o un worker esté
  activo ni se introduce retraso de polling. La lógica queda centralizada en consultas existentes.
- **Alternativas consideradas**:
  - Scheduler/in-process background task: descartado porque requiere ciclo de vida, configuración
    de arranque, tratamiento de múltiples workers y polling; además deja una ventana entre vencimiento
    y ejecución.
  - Cron/servicio PostgreSQL externo: descartado por infraestructura adicional y por ser excesivo
    para el entorno local.
  - Cambiar el enum `ad_status` a `EXPIRED`: descartado para no confundir estado de flujo con estado
    temporal ni entrar en conflicto con `RETIRED` de HU-05.

### Fecha de expiración materializada

- **Decisión**: Añadir `expires_at TIMESTAMPTZ NULL`, calculado en la misma transición y con el mismo
  instante UTC que `published_at`, exactamente 360 horas después.
- **Rationale**: La fecha exacta debe conservarse, mostrarse y filtrarse. Guardarla hace legible el
  contrato y permite indexarla; la constraint protege la relación con `published_at`.
- **Alternativas consideradas**:
  - Calcular siempre `published_at + interval` sin columna nueva: rechazado porque la HU pide
    registrar la fecha de vencimiento y la consulta repetida complicaría contrato e índice.
  - Vencimiento configurable: descartado porque la duración es fija en HU-07.

### UTC, reloj de referencia y zona de presentación

- **Decisión**: Instantes persistidos con PostgreSQL `TIMESTAMPTZ`; PostgreSQL provee el instante
  de publicación y de consulta con `statement_timestamp()`, que el backend normaliza a UTC para
  cálculo/serialización. La presentación convierte a `America/Lima`.
- **Rationale**: Mantiene un instante inequívoco y usa un solo reloj autoritativo para publicación,
  filtro público y resumen, evitando desfase entre el reloj Python del servidor y el de PostgreSQL.
  Separa cálculo de presentación.
- **Alternativas consideradas**:
  - Fecha/hora naive o fecha calendario de Perú: descartadas por ambigüedad y duración variable
    ante cambios de zona horaria/calendario.

### Compatibilidad con fechas históricas

- **Decisión**: Backfill de `expires_at` exclusivamente cuando `published_at` existente es no nulo;
  filas sin ese valor quedan con vencimiento nulo y conservan disponibilidad vigente.
- **Rationale**: `published_at` es la fuente de verdad introducida por HU-04. Inferir desde creación,
  actualización o pagos sería arbitrario y contradice la especificación.
- **Alternativas consideradas**:
  - Usar `created_at` para anuncios antiguos: descartado porque publicar y crear son momentos
    distintos.
  - Vencer inmediatamente todo dato legacy sin fecha: descartado porque produciría retiros
    retroactivos no sustentados.

### Categoría derivada y retiro administrativo

- **Decisión**: Mantener `Ad.status` intacto y exponer un `expiry_status` privado derivado;
  `RETIRED` prevalece visualmente y se excluye de resumen. Una fecha previamente iniciada se
  conserva sin modificarse.
- **Rationale**: HU-05 define `RETIRED` como terminal e incluye retiros de borradores y publicaciones.
  Un estado temporal adicional no debe borrar motivo, auditoría o decisión administrativa.
- **Alternativas consideradas**:
  - Transicionar `PUBLIC → EXPIRED`: descartada por enum/migración adicional y carrera del job,
    cuando la comparación temporal ya da la exclusión exacta.

## Referencias del repositorio

- Constitución: expiración automática fuera de Release 1 y cambios aditivos/revisables de esquema.
- HU-04: `published_at` se fija al confirmar publicación y no existe backfill para filas sin fecha.
- HU-05: `RETIRED` y su metadata se conservan; `PUBLIC` es requisito de visibilidad pública.
- Backend actual: `Ad.published_at` es `DateTime(timezone=True)`; confirmación HU-04 ya usa un
  instante UTC; repositorio centraliza búsquedas, detalle y listado privado.
- Frontend actual: “Mis anuncios” y dashboard están en `features/advertiser`; el dashboard inicial
  no tiene consumo API y las tarjetas representan actualmente `DRAFT`, `PUBLIC`, `RETIRED`.
