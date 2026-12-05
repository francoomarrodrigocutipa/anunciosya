# Feature Specification: HU-08 Edición de anuncios

**Feature Branch**: `mejoras/hu-08-edicion`

**Created**: 2026-11-24

**Status**: Draft

**Input**: HU-08: Como anunciante, quiero editar mis anuncios para corregir o actualizar su
información.

## User Scenarios & Testing

### User Story 1 - Editar un anuncio propio en borrador (Priority: P1)

Como anunciante autenticado, quiero abrir uno de mis anuncios en borrador y modificar su
información para corregir errores o mantenerla actualizada.

**Why this priority**: Corregir la información antes de publicar evita datos equivocados y permite
que el anunciante mantenga control sobre el contenido que le pertenece.

**Independent Test**: Iniciar sesión como propietario de un borrador, cambiar uno o más campos,
guardar y comprobar que los nuevos valores aparecen en el listado y detalle propios, mientras el
anuncio conserva el estado borrador.

**Acceptance Scenarios**:

1. **Dado** un anunciante autenticado con un anuncio propio en estado borrador, **Cuando** abre la
   opción de edición, **Entonces** ve el formulario con título, descripción, categoría, ubicación
   y datos de contacto actuales.
2. **Dado** el formulario de edición de un borrador propio, **Cuando** el anunciante modifica datos
   válidos y guarda, **Entonces** se actualiza el mismo anuncio, conserva su propietario y
   permanece en estado borrador.
3. **Dado** una edición guardada correctamente, **Cuando** el anunciante vuelve a su listado,
   **Entonces** ve los datos actualizados y un mensaje claro de confirmación.
4. **Dado** un formulario de edición abierto, **Cuando** el anunciante cancela, **Entonces** vuelve
   a sus anuncios sin guardar cambios.

---

### User Story 2 - Proteger anuncios ajenos y públicos (Priority: P1)

Como anunciante, quiero que solamente yo pueda editar mis borradores y que los anuncios públicos
no sean modificables desde este flujo, para proteger la propiedad y el estado del contenido.

**Why this priority**: La autorización por propietario y estado evita alteraciones indebidas,
filtraciones de información y cambios que el alcance actual no permite.

**Independent Test**: Intentar editar un borrador propio, un borrador ajeno, un anuncio público y
un identificador inexistente; comprobar que solo el borrador propio permite editar y que los demás
casos no modifican información.

**Acceptance Scenarios**:

1. **Dado** un borrador propiedad de otro anunciante, **Cuando** una persona intenta acceder a su
   edición mediante un enlace o identificador conocido, **Entonces** no puede consultar ni
   modificar su contenido y recibe una respuesta de anuncio no disponible.
2. **Dado** un anuncio público propio o ajeno, **Cuando** se intenta abrir o guardar desde el flujo
   de edición, **Entonces** la operación se rechaza y el anuncio permanece sin cambios.
3. **Dado** un anuncio público propio mostrado en el listado del anunciante, **Cuando** se
   presentan sus acciones disponibles, **Entonces** no se ofrece la acción de editar.
4. **Dado** un borrador que pasa a estado público después de abrir el formulario, **Cuando** el
   anunciante intenta guardar, **Entonces** se rechaza la edición, se informa que ya no es editable
   y no se aplica ningún cambio.
5. **Dado** una sesión ausente o expirada, **Cuando** se intenta acceder a la edición, **Entonces**
   se solicita iniciar sesión sin mostrar los datos del anuncio.

---

### User Story 3 - Corregir errores de edición (Priority: P2)

Como anunciante, quiero recibir mensajes comprensibles cuando los cambios no sean válidos o no
puedan guardarse, para corregirlos sin perder el trabajo realizado.

**Why this priority**: La retroalimentación por campo reduce errores y evita que una falla parezca
un guardado exitoso.

**Independent Test**: Enviar valores inválidos y simular una falla de guardado; comprobar que se
identifican los campos afectados, se conservan los valores ingresados y no se modifica el anuncio.

**Acceptance Scenarios**:

1. **Dado** un formulario con uno o más valores inválidos, **Cuando** el anunciante intenta
   guardar, **Entonces** no se actualiza el anuncio y cada campo afectado muestra una explicación
   accionable.
