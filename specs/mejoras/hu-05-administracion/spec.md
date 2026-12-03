# Feature Specification: HU-05 Gestión administrativa de anuncios

**Feature Branch**: `mejoras/hu-05-administracion`

**Created**: 2026-11-27

**Status**: Draft

**Input**: HU-05: Como administrador, quiero consultar y retirar anuncios inapropiados para
mantener la seguridad de la plataforma.

## User Scenarios & Testing

### User Story 1 - Acceder de forma protegida al panel administrativo (Priority: P1)

Como administrador autorizado, quiero ingresar a un espacio administrativo protegido para gestionar
anuncios sin conceder esos permisos a anunciantes ni a usuarios comunes.

**Why this priority**: El panel expone información y acciones privilegiadas; determinar la identidad
y el rol antes de mostrar o ejecutar cualquier operación es la base de seguridad de HU-05.

**Independent Test**: Abrir la ruta administrativa con una sesión de administrador, una sesión de
anunciante, una sesión ausente y una sesión expirada; comprobar que solo el administrador accede.

**Acceptance Scenarios**:

1. **Dado** un administrador con sesión válida, **Cuando** abre el panel administrativo, **Entonces**
   accede a las funciones autorizadas de HU-05.
2. **Dado** un usuario común o anunciante autenticado sin rol administrativo, **Cuando** intenta
   abrir una ruta o llamar directamente a una operación administrativa, **Entonces** el acceso se
   deniega sin revelar información administrativa ni modificar anuncios.
3. **Dado** una sesión ausente, expirada o revocada, **Cuando** se solicita el panel o una operación
   administrativa, **Entonces** se exige autenticación y no se devuelven datos privados.
4. **Dado** un anunciante que se registra o inicia sesión por los flujos existentes, **Cuando** se
   crea o valida su cuenta, **Entonces** no obtiene privilegios administrativos por datos enviados
   desde el cliente ni por el registro público.

---

### User Story 2 - Consultar, buscar y filtrar anuncios (Priority: P1)

Como administrador, quiero consultar los anuncios registrados y sus estados, y encontrar anuncios
mediante búsqueda y filtros para identificar contenido que requiere atención.

**Why this priority**: La consulta centralizada y localizable permite que el administrador identifique
contenido inapropiado sin alterar el flujo de publicación ni depender de conocer un identificador.

**Independent Test**: Con anuncios de distintos propietarios, fuentes y estados, iniciar sesión como
administrador, buscar por texto y aplicar filtros; verificar que los resultados y estados coinciden
con los anuncios almacenados.

**Acceptance Scenarios**:

1. **Dado** un administrador autenticado, **Cuando** abre el listado administrativo, **Entonces** ve
   anuncios registrados de anunciantes y anuncios de demostración, con su estado, título, fuente,
   fechas relevantes y atribución de propietario cuando exista.
2. **Dado** un listado con varios anuncios, **Cuando** el administrador busca por texto del título o
   descripción, **Entonces** solo se muestran coincidencias y la búsqueda no cambia ningún anuncio.
3. **Dado** un listado de anuncios, **Cuando** el administrador filtra por estado, fuente, categoría
   o ubicación, **Entonces** se muestran únicamente los registros que cumplen los filtros aplicados.
4. **Dado** una búsqueda o filtro sin coincidencias, **Cuando** se consulta el resultado, **Entonces**
   se muestra un estado vacío comprensible sin errores ni modificaciones.
5. **Dado** un usuario sin rol administrativo, **Cuando** intenta consultar el listado, los filtros
   o el detalle administrativo mediante la API, **Entonces** recibe una denegación equivalente y no
   accede a contenido privado de otros anunciantes.

---

### User Story 3 - Retirar un anuncio inapropiado o fraudulento (Priority: P1)

Como administrador, quiero retirar un anuncio después de confirmar la acción y proporcionar un
motivo para detener su exposición pública y dejar constancia de la decisión.

**Why this priority**: Retirar rápidamente contenido dañino protege a los usuarios, mientras que la
confirmación y el motivo reducen errores y hacen comprensible la decisión para el anunciante.

