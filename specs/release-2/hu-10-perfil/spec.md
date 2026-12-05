# Feature Specification: HU-10 Actualización de perfil y datos de contacto

**Feature Branch**: `mejoras/hu-10-perfil`

**Created**: 2026-11-25

**Status**: Draft

**Input**: HU-10: Como anunciante, quiero actualizar mi perfil y datos de contacto para mantenerlos vigentes.

## HU-10.1 — Contactos guardados para anuncios

Como anunciante, quiero guardar teléfonos o correos de contacto una vez y elegir cuál usar al
crear un anuncio.

- En «Mi perfil» puedo agregar y eliminar más de un contacto. Cada entrada guarda un teléfono,
  un correo **o ambos** y se identifica por sus valores, sin etiquetas adicionales.
- En la pantalla de contacto de «Crear anuncio» puedo elegir uno guardado o agregar uno nuevo,
  incluso si ya tengo otros. Si tengo uno, queda preseleccionado; si tengo varios, elijo cuál utilizar.
- El anuncio copia los medios del contacto elegido y usa el nombre del perfil o «Contacto del anuncio»
  cuando no hay un nombre configurado. Cambiar o eliminar un contacto no modifica anuncios
  anteriores. El correo de acceso no se propone automáticamente como contacto.
- Los teléfonos y correos de contacto que ya existían en el perfil quedan disponibles para usar.
  El guardado requiere sesión y rechaza datos inválidos; repetir un alta no duplica el contacto.

## User Scenarios & Testing

### User Story 1 - Consultar el perfil propio (Priority: P1)

Como anunciante autenticado, quiero consultar mi perfil para revisar los datos personales o
comerciales asociados a mi cuenta.

**Why this priority**: El anunciante necesita conocer qué información tiene guardada antes de
decidir si debe actualizarla.

**Independent Test**: Iniciar sesión con una cuenta que tenga datos de perfil y comprobar que puede
consultar los datos de esa cuenta, mientras que una persona sin sesión no puede abrir la vista.

**Acceptance Scenarios**:

1. **Dado** un anunciante con sesión válida, **Cuando** abre la opción “Mi perfil”, **Entonces**
   consulta su nombre personal o comercial, teléfono y correo de contacto del perfil. El correo
   de inicio de sesión no se muestra en el formulario.
2. **Dado** una persona sin sesión o con sesión expirada, **Cuando** intenta consultar “Mi perfil”,
   **Entonces** se le solicita iniciar sesión y no se muestran datos privados.
3. **Dado** un anunciante autenticado, **Cuando** solicita el perfil de otra cuenta mediante un
   identificador manipulado o conocido, **Entonces** no puede consultar ni inferir los datos de esa
   cuenta.

---

### User Story 2 - Actualizar los datos de perfil y contacto (Priority: P1)

Como anunciante autenticado, quiero modificar mis datos personales o comerciales y los medios de
contacto generales de mi perfil para mantenerlos vigentes.

**Why this priority**: El perfil debe reflejar información vigente y estar bajo el control exclusivo
de su titular.

**Independent Test**: Abrir el perfil propio, cambiar el nombre y un medio de contacto por valores
válidos, guardar y volver a consultar el perfil para confirmar que los cambios persisten solo en esa
cuenta.

**Acceptance Scenarios**:

1. **Dado** un anunciante autenticado con perfil existente, **Cuando** abre el formulario de edición,
   **Entonces** sus valores actuales aparecen precargados y puede modificarlos.
2. **Dado** un formulario con datos válidos, **Cuando** el anunciante guarda los cambios, **Entonces**
   el perfil de esa cuenta se actualiza, se muestra una confirmación y se pueden consultar los
   valores nuevos sin volver a introducirlos.
3. **Dado** un perfil actualizado, **Cuando** el anunciante consulta sus anuncios existentes,
   **Entonces** cada anuncio conserva sus propios datos de contacto, sin reemplazarlos ni
   modificarlos automáticamente con los datos del perfil.
4. **Dado** que el anunciante cancela la edición, **Cuando** abandona el formulario, **Entonces** no
   se persiste ningún cambio.

---

### User Story 3 - Corregir datos inválidos y proteger la cuenta (Priority: P1)

Como anunciante, quiero recibir errores claros al introducir datos inválidos y mantener protegida la
identidad con la que inicio sesión, para corregir mi perfil sin alterar el acceso a mi cuenta.

**Why this priority**: La validación evita guardar datos de contacto inutilizables, y separar los
datos públicos de perfil de las credenciales protege la autenticación y la privacidad.

**Independent Test**: Enviar datos inválidos y una solicitud que intente modificar el correo de
inicio de sesión o campos protegidos; comprobar que los datos no cambian, se indican los errores
corregibles y la cuenta conserva su identidad.

**Acceptance Scenarios**:

1. **Dado** que falta el nombre requerido o no queda ningún medio de contacto válido, **Cuando** el
   anunciante intenta guardar, **Entonces** el sistema rechaza los cambios e identifica los campos
   que debe corregir.
