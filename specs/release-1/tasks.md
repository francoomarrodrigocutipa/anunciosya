# Tareas de implementación — Release 1

**Alcance**: iteraciones 1 y 2; HU-01, HU-02, HU-03 y HU-06  
**Referencias**: [plan general](plan.md), las cuatro especificaciones de esta carpeta y
`.specify/memory/constitution.md`.

## Convenciones y dependencias

- Ejecutar en el orden T001 → T039. No iniciar una tarea hasta terminar las anteriores, salvo
  pasos indicados como agrupados en una misma tarea.
- Cada tarea identifica la historia relacionada y el resultado comprobable que la cierra.
- HU-02, HU-03 y HU-06 usan el modelo común de anuncios. Todas las lecturas públicas filtran
  obligatoriamente por estado `PUBLIC`, incluyendo demos y anuncios de cuentas.
- Las pruebas son parte de la finalización de cada historia y de los gates transversales.
- No se incluyen pagos, moderación, vencimiento automático ni mensajería interna.

## Fase 1 — Configuración

- [x] T001 [HU-01, HU-02, HU-03, HU-06] Crear la estructura de aplicaciones y pruebas descrita en `specs/release-1/plan.md`: `frontend/src/{app,components,features,lib/api,styles}`, `frontend/tests`, `backend/app/{api/v1,auth,ads,locations,database,core}`, `backend/migrations`, `backend/seed` y `backend/tests/{unit,integration,contract}`. **Finaliza cuando** las carpetas y puntos de entrada mínimos existen y frontend/backend se ejecutan como aplicaciones separadas.
- [x] T002 [HU-01, HU-02, HU-03, HU-06] Configurar React, Vite, TypeScript y Tailwind en `frontend/package.json`, `frontend/vite.config.ts`, `frontend/tsconfig.json` y `frontend/src/styles/`. **Finaliza cuando** el frontend compila en modo desarrollo y producción y Tailwind procesa una pantalla responsive mínima.
- [x] T003 [HU-01, HU-02, HU-03, HU-06] Configurar FastAPI, dependencias Python y punto de entrada en `backend/pyproject.toml` y `backend/app/main.py`. **Finaliza cuando** el backend arranca localmente y publica documentación REST de desarrollo.
- [x] T004 [HU-01, HU-02, HU-03, HU-06] Documentar variables, arranque y conexión local PostgreSQL en `README.md` y `backend/.env.example`. **Finaliza cuando** una persona puede configurar el entorno con valores locales de ejemplo sin secretos versionados.
- [x] T005 [HU-01, HU-02, HU-03, HU-06] Definir configuración común, CORS de origen local explícito y errores REST en `backend/app/core/` y `frontend/src/lib/api/`. **Finaliza cuando** un error de validación y uno inesperado tienen respuestas consistentes, y CORS no permite cualquier origen con credenciales.

## Fase 2 — Base de datos y fundamentos