**Independent Test**: Seleccionar un anuncio público, introducir un motivo, confirmar la retirada y
comprobar que deja de estar disponible públicamente, se conserva el registro y el motivo queda
asociado a la decisión.

**Acceptance Scenarios**:

1. **Dado** un anuncio que el administrador puede gestionar, **Cuando** inicia la acción de retiro,
   **Entonces** el sistema identifica el anuncio, solicita un motivo no vacío y presenta acciones
   diferenciadas para confirmar o cancelar.
2. **Dado** el diálogo de retiro sin confirmar, **Cuando** el administrador cancela o cierra la
   confirmación, **Entonces** el anuncio conserva su estado, visibilidad, contenido y motivo previo.
3. **Dado** un anuncio no retirado y un motivo válido, **Cuando** un administrador confirma el
   retiro, **Entonces** el sistema registra el estado retirado, el motivo, el momento de la decisión
   y el administrador responsable, conservando el anuncio.
4. **Dado** un anuncio retirado correctamente, **Cuando** un visitante busca anuncios o intenta
   abrir su detalle mediante su identificador, **Entonces** el anuncio y sus datos no se muestran y
   el acceso directo se trata como no disponible.
5. **Dado** un anuncio que ya fue retirado, **Cuando** se repite la confirmación o se intenta
   retirarlo de nuevo, **Entonces** no se sobrescriben el motivo ni la decisión original y no se crea
   una segunda retirada.
6. **Dado** que el anuncio cambió o dejó de estar disponible desde que se abrió la confirmación,
   **Cuando** se confirma el retiro, **Entonces** se revalida su estado y se rechaza cualquier
   transición incompatible sin cambios parciales.
7. **Dado** un motivo vacío, formado solo por espacios o que excede el límite permitido,
   **Cuando** se confirma la acción, **Entonces** se informa cómo corregirlo y el anuncio permanece
   sin cambios.

---

### User Story 4 - Conocer el retiro y su motivo (Priority: P1)

Como anunciante, quiero ver en mi espacio privado que mi anuncio fue retirado y conocer el motivo
registrado para entender por qué dejó de estar publicado.

**Why this priority**: La conservación del anuncio y una explicación accesible al propietario evitan
que una retirada administrativa parezca una pérdida de datos o un fallo silencioso.

**Independent Test**: Retirar administrativamente un anuncio propio y, después, iniciar sesión como
su propietario; verificar que el anuncio se conserva en “Mis anuncios” con estado retirado y motivo,
sin acciones para publicarlo o editarlo.

**Acceptance Scenarios**:

1. **Dado** un anunciante cuyo anuncio fue retirado, **Cuando** consulta “Mis anuncios” o el detalle
   privado disponible, **Entonces** ve el anuncio identificado como retirado y el motivo comunicado
   por el administrador.
2. **Dado** un anunciante que intenta consultar el anuncio retirado de otra cuenta, **Cuando** usa
   una ruta o identificador conocido, **Entonces** no accede a la vista privada ni al motivo ajeno.
3. **Dado** un anuncio retirado, **Cuando** el propietario consulta sus acciones disponibles,
   **Entonces** no puede editarlo, eliminarlo como borrador ni iniciar o confirmar su publicación
   mediante HU-04.
4. **Dado** que un administrador registró el motivo del retiro, **Cuando** el anunciante consulta el
   estado vigente de su anuncio, **Entonces** ve ese motivo y no accede a notas internas que esta
   historia no defina.

### Edge Cases

- Una solicitud administrativa con una sesión válida de anunciante no se autoriza por el solo hecho
  de tener una sesión autenticada; el rol se comprueba en cada operación del servidor.
- Un administrador no puede concederse ni conceder a otra cuenta el rol mediante campos de perfil,
  datos de anuncios, parámetros de ruta o solicitudes públicas.
- Si falta el motivo, contiene solo espacios o supera la longitud admitida, no se cambia el estado.
- Si dos administradores intentan retirar el mismo anuncio simultáneamente, solo una decisión
  inicial queda registrada; la otra recibe un resultado controlado y no reemplaza motivo, actor ni
  fecha.