2. **Dado** un cambio de departamento, **Cuando** la provincia seleccionada ya no pertenece al
   nuevo departamento, **Entonces** la provincia se limpia y debe elegirse una opción compatible.
3. **Dado** un formulario válido, **Cuando** ocurre una falla al guardar, **Entonces** se muestra
   un mensaje de error, se conservan los cambios ingresados y no se presenta una confirmación
   falsa.
4. **Dado** que el anuncio fue modificado por otro proceso después de abrir el formulario,
   **Cuando** se intenta guardar una versión desactualizada, **Entonces** no se sobrescriben
   silenciosamente los cambios más recientes y se solicita recargar la información.

### Edge Cases

- Si el anuncio deja de existir entre la carga y el guardado, se muestra como no disponible y no
  se crea un anuncio nuevo como sustituto.
- Si título, descripción o nombre de contacto contienen únicamente espacios, se consideran
  vacíos.
- Si teléfono y correo quedan vacíos al mismo tiempo, el guardado se rechaza y se solicita al
  menos un medio de contacto.
- Si se introduce una categoría o ubicación que ya no pertenece a los catálogos vigentes, se
  rechaza el guardado y se indica qué campo debe corregirse.
- Si solo cambia el formato permitido de un dato, como espacios del teléfono, se aplican las
  mismas reglas de normalización usadas durante la creación.
- Si una persona altera propietario, estado, procedencia o identificador en la solicitud, esos
  valores no se aceptan ni modifican el anuncio.
- Un anuncio de demostración no es editable porque no pertenece a una cuenta anunciante.
- Los errores de autorización no deben confirmar si un anuncio ajeno existe.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir iniciar la edición únicamente a un anunciante con sesión
  válida.
- **FR-002**: El sistema MUST permitir editar únicamente anuncios que pertenezcan al anunciante
  autenticado y estén en estado borrador, comprobando propiedad y estado tanto al cargar como al
  guardar.
- **FR-003**: El formulario MUST mostrar inicialmente los valores actuales del anuncio y ofrecer
  acciones claras para guardar o cancelar.
- **FR-004**: El anunciante MUST poder modificar título, descripción, categoría, departamento,
  provincia, nombre de contacto, teléfono y correo de contacto.
- **FR-005**: El formulario de edición MUST aplicar las mismas reglas de obligatoriedad,
  normalización, longitudes, formatos, categorías y ubicación compatible definidas para la
  creación de anuncios.
- **FR-006**: El título MUST contener entre 5 y 120 caracteres y la descripción entre 20 y 5.000
  caracteres después de eliminar espacios al inicio y al final.
- **FR-007**: El nombre de contacto MUST ser obligatorio y el anuncio MUST conservar al menos un
  teléfono de 7 a 20 dígitos o un correo con formato válido.
- **FR-008**: La provincia MUST pertenecer al departamento seleccionado; cambiar el departamento
  MUST limpiar una provincia que deje de ser compatible.
- **FR-009**: Un guardado válido MUST actualizar el anuncio existente sin crear otro registro y
  MUST conservar sin cambios su identificador, propietario, procedencia y estado borrador.
- **FR-010**: El sistema MUST NOT permitir modificar propietario, procedencia, estado, fecha de
  creación o identificador mediante el flujo de edición.
- **FR-011**: El sistema MUST NOT permitir editar anuncios públicos y MUST NOT mostrar una acción
  de edición para ellos.
- **FR-012**: Un intento de acceder a un anuncio ajeno o inexistente MUST mostrar una respuesta
  uniforme de no disponible, sin revelar contenido ni existencia.
- **FR-013**: Si el anuncio cambia de estado, se elimina o recibe una actualización posterior a la
  carga del formulario, el sistema MUST rechazar un guardado desactualizado sin aplicar cambios
  parciales.
- **FR-014**: Un guardado exitoso MUST mostrar una confirmación comprensible y permitir al
  anunciante comprobar inmediatamente la información actualizada en su listado propio.
- **FR-015**: Un error de validación MUST identificar los campos afectados, conservar los demás
  valores ingresados y permitir corregir y reenviar el formulario.
- **FR-016**: Una falla inesperada MUST mostrar un mensaje de error accionable, MUST NOT mostrar
  éxito y MUST dejar el anuncio con todos sus valores anteriores.
