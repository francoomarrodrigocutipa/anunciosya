# Feature Specification: HU-02 Creación de anuncios

**Release**: 1

**Created**: 2026-11-17

**Status**: Implemented

**Input**: HU-02: El anunciante autenticado podrá publicar anuncios generales inmediatamente y
consultar el listado asociado a su cuenta.

**Mejora de Release 2:** [HU-02.1 — Creación por pantallas y guardado manual del anuncio](../../release-2/backlog/spec.md#hu-021--creación-por-pantallas-y-guardado-manual-del-anuncio).

## User Scenarios & Testing

### User Story 1 - Publicar un anuncio (Priority: P1)

Como anunciante autenticado, quiero crear un anuncio general con sus datos principales para
publicarlo inmediatamente en el portal.

**Why this priority**: La publicación del anuncio es el objetivo central de HU-02 y genera
contenido que la comunidad puede consultar.

**Independent Test**: Con una cuenta autenticada, completar los campos obligatorios y publicar un
anuncio; verificar que aparece tanto en el listado propio como en el portal público.

**Acceptance Scenarios**:

1. **Given** un anunciante autenticado en el formulario de creación, **When** completa título,
   descripción, categoría, departamento, provincia y datos de contacto válidos y guarda,
   **Then** se crea un anuncio público asociado a ese anunciante.
2. **Given** un anuncio publicado, **When** el anunciante consulta sus anuncios,
   **Then** el anuncio aparece en su listado propio con la categoría, ubicación y estado.
3. **Given** un anuncio publicado, **When** un visitante explora los anuncios,
   **Then** el anuncio aparece en los resultados y su detalle público es accesible.
4. **Given** datos obligatorios ausentes o inválidos, **When** se intenta guardar el anuncio,
   **Then** no se crea el anuncio y se identifican los campos que requieren corrección.

### User Story 2 - Consultar mis anuncios (Priority: P1)

Como anunciante autenticado, quiero consultar un listado privado de mis anuncios para revisar lo
que he creado y su estado.

**Why this priority**: El anunciante necesita confirmar que sus anuncios se publicaron y
distinguirlos del resto del contenido público.

**Independent Test**: Crear anuncios con la cuenta A, consultar su listado y comprobar que solo
contiene los anuncios propiedad de A y sus estados.

**Acceptance Scenarios**:

1. **Given** un anunciante autenticado con anuncios propios, **When** abre `/anunciante/anuncios`,
   **Then** ve sus anuncios con título, categoría, ubicación y estado.
2. **Given** dos anunciantes con anuncios distintos, **When** cada uno consulta su listado,
   **Then** cada persona ve únicamente los anuncios de su propiedad.
3. **Given** una persona sin sesión, **When** intenta acceder al listado privado, **Then** el
   acceso se deniega y se solicita iniciar sesión.

### Edge Cases

- Si la provincia seleccionada no pertenece al departamento elegido, el sistema rechaza el envío
  e indica que debe corregirse la ubicación.
- Si los datos contienen solo espacios, se consideran vacíos.
- Si un campo excede su longitud máxima, se impide guardar y se informa el límite aplicable.
- Si falla el guardado, el sistema informa que el anuncio no fue creado y evita mostrar una
  confirmación falsa.
- Una persona que altere un identificador no obtiene acceso a anuncios ajenos.
- El listado sin anuncios muestra un estado vacío e indica que todavía no hay anuncios creados.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir iniciar la creación de anuncios solo a anunciantes
  autenticados.
- **FR-002**: El formulario MUST ofrecer las categorías Empleo, Inmuebles, Vehículos, Artículos,
  Servicios, Negocios y Otros; cada anuncio MUST tener exactamente una categoría.
- **FR-003**: El sistema MUST requerir título, descripción, categoría, departamento, provincia y
  al menos un dato de contacto.
- **FR-004**: El título MUST tener entre 5 y 120 caracteres después de eliminar espacios al inicio
  y al final.
- **FR-005**: La descripción MUST tener entre 20 y 5.000 caracteres después de eliminar espacios
  al inicio y al final.
- **FR-006**: El sistema MUST permitir indicar nombre de contacto y al menos uno de estos medios:
  teléfono o correo electrónico. El teléfono MUST contener entre 7 y 20 dígitos, permitiendo
  espacios, paréntesis, guiones y un prefijo internacional; el correo MUST tener formato válido.
- **FR-007**: El departamento y la provincia MUST seleccionarse de ubicaciones admitidas, y la
  provincia MUST corresponder al departamento seleccionado.
- **FR-008**: El sistema MUST validar todos los campos al guardar y explicar los errores junto a
  los campos correspondientes; un envío inválido MUST NOT crear un anuncio.
- **FR-009**: Al guardar satisfactoriamente, el sistema MUST crear el anuncio en estado público,
  asociado al anunciante autenticado, y mostrarlo inmediatamente en el portal.
- **FR-010**: El sistema MUST mostrar `/anunciante/anuncios` como listado privado con título,
  categoría, departamento, provincia y estado de cada anuncio propio.
- **FR-011**: El sistema MUST incluir en la exploración pública los anuncios con estado público,
  independientemente de si proceden del seed o de un anunciante.
- **FR-012**: El sistema MUST autorizar cada lectura privada mediante identidad y propiedad;
  usuarios no autenticados y otros anunciantes MUST NOT acceder al anuncio.
- **FR-013**: El sistema MUST presentar el formulario y el listado utilizables en móvil, tableta y
  escritorio, con etiquetas accesibles y navegación por teclado.

### Key Entities

- **Anuncio**: contenido creado por un anunciante; incluye título, descripción, categoría,
  departamento, provincia, datos de contacto y estado.
- **Anunciante**: propietario autenticado del anuncio; solo puede acceder a sus propios anuncios.
- **Ubicación**: departamento y provincia válidos, con relación de pertenencia entre ambos.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un anunciante puede completar y guardar un anuncio válido en menos de 5 minutos.
- **SC-002**: El 100% de los anuncios válidos creados en Release 1 queda visible públicamente de
  forma inmediata.
- **SC-003**: El 100% de las consultas privadas de anuncios impide el acceso a personas no
  autenticadas y a anunciantes que no son propietarios.
- **SC-004**: El 100% de los intentos de guardar datos inválidos informa los campos que deben
  corregirse y no crea anuncios.
- **SC-005**: El anunciante puede encontrar cada uno de sus anuncios en su listado privado tras
  guardarlo satisfactoriamente.

## Assumptions

- HU-01 proporciona la cuenta e identidad autenticada del anunciante.
- Los límites de longitud definidos aquí son reglas de producto para esta historia y podrán
  cambiar únicamente mediante una actualización aprobada de la especificación.
- El catálogo admitido de departamentos y provincias se define para el ámbito regional del
  producto; la provincia depende de un departamento.
- El nombre de contacto es obligatorio y basta con proporcionar teléfono o correo, sin exigir
  ambos.
- La creación no incluye edición, eliminación, pagos, moderación ni vencimiento automático. Los
  pagos y la moderación quedan para Release 2.