- Si el anuncio se retira mientras está abierto en una búsqueda pública, una consulta posterior de
  búsqueda o detalle ya no lo expone.
- Un anuncio retirado conserva sus datos originales, propietario, fechas de creación/publicación y
  registros de pago simulado; la retirada no equivale a borrar ni a reembolsar.
- Las solicitudes de publicación de HU-04 que compitan con el retiro deben resolverse sin permitir
  que un anuncio retirado vuelva a público.
- El anuncio retirado puede no haber sido público (por ejemplo, un borrador); en ese caso el retiro
  igualmente lo conserva, marca su estado y motivo, y no crea una publicación.
- Los anuncios de demostración no tienen anunciante propietario; su retiro administrativo no crea
  una atribución ni una notificación a un anunciante.
- Si falla la persistencia del retiro, se conserva íntegramente el estado y motivo previos, y no se
  muestra una confirmación falsa.
- Una sesión expirada o revocada antes de confirmar impide el retiro, aunque el diálogo siga abierto.
- El historial de retiros repetidos, apelaciones, restauración/reactivación y notificación por
  correo no está definido por HU-05 y no debe inferirse como parte de la acción.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST reconocer el rol de administrador como distinto del acceso público y
  del rol de anunciante.
- **FR-002**: La asignación del rol administrativo MUST realizarse mediante un mecanismo confiable
  fuera del registro público; ninguna solicitud del cliente MUST poder asignar, elevar o suplantar
  ese rol.
- **FR-003**: El sistema MUST autenticar al administrador y autorizar por rol cada ruta y operación
  administrativa en el servidor, no solo en la interfaz.
- **FR-004**: El panel administrativo MUST ser accesible únicamente a una sesión válida con rol de
  administrador.
- **FR-005**: Las operaciones de escritura administrativas MUST validar sesión vigente, rol
  autorizado y protección CSRF según las convenciones de seguridad vigentes.
- **FR-006**: El sistema MUST impedir que usuarios comunes y anunciantes consulten listados, filtros,
  detalles o acciones administrativas, incluso si conocen una URL, identificador o endpoint.
- **FR-007**: El administrador MUST poder consultar anuncios almacenados con su estado, fuente,
  contenido necesario para moderación, ubicación, fechas relevantes y atribución del anunciante
  cuando exista; la consulta MUST NOT exponer contraseñas, tokens de sesión ni secretos.
- **FR-008**: El panel MUST permitir buscar anuncios por texto del título o descripción.
- **FR-009**: El panel MUST permitir filtrar anuncios al menos por estado, fuente, categoría y
  ubicación, y combinar filtros con la búsqueda.
- **FR-010**: La búsqueda y filtrado MUST ser de solo lectura y MUST conservar la separación entre
  datos administrativos y vistas públicas o privadas de anunciantes.
- **FR-011**: Un administrador MUST poder iniciar la retirada de un anuncio almacenado que no esté ya
  retirado, incluidos anuncios de anunciantes y anuncios de demostración.
- **FR-012**: Antes de retirar, el sistema MUST identificar el anuncio objetivo y solicitar
  confirmación explícita y un motivo no vacío.
- **FR-013**: El motivo MUST recortarse de espacios externos, conservar su significado y limitarse a
  entre 1 y 1.000 caracteres; el sistema MUST rechazar valores vacíos o mayores al máximo antes de
  persistir el retiro.
- **FR-014**: Una retirada confirmada MUST conservar el anuncio y registrar su estado retirado,
  motivo, instante de retiro y administrador responsable.
- **FR-015**: El retiro MUST ser atómico: el cambio de estado y la información de la decisión se
  guardan juntos o no se guarda ninguno.
- **FR-016**: El sistema MUST retirar inmediatamente de búsqueda pública todo anuncio en estado
  retirado y MUST tratar su detalle público como no disponible, sin revelar el motivo ni datos
  privados.
- **FR-017**: La consulta pública MUST seguir incluyendo anuncios `PUBLIC` y excluir borradores y
  anuncios retirados; retirar un anuncio no debe afectar otros resultados.
- **FR-018**: El anunciante propietario MUST poder identificar el anuncio retirado en su espacio
  privado y consultar el motivo registrado, sin acceder a datos administrativos ajenos a su anuncio.