- **FR-017**: Cancelar la edición MUST abandonar el formulario sin persistir ninguno de los cambios
  introducidos.
- **FR-018**: La edición MUST conservar el comportamiento existente de autenticación, listado
  propio, creación, búsqueda pública y detalle; editar un borrador MUST NOT publicarlo ni hacerlo
  visible para visitantes.
- **FR-019**: El formulario y sus mensajes MUST ser utilizables con teclado y adaptarse a móvil,
  tableta y escritorio sin desbordamiento horizontal.

### Business Rules

- **BR-001 — Propiedad**: Solo el anunciante identificado como propietario puede editar el anuncio.
- **BR-002 — Estado editable**: Únicamente el estado borrador es editable en HU-08. El estado debe
  comprobarse nuevamente al guardar.
- **BR-003 — Estado estable**: Editar nunca publica, despublica ni cambia el estado del anuncio.
- **BR-004 — Campos controlados**: Solo pueden cambiar los campos de contenido, ubicación y
  contacto enumerados en FR-004.
- **BR-005 — Validación única**: Creación y edición comparten las mismas reglas para evitar que un
  anuncio inválido sea aceptado por uno de los dos flujos.
- **BR-006 — Actualización atómica**: O se guardan juntos todos los cambios válidos o no se guarda
  ninguno.
- **BR-007 — Confidencialidad**: Un acceso no autorizado no revela datos ni confirma la existencia
  de un anuncio ajeno.
- **BR-008 — Compatibilidad**: Los anuncios públicos existentes continúan disponibles para
  búsqueda y detalle, pero permanecen fuera del flujo de edición hasta una historia posterior.

### Key Entities

- **Anuncio**: Contenido sujeto a edición; conserva identificador, propietario, procedencia y
  estado, y permite cambiar sus datos descriptivos, categoría, ubicación y contacto.
- **Anunciante**: Cuenta autenticada cuya identidad determina si puede editar un anuncio.
- **Ubicación**: Departamento y provincia vigentes con una relación de pertenencia obligatoria.
- **Versión de edición**: Referencia al estado del anuncio cargado que permite detectar si cambió
  antes de guardar y evitar sobrescrituras silenciosas.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un anunciante puede abrir, modificar y guardar correctamente un borrador propio en
  menos de 3 minutos.
- **SC-002**: El 100% de las ediciones válidas conserva identificador, propietario, procedencia y
  estado borrador, mostrando los nuevos datos inmediatamente en el listado propio.
- **SC-003**: El 100% de los intentos de editar anuncios ajenos, inexistentes o públicos termina
  sin modificar información.
- **SC-004**: El 100% de los envíos inválidos identifica al menos cada campo que impide guardar y
  permite corregirlo sin volver a completar los campos válidos.
- **SC-005**: El 100% de las fallas de guardado evita confirmaciones falsas y conserva la versión
  previa completa del anuncio.
- **SC-006**: El flujo principal de edición puede completarse con teclado y sin desbordamiento
  horizontal en las vistas objetivo de móvil, tableta y escritorio.

## Assumptions

- Se reutilizan la autenticación, el listado de anuncios propios y los catálogos existentes.
- La edición se inicia desde el listado propio y, al guardarse correctamente, retorna a ese listado
  con un mensaje de éxito.
- HU-08 no incluye edición de anuncios públicos, publicación de borradores, eliminación, historial
  visible de cambios, moderación, pagos ni vencimiento automático.
- Los anuncios públicos de demostración no tienen propietario anunciante y nunca ofrecen edición.
- La constitución v1.0 establece que los anuncios nuevos son borradores, mientras la especificación
  implementada de HU-02 establece publicación inmediata. HU-08 no modifica ninguna de esas reglas:
  solo opera sobre registros que ya estén en estado borrador. Antes de planificar un flujo que
  permita crear nuevos borradores, esta diferencia de gobernanza debe resolverse mediante una
  enmienda o decisión de alcance separada.
- Con la publicación inmediata actualmente documentada en HU-02, esta historia requiere borradores
  preexistentes, datos de prueba o una futura capacidad explícita que los genere para poder
  utilizarse de extremo a extremo.
