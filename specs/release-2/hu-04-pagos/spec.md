# Feature Specification: HU-04 Pago simulado y publicación de anuncios

**Feature Branch**: `mejoras/hu-04-pagos`

**Created**: 2026-11-27

**Status**: Draft

**Input**: HU-04: Como anunciante, quiero simular el pago de S/ 5 para activar la publicación de mi
anuncio.

**Flujo actual:** [HU-04.1 — Enviar el comprobante de pago](comprobantes/spec.md), con QR ficticio.
La aprobación queda en [HU-11](../hu-11-validacion-pagos/spec.md). El resto de este documento
describe la simulación histórica, conservada para pruebas de regresión.

## User Scenarios & Testing

### User Story 1 - Crear un anuncio como borrador (Priority: P1)

Como anunciante autenticado, quiero que un anuncio nuevo se guarde inicialmente como borrador para
revisarlo y decidir cuándo iniciar su activación.

**Why this priority**: El borrador es la condición previa del pago simulado y evita que un anuncio
se haga público antes de que su propietario confirme expresamente la activación.

**Independent Test**: Crear un anuncio válido con una cuenta autenticada y comprobar que aparece en
“Mis anuncios” como borrador, puede gestionarse mediante los flujos privados existentes y no
aparece en búsqueda ni detalle público.

**Acceptance Scenarios**:

1. **Dado** un anunciante autenticado con datos válidos para un anuncio, **Cuando** guarda el
   anuncio, **Entonces** se crea asociado a su cuenta en estado borrador y se muestra en su listado
   privado.
2. **Dado** un anuncio recién creado como borrador, **Cuando** un visitante consulta la búsqueda o
   intenta abrir su detalle mediante el identificador, **Entonces** el anuncio y sus datos de
   contacto no son visibles públicamente.
3. **Dado** un formulario de creación con datos inválidos, **Cuando** el anunciante intenta
   guardarlo, **Entonces** no se crea el borrador y se identifican los campos que debe corregir.
4. **Dado** un anuncio que ya era público antes de habilitar HU-04, **Cuando** entra en vigor el
   nuevo flujo, **Entonces** conserva su estado y visibilidad sin exigir un pago retroactivo.

---

### User Story 2 - Confirmar el pago simulado y publicar (Priority: P1)

Como propietario de un borrador, quiero confirmar una simulación claramente identificada por
S/ 5 para activar su publicación sin realizar una transacción bancaria real.

**Why this priority**: La confirmación explícita vincula la decisión del propietario con la
publicación y constituye el resultado principal de HU-04.

**Independent Test**: Iniciar la activación de un borrador propio, comprobar la advertencia de
demostración y el importe fijo, confirmar, y verificar que se registra una sola operación simulada,
el anuncio pasa a público y aparece en la búsqueda.

**Acceptance Scenarios**:

1. **Dado** un borrador propio elegible, **Cuando** el anunciante inicia la activación, **Entonces**
   ve el título del anuncio, el importe fijo de S/ 5.00, una indicación destacada de que es una
   demostración sin cobro real y acciones diferenciadas para confirmar o cancelar.
2. **Dado** el resumen de pago simulado de un borrador propio, **Cuando** el anunciante confirma,
   **Entonces** se registra una operación simulada confirmada asociada al anuncio por S/ 5.00 y se
   registra el momento de inicio de la publicación.
3. **Dado** una confirmación simulada válida, **Cuando** la operación se completa correctamente,
   **Entonces** el anuncio cambia de borrador a público, la vista privada refleja el nuevo estado y
   se muestra un mensaje claro de éxito.
4. **Dado** un anuncio publicado mediante el pago simulado, **Cuando** un visitante realiza una
   búsqueda que coincide con su ubicación y categoría, **Entonces** el anuncio aparece en los
   resultados y su detalle público puede consultarse.
5. **Dado** una operación simulada confirmada, **Cuando** se revisa su información registrada,
   **Entonces** se puede relacionar inequívocamente con el anuncio y su propietario sin contener
   datos bancarios, instrumentos de pago ni un comprobante real.

---

### User Story 3 - Cancelar o recuperar la simulación (Priority: P1)

