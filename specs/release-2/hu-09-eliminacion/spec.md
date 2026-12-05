# Feature Specification: HU-09 Eliminación y retiro de anuncios

**Feature Branch**: `mejoras/hu-09-eliminacion`

**Created**: 2026-11-24

**Status**: Draft

**Input**: HU-09: Como anunciante, quiero eliminar o retirar mis anuncios cuando ya no necesite
promocionarlos. En el alcance actual se permite eliminar anuncios en borrador; el retiro de
anuncios publicados se contempla como una ampliación futura para Release 2.

## User Scenarios & Testing

### User Story 1 - Eliminar un borrador propio (Priority: P1)

Como anunciante autenticado, quiero eliminar uno de mis anuncios en borrador que ya no necesito,
para mantener mi listado propio actualizado y evitar conservar contenido descartado.

**Why this priority**: La eliminación de borradores propios resuelve la necesidad principal de
gestión sin alterar contenido que ya es visible para visitantes.

**Independent Test**: Iniciar sesión como propietario de un borrador, solicitar su eliminación,
confirmarla y comprobar que desaparece inmediatamente del listado propio, deja de estar disponible
y se muestra una confirmación de éxito.

**Acceptance Scenarios**:

1. **Dado** un anunciante autenticado con un anuncio propio en estado borrador, **Cuando** consulta
   las acciones disponibles en “Mis anuncios”, **Entonces** puede iniciar la eliminación de ese
   borrador.
2. **Dado** que el anunciante inicia la eliminación de un borrador propio, **Cuando** todavía no ha
   confirmado la acción, **Entonces** el sistema muestra una confirmación que identifica el anuncio,
   advierte que la eliminación es permanente y permite confirmar o cancelar.
3. **Dado** un borrador propio y una confirmación visible, **Cuando** el anunciante confirma la
   eliminación, **Entonces** se elimina ese anuncio, la lista de “Mis anuncios” se actualiza
   automáticamente y se muestra un mensaje claro de éxito.
4. **Dado** un borrador eliminado correctamente, **Cuando** su antiguo propietario intenta abrir su
   detalle privado o edición, **Entonces** el anuncio se presenta como no disponible y no se crea
   ningún registro sustituto.
5. **Dado** que el anuncio eliminado era el último elemento del listado propio, **Cuando** termina
   la operación, **Entonces** se muestra el estado vacío vigente de “Mis anuncios”.

---

### User Story 2 - Proteger anuncios ajenos y publicados (Priority: P1)

Como anunciante, quiero que nadie pueda eliminar anuncios que no le pertenecen y que los anuncios
publicados permanezcan fuera de este flujo, para proteger la propiedad y la disponibilidad del
contenido.

**Why this priority**: La autorización por propietario y estado es un límite de seguridad
obligatorio; una eliminación indebida causaría pérdida de información y afectaría la búsqueda
pública.

**Independent Test**: Intentar eliminar un borrador propio, un borrador ajeno, un anuncio
publicado propio, un anuncio publicado ajeno, un anuncio de demostración y un identificador
inexistente; comprobar que solo el borrador propio confirmado puede eliminarse.

**Acceptance Scenarios**:

1. **Dado** un borrador propiedad de otro anunciante, **Cuando** una persona intenta eliminarlo
   mediante un enlace o identificador conocido, **Entonces** la operación se rechaza, no se revela
   información del anuncio y el borrador permanece sin cambios.
2. **Dado** un anuncio publicado propio o ajeno, **Cuando** se presentan sus acciones o se intenta
   eliminarlo directamente, **Entonces** no se ofrece ni se ejecuta la eliminación y el anuncio
   continúa disponible según sus reglas de visibilidad actuales.
3. **Dado** un anuncio público de demostración, **Cuando** un anunciante intenta eliminarlo,
   **Entonces** se muestra como no disponible para esa operación y el anuncio permanece intacto.
4. **Dado** un borrador propio que pasa a estado publicado después de mostrar la confirmación,
   **Cuando** el anunciante confirma la eliminación, **Entonces** la operación se rechaza, se
   informa que el anuncio ya no puede eliminarse y no se pierde información.
5. **Dado** una sesión ausente o expirada, **Cuando** una persona intenta iniciar o confirmar una
   eliminación, **Entonces** debe autenticarse nuevamente y no se muestran datos privados ni se
   elimina el anuncio.

---

### User Story 3 - Cancelar o recuperarse de una eliminación fallida (Priority: P2)

Como anunciante, quiero poder cancelar la eliminación y recibir información comprensible cuando no
pueda completarse, para evitar pérdidas accidentales y saber qué ocurrió.

**Why this priority**: La confirmación y los errores accionables reducen eliminaciones involuntarias
y evitan que una falla parezca una operación exitosa.

**Independent Test**: Abrir la confirmación y cancelarla; luego simular una falla al confirmar y
comprobar que el anuncio sigue en el listado, que no aparece un mensaje de éxito y que se ofrece una
explicación clara.

**Acceptance Scenarios**:

1. **Dado** una confirmación de eliminación abierta, **Cuando** el anunciante cancela, **Entonces**
   se cierra la confirmación, el anuncio permanece sin cambios y el listado conserva el elemento.
