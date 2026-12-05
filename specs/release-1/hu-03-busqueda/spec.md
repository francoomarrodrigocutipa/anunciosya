# Feature Specification: HU-03 Búsqueda pública de anuncios

**Release**: 1

**Created**: 2026-11-17

**Status**: Implemented

**Input**: HU-03: Los visitantes podrán buscar anuncios gratuitamente, filtrando por departamento,
provincia y categoría.

**Mejora de Release 2:** [HU-03.1 — Búsqueda por palabras clave](../../release-2/backlog/spec.md#hu-031--búsqueda-por-palabras-clave).

## User Scenarios & Testing

### User Story 1 - Explorar anuncios públicos (Priority: P1)

Como visitante, quiero explorar gratuitamente un listado de anuncios públicos generales para
descubrir oportunidades y ofertas sin registrarme.

**Why this priority**: La búsqueda pública constituye la principal vía de descubrimiento para
usuarios comunes y debe estar disponible sin barreras de registro.

**Independent Test**: Abrir la página de búsqueda sin iniciar sesión y verificar que se muestran
anuncios públicos de demostración y de cuentas con información resumida y navegación entre páginas.

**Acceptance Scenarios**:

1. **Given** un visitante sin sesión, **When** abre `/anuncios`, **Then** ve un listado paginado
   de anuncios públicos sin pagar ni registrarse.
2. **Given** resultados públicos disponibles, **When** el visitante consulta el listado,
   **Then** cada elemento muestra título, categoría, departamento y provincia.
3. **Given** que existen anuncios en más de una página, **When** el visitante avanza o retrocede
   entre páginas, **Then** ve resultados distintos de la misma búsqueda sin perder los filtros
   seleccionados.

### User Story 2 - Combinar filtros geográficos y de categoría (Priority: P1)

Como visitante, quiero combinar filtros de departamento, provincia y categoría para encontrar
anuncios relevantes a mi ubicación e interés.

**Why this priority**: La ubicación y el tipo de anuncio son los criterios principales para
acotar resultados regionales.

**Independent Test**: Seleccionar departamento, provincia y categoría, aplicar la búsqueda y
verificar que cada resultado coincide con todos los filtros activos.

**Acceptance Scenarios**:

1. **Given** que hay anuncios públicos de varias categorías y ubicaciones, **When** se aplica
   únicamente un departamento, **Then** todos los resultados corresponden a ese departamento.
2. **Given** un departamento seleccionado, **When** se selecciona una provincia válida y una
   categoría, **Then** todos los resultados cumplen simultáneamente departamento, provincia y
   categoría.
3. **Given** una provincia seleccionada, **When** el visitante cambia el departamento por uno al
   que esa provincia no pertenece, **Then** la provincia se limpia o se solicita elegir una
   provincia compatible antes de aplicar la búsqueda.
4. **Given** filtros activos, **When** el visitante los limpia, **Then** el listado vuelve a
   mostrar resultados sin esos filtros.

### User Story 3 - Entender cuando no hay coincidencias (Priority: P2)

Como visitante, quiero saber cuándo mis filtros no encuentran anuncios y cómo volver a ampliar
la búsqueda.

**Why this priority**: Un estado vacío explícito evita confusión y permite recuperar una
experiencia útil.

**Independent Test**: Aplicar una combinación sin coincidencias y verificar el mensaje vacío y
la posibilidad de limpiar o cambiar filtros.

**Acceptance Scenarios**:

1. **Given** una combinación de filtros sin resultados, **When** se aplica la búsqueda,
   **Then** se informa que no hay anuncios coincidentes y se ofrece cambiar o limpiar los filtros.
2. **Given** una página solicitada que supera el total de páginas disponibles, **When** se carga
   la búsqueda, **Then** el visitante recibe una página vacía informativa o es redirigido a la
   última página válida, sin errores ni resultados ajenos a los filtros.

### Edge Cases

- La selección de provincia depende del departamento; una provincia incompatible no puede
  producir resultados.
- Cambiar filtros o limpiar filtros reinicia la paginación a la primera página.
- Si un filtro no está seleccionado, no restringe los resultados.
- Si el catálogo público no tiene anuncios, se muestra un estado vacío y no un
  error.
- Los resultados y detalles públicos nunca incluyen anuncios privados o en borrador, incluso si
  alguien conoce su identificador.
- El visitante puede usar filtros y paginación desde móvil, tableta y escritorio sin
  desplazamiento horizontal en el flujo principal.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir a cualquier visitante explorar anuncios sin autenticación,
  registro ni pago.
- **FR-002**: El sistema MUST mostrar en `/anuncios` todos los anuncios con estado público,
  incluyendo demostraciones y publicaciones de anunciantes.
- **FR-003**: El sistema MUST excluir siempre de resultados y detalles públicos los borradores y
  demás anuncios privados, independientemente de los filtros o identificadores solicitados.
- **FR-004**: El listado MUST mostrar para cada anuncio su título, categoría, departamento y
  provincia.
- **FR-005**: El visitante MUST poder filtrar por departamento, provincia y una de las categorías
  Empleo, Inmuebles, Vehículos, Artículos, Servicios, Negocios u Otros.
- **FR-006**: El visitante MUST poder combinar filtros; cuando se combinan, cada resultado MUST
  coincidir con todos los filtros seleccionados.
- **FR-007**: El catálogo de provincias MUST limitarse a las pertenecientes al departamento
  seleccionado; cambiar el departamento MUST limpiar cualquier provincia incompatible.
  El selector incluye los 24 departamentos y Callao, con una selección de provincias basada
  en su población proyectada. Cuando la ciudad de referencia tiene un nombre distinto, aparece
  junto a la provincia. Seleccionarla aplica el filtro a toda esa provincia.
- **FR-008**: El visitante MUST poder aplicar y limpiar filtros, y el listado MUST reflejar el
  conjunto vigente.
- **FR-009**: Los resultados MUST paginarse con 20 anuncios por página como máximo y mostrar
  controles para avanzar y retroceder cuando corresponda.
- **FR-010**: La paginación MUST conservar los filtros activos y reiniciarse en la primera página
  cuando cambien o se limpien filtros.
- **FR-011**: El sistema MUST mostrar un estado vacío comprensible cuando no existan resultados,
  con una opción para limpiar o modificar los filtros.
- **FR-012**: El sistema MUST mantener todos los resultados de una búsqueda sujetos a los mismos
  criterios de visibilidad pública y filtros aplicados.
- **FR-013**: La experiencia de listado, filtros y paginación MUST ser responsive en móvil,
  tableta y escritorio, con controles etiquetados y operables por teclado.

### Key Entities

- **Anuncio público**: anuncio visible al visitante, con título, categoría, departamento y
  provincia, procedente del catálogo demo o de una cuenta.
- **Filtro de búsqueda**: combinación opcional de departamento, provincia y categoría aplicada
  al listado.
- **Página de resultados**: segmento del listado que conserva los filtros vigentes y la posición
  de navegación.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un visitante puede abrir el listado público y aplicar una combinación de filtros en
  menos de 1 minuto, sin crear cuenta ni realizar pago.
- **SC-002**: El 100% de los resultados de una búsqueda con filtros combinados coincide con cada
  filtro activo.
- **SC-003**: El 100% de los anuncios borrador o privados queda excluido de los listados y
  detalles públicos.
- **SC-004**: En el 100% de las búsquedas sin coincidencias se presenta un mensaje de estado
  vacío y una acción para modificar o limpiar filtros.
- **SC-005**: La paginación conserva los filtros activos en el 100% de las transiciones entre
  páginas.

## Assumptions

- En Release 1 los anuncios válidos creados por anunciantes se publican inmediatamente y comparten
  la búsqueda con los anuncios de demostración.
- El tamaño de página será de hasta 20 resultados; la ordenación predeterminada será de más
  recientes a más antiguos.
- Cada anuncio pertenece a una sola categoría y una sola ubicación de departamento y provincia.
- La búsqueda por texto libre, ordenación seleccionable, mapa y favoritos no forman parte de
  HU-03.