Como propietario de un borrador, quiero cancelar la simulación o recibir un error comprensible si
no puede completarse, para conservar el anuncio privado y decidir si vuelvo a intentarlo.

**Why this priority**: Una cancelación o falla nunca debe publicar accidentalmente el anuncio ni
crear la apariencia de un cobro exitoso.

**Independent Test**: Iniciar la simulación de un borrador propio, cancelarla y luego simular una
falla de confirmación; comprobar en ambos casos que el anuncio continúa como borrador, no existe
una operación confirmada y se puede volver a iniciar el flujo.

**Acceptance Scenarios**:

1. **Dado** el resumen de pago simulado, **Cuando** el anunciante cancela explícitamente,
   **Entonces** se registra el resultado cancelado, el anuncio permanece como borrador y no aparece
   en las búsquedas públicas.
2. **Dado** una simulación cancelada, **Cuando** el propietario vuelve a consultar el borrador,
   **Entonces** puede iniciar una nueva simulación por el mismo importe.
3. **Dado** una confirmación de pago simulado, **Cuando** ocurre una falla antes de completar la
   activación, **Entonces** se informa el error sin mostrar éxito, el anuncio permanece como
   borrador y no se registra una operación confirmada.
4. **Dado** un flujo de simulación abierto, **Cuando** el anunciante abandona la vista sin confirmar,
   **Entonces** el anuncio no cambia de estado ni se considera pagado.

---

### User Story 4 - Proteger propiedad y evitar pagos duplicados (Priority: P1)

Como anunciante, quiero que solo yo pueda activar mis borradores y que una misma publicación no
pueda pagarse dos veces, para proteger mi contenido y mantener un registro coherente.

**Why this priority**: La autorización por propietario y la unicidad de la activación son límites
de seguridad y consistencia imprescindibles para el flujo.

**Independent Test**: Intentar activar un borrador propio, uno ajeno, un identificador inexistente
y un anuncio ya publicado; enviar dos confirmaciones simultáneas para el mismo borrador y comprobar
que solo el caso válido genera una única operación confirmada y una única publicación.

**Acceptance Scenarios**:

1. **Dado** un borrador propiedad de otro anunciante, **Cuando** una persona intenta iniciar o
   confirmar su pago simulado mediante un enlace o identificador conocido, **Entonces** la
   operación se rechaza sin mostrar datos ni confirmar la existencia del anuncio.
2. **Dado** una sesión ausente o expirada, **Cuando** se intenta iniciar o confirmar una
   simulación, **Entonces** se solicita iniciar sesión y no se modifica ni revela el anuncio.
3. **Dado** un anuncio que ya tiene una operación simulada confirmada y está público, **Cuando** su
   propietario intenta iniciar otra activación, **Entonces** no se registra otro pago, no se cambia
   nuevamente la fecha de publicación y se informa que el anuncio ya está publicado.
4. **Dado** dos confirmaciones concurrentes para el mismo borrador, **Cuando** ambas se procesan,
   **Entonces** como máximo una registra el resultado confirmado y publica el anuncio; la otra
   recibe un resultado comprensible sin duplicar la activación.
5. **Dado** un resumen de simulación abierto, **Cuando** el anuncio fue editado, eliminado, cambió
   de propietario o dejó de ser borrador antes de confirmar, **Entonces** la confirmación se
   rechaza sin aplicar cambios parciales y se solicita revisar el estado actual.
6. **Dado** que una solicitud intenta alterar el importe, la moneda, el propietario o el estado
   final, **Cuando** se valida la confirmación, **Entonces** esos valores no son aceptados y no se
   completa una activación con condiciones distintas a las definidas.

### Edge Cases

- Un borrador eliminado mientras el resumen de pago está abierto se trata como no disponible y no
  genera una operación confirmada.
- Una edición posterior a la carga del resumen invalida la confirmación desactualizada; el
  propietario debe revisar nuevamente el anuncio antes de activar su versión vigente.
- Varias simulaciones canceladas no bloquean un intento posterior, pero solo puede existir una
  operación confirmada para activar el mismo anuncio.