2. **Dado** un borrador propio cuya eliminación fue confirmada, **Cuando** ocurre una falla antes
   de completar la operación, **Entonces** el anuncio permanece íntegro, se muestra un mensaje de
   error y no se presenta una confirmación falsa.
3. **Dado** un borrador que ya fue eliminado por otra acción, **Cuando** el anunciante confirma una
   eliminación pendiente, **Entonces** se informa que el anuncio ya no está disponible y el listado
   se actualiza para reflejar su ausencia.
4. **Dado** una eliminación fallida por una causa recuperable, **Cuando** el anunciante vuelve a
   intentarlo después de revisar el estado actual, **Entonces** puede completar la operación si el
   anuncio todavía es propio y permanece en borrador.

### Edge Cases

- Si se confirma dos veces la misma eliminación, como por una activación repetida, solo puede
  eliminarse un anuncio una vez y la segunda acción no debe producir una confirmación falsa.
- Si el anuncio cambia de propietario, estado o deja de existir entre la apertura de la
  confirmación y la acción final, se vuelve a comprobar su elegibilidad y no se elimina contenido
  que ya no cumpla las reglas.
- Si se elimina el único elemento de la última página del listado, se muestra una página válida o
  el estado vacío, sin dejar al anunciante en una vista inconsistente.
- Si el borrador está abierto simultáneamente en edición, eliminarlo impide cualquier guardado
  posterior y el formulario de edición debe informar que el anuncio ya no está disponible.
- Si la sesión expira mientras la confirmación está abierta, confirmar no elimina el anuncio y
  requiere autenticación.
- Una solicitud alterada para cambiar el propietario, el estado o el identificador objetivo no
  concede permiso ni permite eliminar un anuncio distinto.
- Un error durante la eliminación no puede retirar parcialmente el anuncio ni afectar otros
  anuncios del propietario.
- La eliminación de un borrador no cambia los resultados públicos porque un borrador nunca debe
  aparecer en búsqueda o detalle público.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir iniciar una eliminación únicamente a un anunciante con
  sesión válida.
- **FR-002**: El sistema MUST mostrar la acción de eliminar únicamente para anuncios propios en
  estado borrador.
- **FR-003**: El sistema MUST solicitar confirmación explícita antes de ejecutar cualquier
  eliminación.
- **FR-004**: La confirmación MUST identificar de forma comprensible el anuncio seleccionado,
  advertir que la acción es permanente y ofrecer acciones diferenciadas para confirmar o cancelar.
- **FR-005**: Cancelar la confirmación MUST cerrar el flujo sin modificar el anuncio ni el listado.
- **FR-006**: Al confirmar, el sistema MUST comprobar nuevamente que el anuncio existe, pertenece
  al anunciante autenticado y continúa en estado borrador antes de eliminarlo.
- **FR-007**: Una confirmación válida MUST eliminar únicamente el borrador seleccionado y MUST NOT
  crear un anuncio sustituto ni modificar otros registros.
- **FR-008**: Después de una eliminación exitosa, “Mis anuncios” MUST actualizarse automáticamente
  sin exigir una recarga manual y MUST conservar un estado de paginación o vacío válido.
- **FR-009**: Una eliminación exitosa MUST mostrar un mensaje claro que confirme el resultado.
- **FR-010**: Una eliminación rechazada o fallida MUST mostrar un mensaje de error comprensible,
  MUST NOT mostrar éxito y MUST conservar el anuncio cuando la operación no se haya completado.
- **FR-011**: Un intento de eliminar un anuncio ajeno, inexistente o de demostración MUST recibir
  una respuesta uniforme de no disponible, sin revelar contenido, propietario ni existencia.
- **FR-012**: El sistema MUST NOT mostrar ni ejecutar la acción de eliminar para anuncios
  publicados, propios o ajenos, dentro del alcance actual.
- **FR-013**: Si el anuncio cambia de estado, propietario o disponibilidad antes de la
  confirmación final, el sistema MUST rechazar la eliminación sin producir cambios parciales.
- **FR-014**: Un borrador eliminado MUST dejar de estar disponible en el listado, detalle y
  edición privados; cualquier acceso posterior MUST tratarlo como no disponible.
- **FR-015**: La eliminación MUST afectar de forma atómica a un solo anuncio: o se completa
  íntegramente o el anuncio conserva su estado anterior.
- **FR-016**: La funcionalidad MUST conservar sin regresiones la autenticación, creación, edición,
  listado privado, búsqueda pública y detalle existentes.
- **FR-017**: Las acciones, la confirmación y los mensajes MUST ser utilizables con teclado, tener
  etiquetas comprensibles y adaptarse a móvil, tableta y escritorio sin desbordamiento horizontal.
- **FR-018**: HU-09 MUST NOT introducir retiro, despublicación ni eliminación de anuncios
  publicados; esas capacidades requieren una especificación y aprobación separadas para Release 2.
- **FR-019**: HU-09 MUST mantener disponibles en búsqueda y detalle todos los anuncios publicados
  existentes, sin cambiar su estado ni sus reglas de visibilidad.

