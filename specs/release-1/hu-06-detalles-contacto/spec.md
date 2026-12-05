# Feature Specification: HU-06 Detalles y contacto de anuncios

**Release**: 1

**Created**: 2026-11-17

**Status**: Draft

**Input**: HU-06: Los visitantes podrán consultar los detalles de anuncios públicos y visualizar
los datos de contacto del anunciante.

**Mejora de Release 2:** [HU-06.1 — Contacto por WhatsApp, teléfono o correo](../../release-2/backlog/spec.md#hu-061--contacto-por-whatsapp-teléfono-o-correo).

## User Scenarios & Testing

### User Story 1 - Consultar detalle desde resultados (Priority: P1)

Como visitante, quiero abrir un anuncio desde los resultados de búsqueda y consultar su
información completa para decidir si me interesa.

**Why this priority**: El detalle amplía los datos resumidos del listado y permite evaluar el
anuncio sin requerir una cuenta.

**Independent Test**: Abrir el detalle de un anuncio público desde los resultados sin
iniciar sesión y comprobar que se muestra su información y el retorno a resultados.

**Acceptance Scenarios**:

1. **Given** un visitante en resultados públicos, **When** selecciona un anuncio, **Then** navega
   al detalle de ese anuncio y puede identificar el título, descripción, categoría y ubicación.
2. **Given** un visitante en el detalle de un anuncio público, **When** consulta la sección de
   contacto, **Then** ve los datos de contacto publicados por el anunciante.
3. **Given** un visitante que llega al detalle desde una búsqueda filtrada, **When** vuelve a los
   resultados, **Then** puede continuar su búsqueda conservando filtros y página cuando sea
   posible.

### User Story 2 - Restringir detalles a contenido público (Priority: P1)

Como visitante, quiero acceder únicamente a anuncios públicos para que la información privada o
en borrador de los anunciantes no se revele.

**Why this priority**: La separación entre contenido público y borradores es un límite esencial
de privacidad y autorización en Release 1.

**Independent Test**: Solicitar el detalle de un anuncio público y de un borrador
privado, comprobando que solo el público es visible, incluso si se conoce el identificador del
borrador.

**Acceptance Scenarios**:

1. **Given** un anuncio público, **When** el visitante abre su detalle, **Then**
   se muestra el contenido permitido sin pedir autenticación.
2. **Given** un anuncio en borrador o no público, **When** una persona solicita su detalle por
   identificador, **Then** no se revela su contenido ni datos de contacto y se muestra como no
   disponible.

### User Story 3 - Manejar anuncios inexistentes (Priority: P2)

Como visitante, quiero recibir una indicación clara cuando un anuncio solicitado no exista o no
esté disponible para regresar a la búsqueda.

**Why this priority**: Un manejo consistente evita confusión ante enlaces incompletos, antiguos o
inválidos.

**Independent Test**: Abrir un identificador inexistente y verificar el mensaje de no disponible
y la navegación de vuelta a resultados.

**Acceptance Scenarios**:

1. **Given** un identificador que no corresponde a un anuncio público, **When** el visitante
   abre la ruta de detalle, **Then** recibe una respuesta de anuncio no disponible y una opción
   para volver a `/anuncios`.

### Edge Cases

- Un borrador solicitado directamente no debe poder distinguirse de manera que revele su
  contenido; se presenta el mismo estado de no disponible que para un anuncio inexistente.
- Si faltase un dato de contacto opcional, la pantalla no muestra un campo vacío ni inventa
  información; presenta únicamente los medios disponibles.
- Si el detalle se abre directamente y no desde resultados, se ofrece navegación de retorno a la
  búsqueda pública.
- La carga, el error o la falta de disponibilidad no deben mostrar datos parciales privados.
- El detalle y las acciones de contacto deben ser utilizables en móvil, tableta y escritorio.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir a visitantes consultar sin autenticación el detalle de
  anuncios públicos, tanto demos como publicaciones de cuentas.
- **FR-002**: El detalle MUST mostrar título, descripción, categoría, departamento y provincia.
- **FR-003**: El detalle MUST mostrar los datos de contacto que el anunciante incluyó para el
  anuncio, incluyendo nombre de contacto y los medios disponibles (teléfono y/o correo).
- **FR-004**: El sistema MUST ofrecer acceso al detalle desde cada resultado seleccionable de la
  búsqueda pública.
- **FR-005**: El sistema MUST ofrecer una acción para volver a resultados públicos; al navegar
  desde una búsqueda, MUST conservar sus filtros y página cuando el contexto esté disponible.
- **FR-006**: El sistema MUST mostrar exclusivamente contenido permitido para anuncios públicos;
  MUST NOT exponer borradores, anuncios privados ni sus datos de contacto.
- **FR-007**: Una solicitud a un identificador inexistente, privado o en borrador MUST mostrar
  un estado de no disponible sin revelar cuál de esas condiciones aplica.
- **FR-008**: El estado no disponible MUST proporcionar una acción para regresar a `/anuncios`.
- **FR-009**: El detalle MUST representar únicamente campos con información disponible y no
  inventar ni inferir datos ausentes.
- **FR-010**: Los datos visibles MUST limitarse a la información del anuncio y el contacto
  proporcionado para publicación; no se mostrarán datos privados de la cuenta del anunciante.
- **FR-011**: La presentación del detalle MUST ser responsive y accesible por teclado, con
  contenido legible y acciones de contacto claramente identificadas.
- **FR-012**: La funcionalidad MUST NOT incluir mensajería interna, envío de mensajes ni
  intermediación de conversaciones dentro de la plataforma.

### Key Entities

- **Anuncio público**: anuncio visible al público con título, descripción, categoría, ubicación y
  estado de visibilidad pública, procedente del seed o de una cuenta.
- **Datos de contacto del anuncio**: nombre y medios de contacto que el anunciante decidió
  incluir en ese anuncio.
- **Contexto de búsqueda**: filtros y página desde los que el visitante abrió el detalle, cuando
  existe.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un visitante puede abrir un detalle desde los resultados y ver sus datos principales
  y contacto en menos de 1 minuto, sin registrarse.
- **SC-002**: El 100% de los anuncios públicos muestra en detalle título,
  descripción, categoría y ubicación.
- **SC-003**: El 100% de las solicitudes de detalle para borradores o anuncios privados evita
  exponer contenido y datos de contacto.
- **SC-004**: El 100% de los identificadores inexistentes o no públicos presenta un estado de no
  disponible y una ruta para volver a la búsqueda.
- **SC-005**: Ningún flujo de detalle ofrece ni envía mensajería interna.

## Assumptions

- Los anuncios públicos disponibles en HU-03, tanto demos como publicaciones de cuentas, son la
  fuente de los detalles públicos en Release 1.
- El detalle muestra la descripción completa y los datos de contacto incluidos en el anuncio.
- Teléfono y correo se presentan como medios de contacto directos; no existe intermediación de
  mensajes dentro de la plataforma.
- No se incluyen edición de anuncios, registro obligatorio, pagos,
  moderación ni vencimiento automático.