- Recargar, retroceder o cerrar la vista sin confirmar nunca publica el anuncio.
- Un error después de la decisión de confirmar no puede dejar una operación confirmada con el
  anuncio en borrador, ni un anuncio público sin su operación confirmada asociada.
- Los anuncios de demostración ya públicos no tienen propietario anunciante y no ofrecen acciones
  de pago o activación.
- Los anuncios públicos existentes no se despublican, duplican ni reciben operaciones simuladas
  retroactivas al incorporar HU-04.
- Un anuncio publicado no vuelve a borrador mediante HU-04; retiro, reactivación y un nuevo cobro
  quedan fuera de este alcance.
- El momento de publicación se registra con una referencia temporal inequívoca, pero HU-04 no
  calcula ni ejecuta el vencimiento de 15 días previsto para HU-07.
- Las acciones de confirmar y cancelar deben seguir siendo distinguibles y operables en móvil,
  tableta y escritorio, incluso con textos extensos o ampliación de contenido.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir crear y gestionar anuncios únicamente a anunciantes con una
  sesión válida, derivando la identidad del propietario de la sesión.
- **FR-002**: Todo anuncio válido creado por un anunciante después de habilitar HU-04 MUST
  guardarse inicialmente en estado borrador y MUST NOT publicarse por el solo hecho de crearse.
- **FR-003**: El listado privado MUST identificar claramente cuáles anuncios están en borrador y
  cuáles están publicados, y MUST ofrecer la acción de activar publicación solo para borradores
  propios elegibles.
- **FR-004**: Los borradores MUST quedar excluidos de búsquedas y detalles públicos, incluidos sus
  datos de contacto, aunque un visitante conozca su identificador.
- **FR-005**: Solo el anunciante autenticado que figure como propietario MUST poder iniciar,
  confirmar o cancelar la simulación asociada a un anuncio.
- **FR-006**: Antes de solicitar una decisión, el flujo MUST mostrar el anuncio seleccionado, el
  importe fijo de S/ 5.00 y una advertencia visible de que se trata de una demostración sin cobro,
  transferencia ni procesamiento bancario real.
- **FR-007**: La simulación MUST ofrecer acciones explícitas, diferenciadas y accesibles para
  confirmar el pago simulado o cancelarlo.
- **FR-008**: El importe y la moneda MUST ser establecidos por el sistema como S/ 5.00 y soles
  peruanos; el anunciante MUST NOT poder sustituirlos por otros valores.
- **FR-009**: Una cancelación explícita MUST registrar una operación simulada cancelada asociada al
  anuncio, MUST conservar el estado borrador y MUST permitir un intento posterior.
- **FR-010**: Una confirmación válida MUST registrar una operación simulada confirmada con un
  identificador propio, anuncio asociado, propietario que la confirmó, importe, moneda, resultado y
  momento de confirmación.
- **FR-011**: La operación confirmada, el cambio del anuncio a estado público y el registro del
  momento de publicación MUST completarse como una sola unidad: o se aplican todos o no se aplica
  ninguno.
- **FR-012**: Después de una confirmación exitosa, la experiencia privada MUST actualizar
  inmediatamente el estado visible del anuncio, retirar la acción de pago y mostrar un mensaje de
  éxito comprensible.
- **FR-013**: Todo anuncio publicado correctamente mediante HU-04 MUST ser elegible de inmediato
  para la búsqueda y el detalle públicos según sus filtros, sin exigir registro ni pago al
  visitante.
- **FR-014**: El sistema MUST impedir que un anuncio tenga más de una operación simulada confirmada
  para la misma activación y MUST rechazar intentos posteriores o concurrentes sin duplicar el
  registro ni reiniciar el momento de publicación.
- **FR-015**: Al confirmar, el sistema MUST comprobar nuevamente sesión, propiedad, existencia,
  estado borrador y versión vigente del anuncio; cualquier cambio incompatible MUST rechazar la
  activación.
- **FR-016**: Los intentos sobre anuncios ajenos, inexistentes o de demostración MUST recibir un
  resultado uniforme de no disponibilidad, sin revelar contenido, propietario ni existencia.