- [x] T006 [HU-01, HU-02, HU-03, HU-06] Implementar conexión PostgreSQL, gestión de transacciones y configuración de pruebas en `backend/app/database/`. **Finaliza cuando** backend y pruebas de integración pueden conectarse a PostgreSQL local mediante configuración externa.
- [x] T007 [HU-01, HU-02, HU-03, HU-06] Crear la migración inicial de `departments`, `provinces`, `advertisers` y `sessions` en `backend/migrations/versions/`. **Finaliza cuando** una base vacía recibe tablas, claves foráneas y unicidad de correo ejecutando migraciones ordenadas.
- [x] T008 [HU-01, HU-02, HU-03, HU-06] Crear migración de `ads` con propietario opcional, procedencia `DEMO|ADVERTISER`, estado `DRAFT|PUBLIC`, categoría `LABORAL|COMERCIAL|SERVICIOS`, contacto y relaciones geográficas en `backend/migrations/versions/`. **Finaliza cuando** la migración prohíbe combinaciones inválidas de propietario/procedencia y garantiza que departamento y provincia sean compatibles.
- [x] T009 [HU-01, HU-02, HU-03, HU-06] Añadir índices para correo, sesiones, anuncios por propietario/fecha y consultas públicas por procedencia/estado/filtros en `backend/migrations/versions/`. **Finaliza cuando** migraciones crean índices y la suite PostgreSQL verifica su existencia.
- [x] T010 [HU-01, HU-02, HU-03, HU-06] Implementar entidades y repositorios de cuentas, sesiones, ubicaciones y anuncios en `backend/app/{auth,locations,ads}/`. **Finaliza cuando** operaciones de persistencia respetan claves, estados y relaciones de la migración sin reglas públicas duplicadas en el cliente.
- [x] T011 [HU-01, HU-02, HU-03, HU-06] Cargar catálogos regionales y anuncios públicos ficticios de las tres categorías mediante seed idempotente en `backend/seed/`. **Finaliza cuando** ejecutarlo repetidamente no duplica datos y cada demo queda marcado `source=DEMO`, `status=PUBLIC`, con contacto de prueba y ubicación válida.
- [x] T012 [HU-01, HU-02, HU-03, HU-06] Crear fixtures PostgreSQL con dos anunciantes, anuncios privados diferenciados y anuncios demo en `backend/tests/conftest.py`. **Finaliza cuando** las pruebas pueden demostrar aislamiento entre propietarios y separación entre demos y borradores.
- [x] T013 [HU-01, HU-02, HU-03, HU-06] Publicar catálogo de departamentos y provincias mediante esquemas, servicio y routers en `backend/app/locations/` y `backend/app/api/v1/`. **Finaliza cuando** `GET /api/v1/locations/departments` y `GET /api/v1/locations/departments/{id}/provinces` devuelven ubicaciones válidas sin autenticación.

## Fase 3 — HU-01: Autenticación y experiencias de usuario

- [x] T014 [HU-01] Implementar registro con correo normalizado único, validación de credenciales y almacenamiento de hash en `backend/app/auth/`. **Finaliza cuando** `POST /api/v1/auth/register` crea anunciante válido, rechaza correo duplicado o entradas inválidas y nunca devuelve/loguea la contraseña o su hash.
- [x] T015 [HU-01] Implementar login, verificación de sesión y cookie segura en `backend/app/auth/` y `backend/app/api/v1/`. **Finaliza cuando** `POST /api/v1/auth/login` acepta credenciales válidas, rechaza inválidas con error genérico y establece sesión opaca protegida.
- [x] T016 [HU-01] Implementar `GET /api/v1/auth/me`, revocación de sesión con `POST /api/v1/auth/logout` y expiración en `backend/app/auth/`. **Finaliza cuando** logout invalida la sesión en servidor y una sesión expirada/revocada no autentica solicitudes posteriores.
- [x] T017 [HU-01] Implementar `RegisterPage`, `LoginPage` y `SessionProvider` en `frontend/src/features/auth/`. **Finaliza cuando** se completan registro, inicio y cierre de sesión con estados de carga, errores comprensibles y sin persistir tokens en almacenamiento accesible a JavaScript.
- [x] T018 [HU-01] Configurar `AppRouter`, layouts público/privado y `RequireAdvertiser` en `frontend/src/app/`. **Finaliza cuando** `/registro`, `/iniciar-sesion`, `/anuncios` y `/anunciante/panel` muestran la experiencia correcta y la guarda privada redirige a visitantes anónimos.
- [x] T019 [HU-01] Añadir pruebas unitarias, API y de integración PostgreSQL de registro/login/logout en `backend/tests/{unit,integration,contract}/`. **Finaliza cuando** se cubren correo duplicado, credenciales inválidas sin enumeración, expiración/revocación, acceso anónimo denegado y ausencia de secretos en respuestas/logs.
- [x] T020 [HU-01] Verificar responsive y accesibilidad del registro, login, panel y navegación pública con pruebas en `frontend/tests/`. **Finaliza cuando** los flujos son operables por teclado, tienen etiquetas y foco visible y no presentan desbordamiento horizontal en móvil, tableta y escritorio.

## Fase 4 — HU-02: Publicación inmediata y listado propio

