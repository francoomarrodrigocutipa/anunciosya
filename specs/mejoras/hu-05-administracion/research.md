# Research: HU-05 Gestión administrativa de anuncios

## Decisiones

### Modelo de autorización

- **Decision**: Añadir `role` a la cuenta existente `Advertiser`, con `ADVERTISER` por defecto y
  `ADMIN` como único rol privilegiado de HU-05. Reutilizar la sesión actual y crear una dependencia
  de FastAPI que exija `ADMIN` en el backend.
- **Rationale**: La autenticación ya resuelve la cuenta asociada a cada sesión en cada request.
  Añadir autorización explícita al mismo contexto evita crear una segunda identidad, tokens
  administrativos o una plataforma RBAC para un único rol.
- **Alternatives considered**: Confiar en un guard del frontend (rechazado: no protege endpoints);
  una tabla/perfil administrativo separado (más joins y otra identidad sin necesidad en el
  alcance); aceptar un flag en registro o perfil (rechazado por escalamiento de privilegios).

### Provisión de una cuenta local

- **Decision**: Registrar una cuenta por el flujo existente y promoverla con una CLI local que
  exige `environment=local`, dirección de correo explícita y confirmación interactiva. No se
  sembrarán usuarios/contraseñas predeterminados.
- **Rationale**: La contraseña permanece protegida por el flujo de autenticación ya implementado;
  el cambio de rol requiere acceso local a la base de datos y no se expone por HTTP. La barrera de
  entorno reduce el riesgo de ejecutar accidentalmente la herramienta en otro entorno.
- **Alternatives considered**: Variables `.env` con contraseña admin (secreto persistente y
  riesgo de exposición); cuenta admin hardcoded/seed (credenciales compartidas y predecibles);
  endpoint de promoción (superficie de escalamiento crítica); crear una autenticación paralela
  (innecesaria).

### Persistencia de la retirada

- **Decision**: Persistir `RETIRED`, `removal_reason`, `retired_at` y `retired_by_administrator_id`
  en `ads`. No crear una tabla general de auditoría para esta HU.
- **Rationale**: La especificación define una retirada única y terminal, exige conservar motivo,
  actor e instante, y no contempla reactivación ni secuencia de decisiones. Campos en la fila hacen
  la lectura del anunciante sencilla y mantienen la auditoría unida al anuncio.
- **Alternatives considered**: Eliminar físicamente el registro (incumple conservación); guardar
  solo el motivo fuera del anuncio (hace más compleja la respuesta privada y corre riesgo de
  huérfanos); tabla append-only general de eventos (amplía el alcance sin historial de acciones
  repetibles definido).

### Estado y migración PostgreSQL

- **Decision**: Añadir `RETIRED` al enum actual `ad_status` en una revisión Alembic separada y en la
  siguiente revisión añadir rol, metadatos y constraints de coherencia, ampliando
  `release1_visibility`.
- **Rationale**: PostgreSQL puede impedir usar un valor recién añadido a un enum dentro de la misma
  transacción que lo crea. Una revisión separada garantiza que el valor esté confirmado antes de
  alterar constraints o código que lo utiliza. La migración es aditiva y no cambia estados
  históricos.
- **Alternatives considered**: Reemplazar el enum por `VARCHAR` ahora (cambio invasivo); sumar
  `RETIRED` y consumirlo en una sola transacción (riesgo de compatibilidad según versión de
  PostgreSQL); backfill de las publicaciones existentes (no existe una decisión histórica válida).

### Búsqueda, filtros y contrato HTTP

- **Decision**: Crear endpoints bajo `/api/v1/admin/ads`, reutilizando `AdRepository`, filtros
  tipados, búsqueda parametrizada sobre título/descripción, paginación y envelope de error
  existente. `POST .../{id}/retire` acepta solo el motivo.
- **Rationale**: Separa claramente permisos administrativos de rutas públicas y de propietario,
  preserva patrones REST y permite verificar autorización en cada operación.
- **Alternatives considered**: Ampliar el endpoint público con flags de admin (confunde permisos y
  respuestas); aceptar estados o actor desde el cliente (permite manipulación); devolver todo el
  corpus sin paginar (carga innecesaria y posible exposición).

### Compatibilidad de publicación HU-04

- **Decision**: Mantener el filtro público existente por `status=PUBLIC` y mantener los guards de
  HU-04/HU-08/HU-09 restringidos a `DRAFT`; usar lock de fila durante la retirada.
- **Rationale**: El estado retirado queda excluido automáticamente de búsqueda/detalle y los flujos
  actuales no pueden reactivarlo. El lock serializa una retirada frente a confirmación de pago.
- **Alternatives considered**: Añadir filtros negativos en varios endpoints públicos (más fácil
  olvidar una ruta); aprobación previa antes de publicar (contradice HU-04); actualizar estados
  manualmente sin lock (condición de carrera).

## Contexto investigado

- `.specify/memory/constitution.md`: modularidad React/FastAPI/PostgreSQL, autorización de mínimo
  privilegio, pruebas de límites de acceso; moderación está fuera de Release 1 y requiere aprobación
  de mejora posterior.
- `specs/release-1/01-roles-autenticacion/spec.md`: identidad actual es anunciante email/contraseña,
  sesión revocable y navegación pública; no existen roles administrativos.
- `specs/mejoras/hu-04-pagos/spec.md` y `data-model.md`: publicación inmediata en la confirmación
  simulada, propiedad/CSRF/atomicidad, estado `DRAFT → PUBLIC`, `published_at` histórico.
- `specs/mejoras/hu-09-eliminacion/spec.md`: eliminación solo de borradores por propietario; el
  retiro administrativo debe ser una transición distinta y no una eliminación.
- `backend/app/auth/dependencies.py`: dependencias actuales `AuthDependency` y `CsrfDependency`.
- `backend/app/ads/repository.py` y `public_router.py`: listado público ya limita resultados a
  `AdStatus.PUBLIC`; listados privados filtran por propietario.
- `frontend/src/app/guards.tsx` y `AppRouter.tsx`: guard de anunciante reutilizable como patrón,
  sin tomarlo como barrera de seguridad del servidor.
- `backend/migrations/versions/0007_simulated_payments.py`: cabeza actual de migración `0007`.

No quedan decisiones técnicas bloqueantes para el diseño. La aprobación de implementación continúa
siendo una condición de gobernanza, no una incertidumbre técnica.