- **FR-017**: Una cancelación, abandono, validación rechazada o falla MUST NOT publicar el anuncio,
  MUST NOT mostrar una confirmación falsa y MUST conservar una situación coherente que permita
  revisar o reintentar cuando corresponda.
- **FR-018**: El registro simulado MUST contener únicamente datos propios de la demostración y MUST
  NOT solicitar, almacenar ni mostrar números de tarjeta, cuentas, teléfonos de billeteras,
  credenciales financieras, códigos de autorización o comprobantes reales.
- **FR-019**: Los anuncios públicos existentes al habilitar HU-04 MUST conservar su estado y
  visibilidad; HU-04 MUST NOT exigirles pagos retroactivos, crearles operaciones ficticias ni
  cambiar su fecha de publicación.
- **FR-020**: Mientras un anuncio permanezca como borrador, MUST conservar la compatibilidad con
  los flujos de edición de HU-08 y eliminación de HU-09; después de publicarse, esas acciones
  exclusivas de borrador MUST dejar de estar disponibles.
- **FR-021**: Cada publicación activada por HU-04 MUST registrar un único momento de inicio de
  publicación que HU-07 pueda usar posteriormente para calcular una vigencia de 15 días; HU-04
  MUST NOT vencer, ocultar ni retirar automáticamente anuncios.
- **FR-022**: La incorporación de HU-04 MUST conservar la autenticación, el listado privado, la
  edición y eliminación de borradores, la búsqueda pública y el detalle de anuncios existentes,
  salvo el cambio explícito de creación inmediata a creación en borrador.
- **FR-023**: El flujo, las advertencias, las decisiones y los mensajes MUST ser utilizables con
  teclado, tener etiquetas comprensibles y adaptarse a móvil, tableta y escritorio sin
  desbordamiento horizontal.
- **FR-024**: HU-04 MUST NOT integrar Yape, tarjetas, bancos, pasarelas de pago, transferencias,
  comprobantes fiscales o financieros, reembolsos ni conciliación real.

### Business Rules

- **BR-001 — Importe fijo**: Cada simulación usa exactamente S/ 5.00 en soles peruanos. No existen
  descuentos, impuestos adicionales, importes variables ni selección de moneda en HU-04.
- **BR-002 — Demostración explícita**: Ninguna pantalla, mensaje o registro puede presentar la
  simulación como un cobro real; la advertencia debe mostrarse antes de confirmar.
- **BR-003 — Propiedad**: Solo el propietario autenticado del anuncio puede tomar una decisión
  sobre su activación. La identidad nunca se elige ni se sustituye desde el flujo.
- **BR-004 — Elegibilidad**: Solo un anuncio de anunciante, existente, propio, válido y en estado
  borrador puede iniciar y confirmar la activación.
- **BR-005 — Transición única**: HU-04 admite únicamente la transición de borrador a público. No
  despublica, retira, renueva ni reactiva anuncios.
- **BR-006 — Confirmación explícita**: Abrir el resumen, recargarlo, abandonarlo o navegar hacia
  atrás no equivale a confirmar. La publicación requiere una decisión inequívoca del propietario.
- **BR-007 — Resultado cancelado**: Cancelar registra el resultado de ese intento, no consume la
  única activación permitida y no impide una simulación posterior.
- **BR-008 — Unicidad**: Un anuncio puede tener varios intentos cancelados, pero como máximo una
  operación confirmada y un solo momento inicial de publicación.
- **BR-009 — Atomicidad**: La confirmación, la operación simulada, el estado público y el momento de
  publicación forman un único resultado indivisible.
- **BR-010 — Visibilidad**: Solo el estado público habilita búsqueda y detalle para visitantes. Una
  operación cancelada, fallida o rechazada nunca modifica visibilidad.
- **BR-011 — Compatibilidad histórica**: Los anuncios públicos anteriores a HU-04 permanecen
  publicados sin pago retroactivo; la nueva regla de borrador se aplica a anuncios creados bajo
  este flujo.
- **BR-012 — Preparación para HU-07**: El inicio de publicación registrado es la referencia futura
  para los 15 días de vigencia. La definición del vencimiento, retiro y posible renovación
  pertenece exclusivamente a HU-07.