- [x] T021 [HU-02] Implementar esquemas y validaciones del anuncio en `backend/app/ads/`: título recortado de 5–120 caracteres, descripción recortada de 20–5.000, categoría admitida, ubicación compatible, nombre de contacto y teléfono de 7–20 dígitos o correo válido. **Finaliza cuando** cada límite y combinación inválida genera error de campo y no persiste anuncio.
- [x] T022 [HU-02] Implementar creación autenticada en `backend/app/ads/` y `backend/app/api/v1/`. **Finaliza cuando** `POST /api/v1/advertiser/ads` asigna propietario desde la sesión y crea siempre `source=ADVERTISER`, `status=PUBLIC`, rechazando propietario/estado enviados por cliente.
- [x] T023 [HU-02] Implementar listado y detalle privado en `backend/app/ads/` y `backend/app/api/v1/`. **Finaliza cuando** `GET /api/v1/advertiser/ads` y `GET /api/v1/advertiser/ads/{id}` devuelven solo anuncios del anunciante actual y no filtran ni exponen anuncios ajenos.
- [x] T024 [HU-02] Construir `AdvertiserDashboardPage`, `MyAdsPage`, `MyAdList` y `MyAdCard` en `frontend/src/features/advertiser/`. **Finaliza cuando** el anunciante autenticado ve título, categoría, departamento, provincia y estado de cada anuncio propio, o un estado vacío útil.
- [x] T025 [HU-02] Construir `CreateAdPage`, `AdForm`, `LocationSelect`, `ContactFields` y resumen de errores en `frontend/src/features/advertiser/`. **Finaliza cuando** se puede enviar un anuncio válido y todos los errores de validación del backend se asocian a su campo sin confirmación falsa.
- [x] T026 [HU-02] Añadir pruebas unitarias y PostgreSQL para validación, persistencia y propiedad en `backend/tests/{unit,integration}/`. **Finaliza cuando** se verifican todos los límites de T021, provincia incompatible, datos en blanco, fallo de guardado, propietario correcto y aislamiento entre dos anunciantes.
- [x] T027 [HU-02] Añadir pruebas de componentes y flujo frontend de creación/listado en `frontend/tests/`. **Finaliza cuando** un anunciante completa el formulario, ve su anuncio como público en su listado y un visitante puede consultarlo sin acceder a rutas privadas.

## Fase 5 — HU-03: Búsqueda pública

- [x] T028 [HU-03] Implementar servicio de búsqueda con filtro obligatorio `status=PUBLIC`, filtros combinados y orden estable por fecha descendente/ID en `backend/app/ads/`. **Finaliza cuando** cada resultado cumple todos los filtros, incluye anuncios públicos de cuentas y excluye borradores.
- [x] T029 [HU-03] Implementar `GET /api/v1/ads` con filtros departamento, provincia y categoría y paginación máxima de 20 en `backend/app/api/v1/`. **Finaliza cuando** respuesta contiene resultados y `page`, `page_size`, `total_items`, `total_pages`; filtros inválidos/incompatibles se manejan de forma segura.
- [x] T030 [HU-03] Añadir pruebas de integración PostgreSQL para búsqueda en `backend/tests/integration/`. **Finaliza cuando** se verifican filtro individual y combinado, provincia incompatible, página fuera de rango, límite de página, estado vacío y exclusión de borradores.
- [x] T031 [HU-03] Implementar `SearchPage`, `AdFilters`, `AdResultsList`, `AdCard`, `Pagination` y `SearchEmptyState` en `frontend/src/features/search/`. **Finaliza cuando** el visitante filtra por ubicación/categoría, combina o limpia filtros y ve estados de resultados y vacío.
- [x] T032 [HU-03] Sincronizar filtros y paginación con query parameters en `frontend/src/features/search/`. **Finaliza cuando** recargar/compartir URL conserva filtros y página, y cambiar o limpiar filtros reinicia a página 1.
- [x] T033 [HU-03] Añadir pruebas del listado, filtros, paginación y responsive en `frontend/tests/`. **Finaliza cuando** los controles conservan filtros al paginar, limpian provincia incompatible y son accesibles por teclado sin desbordamiento en móvil, tableta y escritorio.

## Fase 6 — HU-06: Detalles y contacto