- **FR-019**: Un anunciante MUST NOT poder editar, eliminar como borrador, pagar simuladamente o
  publicar un anuncio retirado mediante HU-04, HU-08 o HU-09.
- **FR-020**: Un anuncio retirado MUST conservar el contenido, propietario, fechas históricas y
  registros asociados; el retiro MUST NOT equivaler a eliminación física ni a un reembolso.
- **FR-021**: Una retirada ya confirmada MUST NOT duplicarse ni sobrescribir silenciosamente el
  motivo, administrador o instante de la decisión mediante una repetición.
- **FR-022**: El servidor MUST revalidar autorización, existencia y estado actual al confirmar; una
  edición, eliminación o transición concurrente incompatible MUST producir rechazo controlado sin
  escritura parcial.
- **FR-023**: Una cancelación, error de validación, conflicto o falla de persistencia MUST NOT cambiar
  el estado ni mostrar éxito.
- **FR-024**: Las vistas privadas de anunciante MUST mostrar de manera comprensible el estado
  retirado y su motivo solo al propietario autenticado.
- **FR-025**: Las rutas y controles administrativos y los mensajes al anunciante MUST ser utilizables
  con teclado, contar con etiquetas comprensibles y adaptarse a móvil, tableta y escritorio sin
  desbordamiento horizontal.
- **FR-026**: HU-05 MUST NOT introducir aprobación previa a la publicación. La creación y publicación
  automática establecida por HU-04 MUST continuar: al confirmar correctamente la simulación, un
  borrador elegible se hace público sin revisión administrativa previa.
- **FR-027**: HU-05 MUST NOT cambiar el importe, la simulación ni los estados de pago de HU-04; retirar
  un anuncio no confirma, cancela ni reembolsa una operación simulada ya registrada.
- **FR-028**: La retirada administrativa MUST conservar los comportamientos vigentes de autenticación,
  propiedad, edición y eliminación de borradores, búsqueda pública y detalle, salvo que el estado
  retirado se excluya de las vistas públicas y de las acciones incompatibles.

### Business Rules

- **BR-001 — Rol privilegiado**: Solo una cuenta autenticada a la que un mecanismo confiable haya
  asignado el rol administrador puede ejecutar funciones administrativas. Ser anunciante no implica
  ser administrador.
- **BR-002 — Mínimo privilegio**: El rol se verifica en el servidor para cada lectura o escritura
  administrativa; conocer una ruta o identificador nunca concede permiso.
- **BR-003 — Sin autoasignación**: El registro público y las solicitudes de anunciante no pueden
  otorgar ni modificar roles administrativos.
- **BR-004 — Cobertura de consulta**: El administrador puede consultar anuncios de anunciantes y
  anuncios de demostración, incluidos estados no públicos, únicamente dentro de la función de
  moderación.
- **BR-005 — Motivo obligatorio**: Ningún retiro se confirma sin una explicación no vacía de hasta
  1.000 caracteres.
- **BR-006 — Retiro conservador**: Retirar cambia la disponibilidad del anuncio, no elimina el
  registro ni altera su contenido original, propietario o historial de publicación y pagos.
- **BR-007 — Visibilidad**: Solo anuncios que sigan en estado público son visibles en búsqueda y
  detalle públicos. Los retirados no se hacen públicos por conocer su identificador.
- **BR-008 — Comunicación al propietario**: El anunciante propietario puede consultar el motivo del
  retiro de su anuncio en una vista privada autenticada; otros anunciantes no.
- **BR-009 — Decisión única**: El primer retiro exitoso fija estado, motivo, administrador e instante.
  Repeticiones no reemplazan silenciosamente esa decisión.
- **BR-010 — Sin restauración implícita**: HU-05 no define apelación, restauración ni reactivación;
  un anuncio retirado no puede volver a publicarse por los flujos existentes.
- **BR-011 — Sin aprobación previa**: La moderación es una capacidad de retiro posterior o
  independiente, nunca una etapa de aprobación de anuncios. HU-04 conserva la publicación automática
  al confirmar la simulación.