### Business Rules

- **BR-001 — Propiedad**: Solo el anunciante autenticado identificado como propietario puede
  eliminar un anuncio.
- **BR-002 — Estado eliminable**: Únicamente un anuncio en estado borrador puede eliminarse en
  HU-09; el estado debe comprobarse nuevamente al confirmar.
- **BR-003 — Confirmación obligatoria**: Ninguna acción inicial, accidental o de navegación puede
  eliminar el anuncio sin una confirmación explícita del propietario.
- **BR-004 — Eliminación permanente**: Una eliminación completada retira definitivamente el
  borrador del área privada y no ofrece restauración dentro de este alcance.
- **BR-005 — Atomicidad**: La eliminación se completa para un único anuncio o no produce ningún
  cambio.
- **BR-006 — Confidencialidad**: Un intento no autorizado no revela si un anuncio ajeno existe ni
  muestra sus datos.
- **BR-007 — Publicaciones estables**: Los anuncios publicados y los anuncios de demostración no
  pueden eliminarse ni cambiar de estado mediante HU-09.
- **BR-008 — Retiro futuro**: En Release 2, retirar un anuncio publicado deberá ser una operación
  diferente de eliminar un borrador, con reglas explícitas para dejar de mostrarlo públicamente
  sin asumir su eliminación permanente.
- **BR-009 — Compatibilidad**: Eliminar un borrador no publica, edita ni altera otros anuncios y no
  modifica las reglas existentes de creación, edición, búsqueda o detalle.

### Release 2 Future Scope

El retiro de anuncios publicados queda documentado como evolución prevista, no como requisito
implementable de HU-09 en el alcance actual. Una especificación de Release 2 deberá definir al
menos el estado posterior al retiro, su visibilidad pública, la posibilidad de reactivación, la
conservación de información e historial, y las reglas de concurrencia. Hasta que esa especificación
sea aprobada, un anuncio publicado permanece visible y no ofrece acciones de eliminar, retirar o
despublicar.

### Key Entities

- **Anuncio**: Contenido propiedad de un anunciante; su propietario y estado determinan si puede
  eliminarse. En HU-09 solo es eliminable cuando está en borrador.
- **Anunciante**: Cuenta autenticada cuya identidad permite comprobar la propiedad antes de
  mostrar y ejecutar la eliminación.
- **Confirmación de eliminación**: Decisión explícita asociada al anuncio seleccionado que permite
  confirmar o cancelar una acción permanente.
- **Listado de anuncios propios**: Vista privada que debe reflejar inmediatamente la ausencia del
  borrador eliminado y mantener un estado de paginación o vacío coherente.
- **Retiro futuro**: Concepto reservado para anuncios publicados en Release 2; no equivale a la
  eliminación permanente de un borrador.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un anunciante puede identificar, confirmar y completar la eliminación de un borrador
  propio en menos de 1 minuto.
- **SC-002**: El 100% de las eliminaciones válidas y confirmadas retira exactamente un borrador y
  actualiza “Mis anuncios” sin recarga manual.
- **SC-003**: El 100% de los intentos de eliminar anuncios ajenos, inexistentes, de demostración o
  publicados termina sin eliminar ni modificar información.
- **SC-004**: El 100% de las cancelaciones y eliminaciones fallidas conserva íntegramente el
  anuncio y evita mensajes de éxito falsos.
- **SC-005**: El 100% de las operaciones completadas o rechazadas presenta un mensaje comprensible
  de éxito, error o no disponibilidad según corresponda.
- **SC-006**: El flujo de confirmación puede completarse o cancelarse con teclado y sin
  desbordamiento horizontal en móvil, tableta y escritorio.
- **SC-007**: El 100% de los escenarios de aceptación vigentes de creación, edición, búsqueda y
  detalle continúa produciendo los mismos resultados después de incorporar HU-09.

## Assumptions

- Se reutilizan la autenticación, la propiedad de anuncios y el listado privado de “Mis anuncios”
  definidos en HU-01 y HU-02.
- “Eliminar” significa una acción permanente sobre un borrador; HU-09 no incluye papelera,
  restauración ni archivo.
- La confirmación muestra al menos el título actual del anuncio para ayudar al propietario a
  reconocer qué contenido eliminará.
- Los anuncios públicos de demostración no tienen propietario anunciante y nunca ofrecen acciones
  de gestión privada.
- HU-08 continúa siendo el único flujo de edición y solo admite borradores propios; eliminar un
  borrador abierto en edición hace que cualquier guardado posterior se trate como no disponible.
- La constitución v1.0 establece creación inicial en borrador, mientras HU-02 implementada publica
  inmediatamente. HU-09 no resuelve esa diferencia: opera únicamente sobre borradores
  preexistentes, datos de prueba o borradores creados por una capacidad futura aprobada.
- El retiro de anuncios publicados, incluida su posible reactivación o conservación histórica,
  pertenece a Release 2 y requiere especificación, planificación y criterios de aceptación propios.
- No se incluyen eliminación masiva, retiro automático, vencimiento, moderación, pagos ni
  eliminación de cuentas.