2. **Dado** un teléfono con formato inválido o un correo de contacto con formato inválido,
   **Cuando** el anunciante intenta guardar, **Entonces** el sistema no persiste el perfil e informa
   el error junto al campo correspondiente.
3. **Dado** un error de validación o una falla inesperada, **Cuando** se rechaza el guardado,
   **Entonces** el formulario conserva los valores ingresados, no muestra éxito falso y el perfil
   guardado permanece íntegro.
4. **Dado** un intento de cambiar el correo de inicio de sesión, la contraseña, el identificador o
   la propiedad de la cuenta desde el formulario de perfil, **Cuando** se envía la solicitud,
   **Entonces** los campos protegidos no se modifican ni se aceptan como datos de perfil.

### Edge Cases

- Una cuenta registrada antes de HU-10 puede no tener todavía nombre ni teléfono de perfil; al
  consultar el perfil se muestran esos campos como pendientes, y al guardar se aplican las reglas
  obligatorias.
- Si nombre contiene únicamente espacios, se considera vacío; los espacios al inicio y al final se
  eliminan antes de validar y guardar.
- El perfil debe conservar al menos un medio de contacto válido entre teléfono y correo de
  contacto; el otro medio puede quedar vacío.
- El teléfono admite espacios, paréntesis, guiones y prefijo internacional, y debe contener entre
  7 y 20 dígitos después de normalizarse.
- Si el anunciante cambia o elimina un medio de contacto, la regla de al menos un medio válido se
  evalúa sobre el resultado completo que intenta guardar.
- Si dos solicitudes simultáneas editan el mismo perfil, un guardado desactualizado no debe
  sobrescribir silenciosamente una actualización posterior.
- Si la sesión expira durante la edición, el guardado se rechaza, no modifica información y solicita
  autenticarse nuevamente.
- Una solicitud manipulada para asignar el perfil a otro anunciante no cambia la propiedad ni los
  datos de otra cuenta.
- Un cambio en el perfil no altera anuncios existentes ni convierte automáticamente esos datos en
  información pública.
- Una falla de persistencia no deja parcialmente actualizados los campos del perfil.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir consultar el perfil únicamente al anunciante con sesión
  válida y MUST obtener la identidad de la cuenta desde dicha sesión.
- **FR-002**: El sistema MUST permitir al anunciante consultar y editar el nombre personal o
  comercial y los datos generales de contacto de su propio perfil.
- **FR-003**: El formulario de edición MUST precargar los valores actualmente guardados para el
  anunciante autenticado.
- **FR-004**: El perfil MUST requerir un nombre personal o comercial de entre 1 y 120 caracteres
  después de recortar espacios al inicio y al final.
- **FR-005**: El perfil MUST conservar al menos un medio general de contacto válido entre teléfono
  y correo de contacto; cada medio podrá omitirse individualmente si el otro es válido.
- **FR-006**: El teléfono de perfil, cuando se proporciona, MUST contener entre 7 y 20 dígitos
  después de normalizarse; podrá incluir espacios, paréntesis, guiones y un prefijo internacional.
- **FR-007**: El correo de contacto de perfil, cuando se proporciona, MUST tener formato de correo
  válido y normalizarse quitando espacios externos y convirtiendo el dominio/dirección a minúsculas
  según las reglas vigentes del producto.
- **FR-008**: El sistema MUST identificar los campos inválidos con mensajes comprensibles, conservar
  los valores ingresados para su corrección y no guardar un perfil inválido.
- **FR-009**: Un guardado válido MUST actualizar únicamente el perfil del anunciante autenticado y
  MUST mostrar una confirmación clara de éxito.
- **FR-010**: Una falla de guardado MUST mostrar un mensaje comprensible, MUST NOT mostrar éxito y
  MUST conservar íntegramente los datos guardados previamente.
- **FR-011**: El sistema MUST autorizar cada lectura y actualización mediante la identidad
  autenticada; un ID enviado por el cliente no otorga acceso ni cambia el titular del perfil.
- **FR-012**: El correo electrónico utilizado para iniciar sesión MUST NOT mostrarse en el
  formulario ni poder cambiarse mediante HU-10. El contrato del perfil lo conserva de solo lectura.
- **FR-013**: El formulario MUST NOT permitir modificar identificador, propiedad, contraseña,
  sesiones ni otros datos de autenticación desde el flujo de perfil.
- **FR-014**: Los datos generales de contacto del perfil MUST permanecer diferenciados de los datos
  de contacto capturados para cada anuncio; actualizar el perfil MUST NOT modificar anuncios
  existentes ni sus contactos publicados.
- **FR-015**: El anunciante MUST poder cancelar la edición sin persistir los cambios no guardados.
- **FR-016**: Una actualización MUST ser atómica: se guardan juntos todos los campos válidos o no se
  guarda ninguno.
- **FR-017**: HU-10 MUST conservar el comportamiento actual de registro, inicio y cierre de sesión,
  consulta de anuncios propios, creación, edición, eliminación, búsqueda pública y detalle.
- **FR-018**: La consulta y edición del perfil y sus mensajes MUST ser utilizables con teclado y
  adaptarse a móvil, tableta y escritorio sin desbordamiento horizontal.