- **BR-013 — Sin valor financiero**: Las operaciones registradas son evidencia funcional de una
  demostración y no constituyen dinero electrónico, deuda, comprobante, recibo ni transacción
  financiera.

### Key Entities

- **Anuncio**: Contenido propiedad de un anunciante. Se crea como borrador, conserva sus datos y
  pasa a público únicamente tras una confirmación simulada válida. Para publicaciones de HU-04
  registra el momento en que comenzó su visibilidad.
- **Anunciante**: Cuenta autenticada cuya identidad determina la propiedad y la autorización para
  iniciar, confirmar o cancelar la simulación de su anuncio.
- **Operación de pago simulado**: Registro sin valor financiero asociado a un único anuncio y a la
  decisión de su propietario. Contiene identificador, importe fijo, moneda, resultado confirmado o
  cancelado y momento de la decisión; no contiene datos bancarios reales.
- **Activación de publicación**: Resultado indivisible que vincula una operación simulada
  confirmada con la transición del anuncio a público y su momento inicial de publicación.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un anunciante puede localizar un borrador propio, revisar la advertencia y confirmar o
  cancelar la simulación en menos de 2 minutos.
- **SC-002**: El 100% de los anuncios nuevos creados bajo HU-04 permanece fuera de búsquedas y
  detalles públicos hasta una confirmación simulada válida.
- **SC-003**: El 100% de las confirmaciones válidas genera exactamente una operación simulada
  confirmada, un único momento de publicación y un anuncio público asociado.
- **SC-004**: El 100% de las cancelaciones, abandonos, fallas y rechazos conserva el anuncio como
  borrador y evita mensajes de pago o publicación exitosos.
- **SC-005**: El 100% de los intentos realizados sin sesión, por otro anunciante o sobre anuncios
  no elegibles termina sin registrar una operación confirmada ni cambiar la visibilidad.
- **SC-006**: Ante intentos repetidos o concurrentes, ningún anuncio acumula más de una operación
  confirmada ni más de un momento inicial de publicación.
- **SC-007**: Un anuncio activado correctamente aparece en su listado privado como público y en una
  búsqueda coincidente en no más de 5 segundos después de la confirmación.
- **SC-008**: El 100% de las vistas de simulación muestra antes de confirmar el importe S/ 5.00 y
  una advertencia inequívoca de que no existe cobro real.
- **SC-009**: El flujo principal puede completarse y cancelarse con teclado y sin desbordamiento
  horizontal en móvil, tableta y escritorio.
- **SC-010**: El 100% de los escenarios vigentes de autenticación, edición y eliminación de
  borradores, búsqueda y detalle continúa funcionando, salvo la sustitución explícita de
  publicación inmediata por creación en borrador.

## Assumptions

- HU-04 es una mejora posterior a Release 1. La constitución excluye pagos de Release 1, pero
  permite incorporarlos mediante una especificación y un plan aprobados; este documento no cambia
  retrospectivamente el alcance de esa entrega.
- HU-04 reemplaza para anuncios nuevos la regla implementada de HU-02 que publicaba inmediatamente.
  A partir de esta mejora, guardar crea un borrador y confirmar el pago simulado lo publica.
- La autenticación, propiedad, validaciones de contenido, catálogos, listado privado, búsqueda y
  detalle existentes se reutilizan sin ampliar sus datos públicos.
- Las operaciones canceladas se conservan como intentos demostrativos para diferenciar una decisión
  de cancelar de una operación confirmada; no bloquean intentos posteriores.
- Los anuncios públicos existentes y los anuncios de demostración permanecen visibles y no
  requieren registros de pago simulados retroactivos.
- HU-08 sigue permitiendo editar únicamente borradores y HU-09 eliminarlos; una publicación
  confirmada deja el anuncio fuera de esos flujos.
- HU-07 definirá la vigencia, el vencimiento y las acciones posteriores a los 15 días. HU-04 solo
  proporciona el momento inicial de publicación y no presupone renovación, cobro adicional ni
  reactivación.
- No se ofrece historial de pagos al anunciante, devolución, comprobante descargable, facturación,
  moderación ni retiro de publicaciones dentro de HU-04.