- [x] T034 [HU-06] Implementar lectura de detalle público restringida a `status=PUBLIC` en `backend/app/ads/` y `backend/app/api/v1/`. **Finaliza cuando** `GET /api/v1/ads/{id}` devuelve campos publicables y contacto de demos o anunciantes, mientras ID inexistente o borrador tiene la misma respuesta no disponible.
- [x] T035 [HU-06] Construir `AdDetailPage`, `AdContactPanel` y `NotAvailablePage` en `frontend/src/features/ad-detail/`. **Finaliza cuando** detalle muestra título, descripción, categoría, ubicación y solo medios de contacto existentes; anuncio no disponible ofrece retorno a búsqueda y no existe mensajería interna.
- [x] T036 [HU-06] Integrar enlace desde `AdCard` y retorno al contexto de búsqueda en `frontend/src/features/search/` y `frontend/src/features/ad-detail/`. **Finaliza cuando** abrir un resultado y volver conserva filtros y página si existían, y una visita directa ofrece retorno a `/anuncios`.
- [x] T037 [HU-06] Añadir pruebas de contrato, autorización y UI de detalle en `backend/tests/contract/`, `backend/tests/integration/` y `frontend/tests/`. **Finaliza cuando** se comprueban detalle público, contacto visible, campos opcionales ausentes, respuestas uniformes para draft/inexistente y retorno navegable.

## Fase 7 — Integración y pruebas de Release 1

- [x] T038 [HU-01, HU-02, HU-03, HU-06] Ejecutar pruebas end-to-end del flujo anunciante y visitante en `frontend/tests/e2e/`: registro, login, publicación/listado propio; búsqueda pública, filtros, detalle, contacto y retorno. **Finaliza cuando** el anuncio recién creado aparece públicamente y ambos flujos se completan contra backend y PostgreSQL locales.
- [x] T039 [HU-01, HU-02, HU-03, HU-06] Ejecutar gate de release documentado en `README.md`, `backend/tests/` y `frontend/tests/`: migración desde base vacía, seed repetible, pruebas unitarias/integración/contrato/e2e, revisión de seguridad, responsive y accesibilidad. **Finaliza cuando** todos los checks pasan, o quedan documentadas explícitamente las limitaciones, y se confirma que no hay pagos, moderación, publicación de anuncios privados, mensajería ni vencimiento automático.

## Secuencia y dependencias

```text
T001 → T002 → T003 → T004 → T005
                         ↓
T006 → T007 → T008 → T009 → T010 → T011 → T012 → T013
                                                  ↓
T014 → T015 → T016 → T017 → T018 → T019 → T020
                                      ↓
T021 → T022 → T023 → T024 → T025 → T026 → T027
                ↓             ↓
             T028 → T029 → T030 → T031 → T032 → T033
                                                   ↓
                                  T034 → T035 → T036 → T037
                                                   ↓
                                             T038 → T039
```

La secuencia anterior es deliberadamente conservadora para permitir implementación sin conflictos
ni dependencias implícitas. Tras T013, HU-03 podría desarrollarse en paralelo con HU-01/HU-02 si
se mantiene el contrato común de anuncios y la integración no altera el orden de aceptación final.

## Criterios de aceptación independientes por historia

- **HU-01**: registro, inicio y cierre de sesión verificables; panel protegido; visitante anónimo
  puede acceder a rutas públicas; permisos se validan en backend.
- **HU-02**: anunciante autenticado crea anuncio con validaciones indicadas; queda público y
  aparece tanto en su listado propio como en el portal para visitantes.
- **HU-03**: visitante sin cuenta filtra y pagina anuncios públicos con coincidencia de todos los
  filtros, estado vacío y filtros conservados al navegar.
- **HU-06**: desde resultado se consulta detalle y contacto de demo, se vuelve al contexto de
  búsqueda; borrador y anuncio inexistente no revelan datos y no hay mensajería.

## MVP sugerido

El primer corte demostrable es HU-01: T001–T020, incluyendo base de datos y catálogos necesarios.
Release 1 no está completo hasta integrar HU-02, HU-03 y HU-06 y cerrar T039. Cada incremento
posterior conserva las reglas de privacidad y los gates de pruebas establecidos por la
constitución.
