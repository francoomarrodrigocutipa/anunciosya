# Plan de implementación — Release 1

**Fecha**: 2026-11-17  
**Alcance**: cuatro historias, distribuidas en las iteraciones 1 y 2 del backlog original.

| Iteración | Historias de usuario |
| --- | --- |
| 1 | [HU-01 — Roles y autenticación](hu-01-roles-autenticacion/spec.md), [HU-02 — Creación de anuncios](hu-02-publicacion/spec.md) |
| 2 | [HU-03 — Búsqueda pública](hu-03-busqueda/spec.md), [HU-06 — Detalles y contacto](hu-06-detalles-contacto/spec.md) |

La asignación de cada historia conserva su release e iteración originales. El plan
describe la implementación de Release 1: aunque la tabla original de HU-02 indicaba
guardar como borrador, esa versión implementó la publicación inmediata. El
[flujo actual de HU-02.1](../release-2/backlog/spec.md#hu-021--creación-por-pantallas-y-guardado-manual-del-anuncio)
guarda el anuncio como borrador privado.

## Resumen

Release 1 entrega dos experiencias coherentes: anunciantes registrados pueden autenticarse,
publicar anuncios inmediatamente y consultar los anuncios de su propiedad; los visitantes pueden
buscar y consultar gratuitamente todos los anuncios públicos, incluyendo sus datos de contacto.
Frontend y backend son aplicaciones separadas con contrato REST explícito y PostgreSQL local.

La visibilidad pública incluye datos de demostración y anuncios válidos creados por anunciantes.
No se implementan pagos, moderación, mensajería interna ni vencimiento automático.

## Decisiones de compatibilidad entre especificaciones

- Se unifican las rutas web privadas en `/anunciante/panel` y
  `/anunciante/anuncios`; el formulario se ubica en `/anunciante/anuncios/nuevo`.
- La búsqueda y los detalles son públicos sin sesión. Se mantiene el número de página y filtros
  en la URL de búsqueda y al volver desde un detalle.
- Los anuncios válidos de cuentas se guardan como `PUBLIC` y alimentan inmediatamente los mismos
  endpoints públicos que el catálogo de demostración.
- Se usa una fuente única de anuncios para ambos tipos, con filtro público obligatorio en la capa
  de servicio/repositorio. Los datos de demostración usan el mismo modelo, pero su procedencia
  (`DEMO`) permite controlarlos y sembrarlos separadamente.
- El esquema admite estados extensibles. Los flujos de pago o moderación no se implementan en
  Release 1.
- Resolución para especificaciones: la regla de constitución de no exponer borradores prevalece
  ante cualquier interpretación más amplia de visibilidad.

## Arquitectura

### Frontend

Aplicación React + Vite + TypeScript + Tailwind CSS, separada del backend. Las páginas usan
componentes de presentación, módulos de feature y una capa de cliente REST tipada. La navegación
pública y privada comparte componentes visuales básicos sin compartir permisos implícitos.

Responsabilidades:

- Rutas y guardas de presentación para experiencias públicas y de anunciante. Las guardas de
  frontend mejoran la experiencia, pero nunca sustituyen autorización del backend.
- Formularios con validación inmediata y presentación de errores de validación del servidor.
- Búsqueda con filtros y paginación representados en query parameters para permitir volver,
  compartir y recargar el estado.
- Componentes responsive y accesibles, con etiquetas, semántica, foco visible y navegación por
  teclado.

### Backend

Aplicación Python + FastAPI con módulos de dominio separados (`auth`, `ads`, `locations`).
Endpoints REST versionados bajo `/api/v1`. Las rutas delegan en servicios de dominio; estos
aplican reglas de negocio y permisos y utilizan repositorios para persistencia PostgreSQL.
Los esquemas de entrada/salida son explícitos y no exponen campos internos ni credenciales.

El filtrado público se implementa como una consulta limitada a registros con estado `PUBLIC`, no
como filtro confiado al cliente. Las consultas privadas derivan el anunciante de la identidad
autenticada y acotan la lectura por propietario.

## Estructura de carpetas propuesta

```text
frontend/
├── src/
│   ├── app/                 # Router, layout, configuración y guards de experiencia
│   ├── components/
│   │   ├── common/          # Botones, campos, estados y navegación reutilizable
│   │   ├── ads/             # Tarjeta, filtros, paginación y resumen de anuncio
│   │   └── forms/           # Campos y errores accesibles
│   ├── features/
│   │   ├── auth/            # Registro, login, logout, estado de sesión
│   │   ├── advertiser/     # Panel, listado privado, formulario de creación
│   │   ├── search/          # Búsqueda pública, filtros, paginación, estados vacíos
│   │   └── ad-detail/       # Detalle y presentación de contacto
│   ├── lib/api/             # Cliente REST, tipos y manejo uniforme de errores
│   └── styles/
└── tests/
    ├── unit/
    └── e2e/

backend/
├── app/
│   ├── main.py
│   ├── api/v1/              # Routers y dependencias de autenticación
│   ├── auth/                # Registro, credenciales, sesiones
│   ├── ads/                 # Entidades, esquemas, servicios y repositorios
│   ├── locations/           # Catálogo y validación departamento/provincia
│   ├── database/            # Conexión, configuración y transacciones
│   └── core/                # Configuración, errores y seguridad transversal
├── migrations/              # Migraciones PostgreSQL versionadas
├── seed/                    # Datos de demostración repetibles
└── tests/
    ├── unit/
    ├── integration/
    └── contract/

specs/release-1/
├── plan.md
├── tasks.md
├── hu-01-roles-autenticacion/
├── hu-02-publicacion/
├── hu-03-busqueda/
└── hu-06-detalles-contacto/
```

## Modelo de datos y relaciones

### `advertisers`

- `id`: UUID, clave primaria.
- `email`: requerido, normalizado y único.
- `password_hash`: requerido; nunca se devuelve ni se registra.
- `created_at`, `updated_at`: marcas de auditoría.
- La identidad representa el rol anunciante; no se crea cuenta para visitante público.

### `sessions`

- `id`: UUID, clave primaria.
- `advertiser_id`: clave foránea a `advertisers.id`.
- `token_hash`: valor de sesión protegido; no se persiste ni devuelve el token en claro.
- `expires_at`, `revoked_at`, `created_at`.
- Relación: un anunciante tiene cero o más sesiones activas o revocadas.

### `departments` y `provinces`

- `departments`: `id`, `name`, identificador regional único.
- `provinces`: `id`, `department_id`, `name`, identificador regional único.
- Relación: un departamento contiene muchas provincias. La selección de provincia se valida
  contra el departamento, también en backend.

### `ads`

- `id`: UUID, clave primaria.
- `owner_advertiser_id`: nullable para datos de demostración; FK a `advertisers.id` para anuncios
  creados por cuenta.
- `source`: `DEMO` o `ADVERTISER`.
- `title`, `description`, `category` (Empleo, Inmuebles, Vehículos, Artículos, Servicios,
  Negocios u Otros).
- `department_id`, `province_id`: FKs a catálogos regionales y pareja consistente.
- `contact_name`, `contact_phone`, `contact_email`.
- `status`: `DRAFT` o `PUBLIC`; anuncios válidos de anunciante se crean como `PUBLIC`.
- `created_at`, `updated_at`.
- Invariantes: anuncios `ADVERTISER` requieren propietario; demos públicos carecen de propietario.
  Todo registro con estado `PUBLIC` es elegible para búsqueda y detalle público.

Los anuncios de demostración se guardan en `ads` para compartir validaciones, tarjetas y detalle,
pero llevan `source=DEMO`, pueden carecer de propietario y se insertan/reemplazan de forma
idempotente por el seed. La capa pública exige `status=PUBLIC`.
La capa privada exige `source=ADVERTISER` y `owner_advertiser_id` igual al anunciante autenticado.

### Evolución compatible con Release 2

El campo `status` es una enumeración extensible a través de migraciones aditivas. Release 2 podrá
añadir tablas separadas de pagos, revisión/moderación y eventos de estado, vinculadas por `ad_id`,
así como transiciones para ocultar o restaurar publicaciones. No se anticipa lógica de pagos ni
moderación en el flujo actual.

## Contrato REST propuesto

Todos los endpoints viven bajo `/api/v1`. Los cuerpos JSON usan nombres consistentes en
`snake_case`; fechas se devuelven en ISO 8601 y los identificadores son opacos UUID. Respuestas de
error tienen forma común con código estable, mensaje seguro y errores de campo cuando aplique.

| Método y ruta | Acceso | Propósito |
|---|---|---|
| `POST /auth/register` | Público | Crear anunciante; no inicia sesión automáticamente |
| `POST /auth/login` | Público | Autenticar correo y contraseña e iniciar sesión |
| `POST /auth/logout` | Sesión válida | Revocar la sesión activa |
| `GET /auth/me` | Sesión válida | Consultar identidad del anunciante actual |
| `GET /locations/departments` | Público | Listar departamentos |
| `GET /locations/departments/{id}/provinces` | Público | Listar provincias del departamento |
| `POST /advertiser/ads` | Anunciante | Validar y publicar anuncio como `PUBLIC` |
| `GET /advertiser/ads` | Anunciante | Listar solo anuncios propios, con paginación |
| `GET /advertiser/ads/{id}` | Anunciante propietario | Consultar detalle privado propio |
| `GET /ads` | Público | Listar anuncios públicos; filtros opcionales `department_id`, `province_id`, `category`, `page`, `page_size` |
| `GET /ads/{id}` | Público | Consultar detalle de cualquier anuncio público |

La lista pública responde con elementos resumidos y metadatos de paginación (`page`, `page_size`,
`total_items`, `total_pages`). El detalle público incluye los campos del anuncio y contacto
publicables, no identidad interna, correo de cuenta ni información privada del anunciante.
Página predeterminada: 1; tamaño máximo: 20; orden: `created_at` descendente con `id` como
desempate estable.

Validación de creación según HU-02: título recortado de 5–120 caracteres; descripción recortada
de 20–5.000; una categoría admitida; departamento y provincia compatibles; nombre de contacto y
al menos uno de teléfono (7–20 dígitos tras normalizar) o correo válido. Respuesta de error
identifica campos sin crear un registro.

Los endpoints privados requieren sesión válida. Al solicitar un anuncio privado ajeno, el
backend devuelve el mismo resultado no disponible que para ID inexistente, evitando revelar
existencia. La exploración y el detalle públicos nunca devuelven anuncios en borrador.

## Autenticación y permisos

- Registro con correo normalizado único y contraseña; persistir únicamente hash con algoritmo
  estándar de derivación seguro y parámetros configurables. Nunca loguear credenciales.
- Sesión opaca con token aleatorio de alta entropía; persistir hash, fecha de expiración y
  revocación. Transportar en cookie `HttpOnly`, `Secure` en entornos HTTPS y `SameSite` adecuado
  para frontend/backend separados. Protección CSRF en operaciones con cookie y validación de
  origen; no guardar token de sesión en almacenamiento accesible a JavaScript.
- La configuración local documentará orígenes permitidos; CORS se limita al frontend local
  explícito, nunca comodín con credenciales.
- Login devuelve error genérico para credenciales incorrectas. Logout revoca sesión en servidor.
- Usuarios comunes son anónimos: pueden leer `/locations/*` y `/ads` públicos; no tienen
  capacidades de escritura.
- Anunciantes pueden usar autenticación y endpoints privados propios. Crear siempre asigna
  `owner_advertiser_id` desde la sesión y `status=PUBLIC`; se ignoran o rechazan dichos campos si
  el cliente intenta proporcionarlos.
- Comprobar identidad, rol y propiedad en cada solicitud backend, no solo en rutas React. Las
  validaciones cubren IDOR, sesiones expiradas/revocadas y cambios de propietario.

## Componentes principales de React

- `AppRouter`, `PublicLayout`, `AdvertiserLayout`, `RequireAdvertiser`: navegación y presentación
  de sesión; la guarda no sustituye controles backend.
- `RegisterPage`, `LoginPage`, `SessionProvider`: alta, login, logout y estados de autenticación.
- `AdvertiserDashboardPage`: panel privado con enlaces a crear y revisar anuncios.
- `MyAdsPage`, `MyAdList`, `MyAdCard`, `PrivateEmptyState`: listado propio y estado vacío.
- `CreateAdPage`, `AdForm`, `LocationSelect`, `ContactFields`, `FieldErrorSummary`: creación
  validada con los límites acordados.
- `SearchPage`, `AdFilters`, `AdResultsList`, `AdCard`, `Pagination`, `SearchEmptyState`: búsqueda
  pública con filtros y estado serializados en URL.
- `AdDetailPage`, `AdContactPanel`, `NotAvailablePage`: detalle público, contacto y manejo de ID
  inexistente/no público.
- `apiClient` y módulos `authApi`, `adsApi`, `locationsApi`: cliente REST, tipos compartidos con
  contratos y traducción uniforme de errores.

## Migraciones y datos de prueba

1. Primera migración: catálogos de departamento y provincia, anunciantes y sesiones con claves,
   restricciones y unicidad.
2. Segunda migración: anuncios, enums/constraints de categoría y estado, claves foráneas,
   validación de consistencia departamento-provincia e índices.
3. Índices iniciales: correo normalizado único; sesión por token_hash y expiración; anuncios por
   propietario/fecha; anuncios públicos por estado/fecha y campos de filtros.
4. Migraciones versionadas y ejecutables en orden; probar avance desde base vacía y consistencia
   después de cada migración. No modificar manualmente el esquema fuera de migraciones.
5. Seed reproducible e idempotente para catálogos regionales y anuncios demo en las tres
   categorías y varias ubicaciones. Los demos tienen contacto ficticio claramente identificable
   como de prueba y no usan datos personales reales.
6. Fixtures de pruebas generan al menos dos anunciantes, anuncios propios separados, demos
   públicos y borradores privados. El seed no crea cuentas con contraseñas predeterminadas en
   entornos de uso real.

## Estrategia de pruebas

- **Unitarias backend**: validaciones de correo/contraseña, normalización de contacto, límites de
  campos, categorías, correspondencia departamento-provincia y reglas de visibilidad.
- **Integración PostgreSQL**: migraciones; unicidad; relaciones; publicación persistente inmediata;
  filtros combinados y paginación; visibilidad de demos y anuncios de cuentas.
- **Contrato API**: esquemas y códigos de respuesta para registro/login/logout, errores de
  validación, recursos propios, paginación, filtros y detalle no disponible.
- **Seguridad/autorización**: sin sesión, sesión expirada y revocada; anunciante A contra anuncio
  de B; manipulación de IDs; borrador directo en búsqueda y detalle; errores sin enumeración de
  cuentas; secretos ausentes en respuestas y logs.
- **Frontend**: componentes/formularios, estados de carga/error/vacío, sincronización filtros-URL,
  navegación de detalle-retorno y guards.
- **End-to-end**: registro → login → publicar anuncio → verlo en listado propio → confirmar su
  presencia pública; visitante anónimo → filtrar anuncios → abrir detalle → ver contacto → volver
  conservando búsqueda.
- **Responsive y accesibilidad**: flujos principales en móvil, tableta y escritorio; teclado,
  etiquetas, foco visible, mensajes de validación y ausencia de desbordamiento horizontal.

## Orden de desarrollo y dependencias

1. **Base de proyecto y contratos**: estructura frontend/backend, configuración local PostgreSQL,
   manejo común de errores, catálogos y contrato de respuestas. Fundamento común para todas las
   historias.
2. **Persistencia y migraciones**: departamentos/provincias, anunciantes, sesiones y anuncios;
   seed idempotente de demos. La tabla anuncio incluye desde el inicio origen, propietario y
   estado para resolver visibilidad sin duplicar modelos.
3. **HU-01 — Identidad y roles**: registro, login, logout, sesión, `/auth/me`, rutas públicas y
   privadas. Dependencia de esquema de cuentas/sesiones.
4. **HU-02 — Publicación y listado propio**: validación, publicación inmediata, listado propio,
   estado vacío y comprobaciones de propiedad. Depende de HU-01, migraciones y catálogos.
5. **HU-03 — Búsqueda pública**: filtros por departamento/provincia/categoría, paginación, URL
   reproducible y estados vacíos usando anuncios públicos. Depende de catálogos y seed; puede
   avanzar en paralelo con HU-02 tras acordar contrato común de anuncio.
6. **HU-06 — Detalle y contacto**: detalle de anuncios públicos, acceso desde tarjeta, retorno a
   búsqueda y estado no disponible uniforme. Depende del modelo/contrato público y la navegación
   de HU-03.
7. **Integración y aceptación Release 1**: ejecutar recorrido end-to-end combinado, revisión de
   autorización, responsive, accesibilidad, documentación local y gates constitucionales.

Las historias pueden desarrollarse en ramas paralelas después de fijar el modelo y contratos; la
integración final respeta las dependencias anteriores. HU-03 y HU-06 comparten estrictamente el
filtro de visibilidad pública.

## Extensión a Release 2

Release 2 debe introducir sus propios requisitos y migraciones aditivas. Se prevén entidades
separadas para intentos/transacciones de pago, decisiones y revisiones de moderación, y eventos
auditables de transición del anuncio. Un servicio de ciclo de vida podrá ocultar publicaciones,
registrar decisiones y restaurarlas tras una revisión. Los endpoints públicos ya consultan por
estado, por lo que la expansión no requiere cambiar las rutas de visitante. No se añade ninguna de
esas capacidades en este plan de Release 1.

## Verificación de constitución

- **Calidad y valor**: cada historia se vincula a sus criterios verificables y flujo de usuario.
- **Seguridad y privacidad**: permisos backend, propiedad, sesiones revocables y exposición
  pública limitada a los campos publicables del anuncio.
- **Arquitectura modular**: frontend/backend separados, REST versionado y módulos por dominio.
- **Pruebas**: unitarias, integración PostgreSQL, contrato, seguridad y recorridos end-to-end.
- **Responsive y accesibilidad**: aplicadas explícitamente a formularios, listado, filtros y
  detalle.
- **Límites de release**: pagos, moderación y vencimiento automático fuera de Release 1.