- **FR-019**: El perfil MUST limitarse a nombre personal o comercial, teléfono y correo de contacto
  general; no incluirá dirección, identificadores oficiales, datos de pago ni información
  empresarial adicional que no esté definida por esta historia.

### Business Rules

- **BR-001 — Identidad**: El perfil consultado o actualizado corresponde siempre al anunciante de
  la sesión autenticada; el cliente no elige ni suplanta al titular.
- **BR-002 — Acceso privado**: Una sesión ausente, expirada o revocada no permite consultar ni
  modificar información de perfil.
- **BR-003 — Nombre requerido**: El perfil necesita un nombre personal o comercial no vacío de
  hasta 120 caracteres después de recortar espacios externos.
- **BR-004 — Contacto alcanzable**: Debe existir al menos un medio general de contacto válido:
  teléfono o correo de contacto. No es necesario que ambos estén informados.
- **BR-005 — Correo de acceso inmutable en HU-10**: El correo de inicio de sesión conserva su
  función de identidad de HU-01 y no forma parte de los campos editables del perfil.
- **BR-006 — Separación de datos**: Los datos de contacto generales del perfil no sustituyen los
  datos específicos que el anunciante eligió para un anuncio y no se publican automáticamente.
- **BR-007 — Actualización atómica**: Una validación fallida, conflicto o falla inesperada deja el
  perfil previo íntegro, sin actualizaciones parciales.
- **BR-008 — Confidencialidad**: Solo el titular puede consultar o modificar los datos de su perfil;
  el acceso no autorizado no revela datos de otros anunciantes.
- **BR-009 — Sin cambios a autenticación**: HU-10 no cambia contraseña, sesiones ni correo de
  acceso, ni incluye recuperación o verificación de credenciales.

### Key Entities

- **Anunciante**: cuenta autenticada y titular de un perfil; mantiene el correo único de acceso
  definido en HU-01 y los datos de perfil asociados.
- **Perfil del anunciante**: nombre personal o comercial y medios generales de contacto que el
  anunciante mantiene vigentes para su cuenta.
- **Datos de contacto del anuncio**: nombre y medios de contacto asociados individualmente a un
  anuncio; no se sincronizan automáticamente con el perfil.
- **Sesión**: estado autenticado que identifica al anunciante autorizado para consultar o
  actualizar su propio perfil.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Un anunciante autenticado puede consultar y guardar cambios válidos a su perfil en
  menos de 2 minutos, sin volver a escribir los datos que ya estaban guardados.
- **SC-002**: El 100% de las consultas y actualizaciones sin sesión válida es rechazado sin exponer
  datos del perfil.
- **SC-003**: El 100% de los intentos de acceder o actualizar el perfil de otro anunciante termina
  sin revelar ni modificar información ajena.
- **SC-004**: El 100% de los perfiles guardados cumple las reglas de nombre y al menos un medio de
  contacto válido; cada dato inválido se identifica para su corrección.
- **SC-005**: El 100% de los cambios válidos actualiza únicamente el perfil propio y no altera los
  datos de contacto almacenados en anuncios existentes.
- **SC-006**: El 100% de las cancelaciones, validaciones fallidas y errores de guardado evita
  cambios parciales y confirmaciones falsas.
- **SC-007**: Ninguna operación de HU-10 cambia el correo de inicio de sesión, contraseña,
  identificador o titular de la cuenta.
- **SC-008**: La tarea principal puede completarse con teclado y sin desbordamiento horizontal en
  móvil, tableta y escritorio.

## Assumptions

- HU-01 proporciona la cuenta, correo de inicio de sesión y sesión autenticada que identifican al
  anunciante. El modelo actual guarda el correo de acceso, pero no tiene nombre ni medios generales
  de contacto de perfil; HU-10 definirá esos datos de perfil sin reutilizar campos de anuncios.
- El perfil contiene un nombre personal o comercial, un teléfono general opcional y un correo de
  contacto general opcional, con al menos uno de los dos medios informado. El correo de contacto
  puede ser distinto del correo usado para iniciar sesión.
- El correo de inicio de sesión no forma parte del formulario de perfil. Cambiarlo queda fuera de
  HU-10; una futura modificación de credenciales requerirá requisitos propios de autenticación,
  unicidad, verificación y recuperación de sesión.
- El cambio de perfil afecta información general de la cuenta, no los contactos que el anunciante
  eligió para publicaciones concretas; el contacto publicado continúa siendo el registrado en cada
  anuncio.
- Los datos opcionales todavía no disponibles en cuentas creadas antes de HU-10 se muestran vacíos
  o pendientes de completar hasta que el anunciante guarde su perfil conforme a las reglas vigentes.
- Se reutilizan las sesiones, autorización, convenciones de validación y mensajes accesibles del
  producto. El perfil es privado y no se muestra a visitantes ni se incorpora a los detalles
  públicos de anuncios.
- No se incluyen edición de correo de acceso, contraseña, recuperación de cuenta, verificación de
  correo, roles comerciales adicionales, dirección, identificadores oficiales, facturación,
  pagos, documentos ni sincronización automática con anuncios.