- **BR-012 — Alcance de Release**: La constitución excluye moderación de Release 1. La especificación
  define el alcance funcional de HU-05, pero su implementación requiere aprobación y planificación
  conforme al flujo SDD vigente.

### Key Entities

- **Administrador**: identidad autenticada con un rol privilegiado asignado de forma confiable; sus
  credenciales y sesiones no se exponen en operaciones de moderación.
- **Anuncio**: contenido de anunciante o de demostración con estado y visibilidad. Un anuncio
  retirado se conserva y no aparece públicamente.
- **Decisión de retiro**: datos asociados al anuncio que describen el motivo, instante y actor
  administrativo de la retirada confirmada.
- **Anunciante propietario**: cuenta a la que pertenece un anuncio de fuente anunciante; puede ver
  privadamente que el anuncio fue retirado y el motivo comunicado.
- **Estado del anuncio**: condición que determina las acciones permitidas y la visibilidad. HU-05
  añade el concepto de retirado sin reemplazar las transiciones de HU-04 para anuncios elegibles.

## Success Criteria

### Measurable Outcomes

- **SC-001**: El 100% de rutas y operaciones administrativas rechaza sesiones ausentes, inválidas o
  sin rol administrador, sin revelar contenido administrativo.
- **SC-002**: Un administrador puede encontrar un anuncio aplicando texto y filtros disponibles en
  menos de 2 minutos para un listado de tamaño habitual.
- **SC-003**: El 100% de las retiradas exitosas conserva el anuncio y registra motivo, administrador
  e instante; una validación o falla no deja cambios parciales.
- **SC-004**: El 100% de anuncios retirados deja de aparecer en búsqueda pública y su detalle directo
  no revela contenido ni el motivo.
- **SC-005**: El 100% de los anunciantes propietarios puede distinguir sus anuncios retirados y
  consultar el motivo, mientras que otro anunciante no obtiene esos datos.
- **SC-006**: El 100% de las cancelaciones, motivos inválidos, conflictos y confirmaciones repetidas
  evita una segunda retirada o una confirmación de éxito falsa.
- **SC-007**: La confirmación válida de HU-04 continúa publicando automáticamente un borrador
  elegible sin revisión previa en el 100% de los casos no retirados.
- **SC-008**: El flujo administrativo principal y la consulta privada del motivo funcionan con
  teclado y sin desbordamiento horizontal en móvil, tableta y escritorio.

## Assumptions

- HU-05 es una mejora posterior a Release 1. La constitución v1.0 excluye moderación de Release 1;
  esta especificación no altera retroactivamente ese alcance y la implementación deberá contar con
  aprobación y plan propios.
- Se reutilizan los principios de identidad, sesión, API REST, separación frontend/backend y
  persistencia PostgreSQL descritos en la constitución y en las especificaciones existentes. La
  forma concreta de representar el rol administrativo queda para el plan de implementación.
- Las cuentas administrativas son provisionadas por una autoridad confiable fuera del registro
  público. No se presupone una pantalla de alta de administradores.
- Los usuarios comunes siguen explorando anuncios públicos sin iniciar sesión; anunciantes conservan
  sus funciones privadas solo para anuncios propios.
- Se considera anuncio retirado un estado no público persistente, distinto de borrar un borrador. El
  nombre técnico exacto del estado y la representación de su decisión se definirán en el plan.
- El motivo tiene límite de 1.000 caracteres como regla de producto para mantener una explicación
  útil y acotada. No se definen catálogo de motivos, notas internas ni plantillas.
- Los anuncios de demostración pueden retirarse por un administrador, pero al no tener propietario
  anunciante no generan una vista de motivo para un anunciante.
- HU-04 mantiene la publicación automática después de la confirmación simulada; HU-05 no exige
  revisión, aprobación o rechazo previo y no modifica la simulación.
- El retiro no implica reembolso, sanción de cuenta, eliminación de contenido, notificación por
  correo, apelación, restauración o reactivación. Cada capacidad adicional requerirá alcance propio.
- El retiro de un anuncio ya publicado conserva `published_at` como dato histórico; no define ni
  modifica la vigencia o vencimiento que corresponda a HU-07.
