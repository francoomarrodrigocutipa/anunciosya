# Feature Specification: HU-01 Roles y autenticación

**Release**: 1

**Created**: 2026-11-17

**Status**: Draft

**Input**: HU-01: definir experiencias de anunciante autenticado y usuario común público.

**Mejora de Release 2:** [HU-01.1 — Ayuda de contraseña en el registro](../../release-2/backlog/spec.md#hu-011--ayuda-de-contraseña-en-el-registro).

## User Scenarios & Testing

### User Story 1 - Acceso del anunciante a su panel (Priority: P1)

Como anunciante, quiero crear una cuenta e iniciar sesión para acceder a un panel privado donde
gestionar mis anuncios.

**Why this priority**: La identidad y el acceso privado permiten que los anunciantes usen las
funciones de gestión propias de la plataforma.

**Independent Test**: Crear una cuenta, cerrar sesión, volver a iniciar sesión y acceder al panel;
comprobar que rutas privadas no son accesibles sin sesión.

**Acceptance Scenarios**:

1. **Given** que una persona no tiene cuenta, **When** completa el registro con datos válidos,
   **Then** el sistema crea una cuenta de anunciante y confirma el resultado sin iniciar sesión
   automáticamente.
2. **Given** que existe una cuenta de anunciante y la persona está desconectada, **When** ingresa
   credenciales válidas, **Then** inicia sesión y puede acceder a `/anunciante/panel`.
3. **Given** que la persona está autenticada, **When** cierra sesión, **Then** su sesión deja de
   ser válida y las rutas privadas requieren autenticarse de nuevo.
4. **Given** credenciales incorrectas, **When** la persona intenta iniciar sesión, **Then** el
   acceso es rechazado con un mensaje que no revela si la cuenta existe.

### User Story 2 - Exploración pública sin registro (Priority: P1)

Como usuario común, quiero explorar anuncios públicos sin crear una cuenta para encontrar
oportunidades y servicios.

**Why this priority**: El acceso público elimina barreras para descubrir el contenido regional.

**Independent Test**: Abrir la experiencia en una sesión desconectada y acceder a explorar y ver
anuncios públicos de demostración sin que se solicite registro.

**Acceptance Scenarios**:

1. **Given** una persona sin sesión, **When** visita `/anuncios`, **Then** puede explorar los
   anuncios públicos de demostración sin registrarse.
2. **Given** que una persona sin sesión visita `/anuncios/{id}`, **When** el anuncio existe y es
   público, **Then** puede consultar sus datos públicos.
3. **Given** que una persona sin sesión intenta abrir `/anunciante/panel`, **When** se evalúa el
   acceso, **Then** se le niega la ruta privada y se le ofrece iniciar sesión.

### User Story 3 - Registro rechazado ante datos inválidos (Priority: P2)

Como persona que se registra, quiero recibir indicaciones cuando mis datos sean inválidos para
poder corregirlos sin crear cuentas incompletas.

**Why this priority**: La validación evita identidades incompletas y errores de acceso posteriores.

**Independent Test**: Enviar un formulario con campos requeridos ausentes o un correo inválido y
verificar que no se crea la cuenta y que se indican los campos a corregir.

**Acceptance Scenarios**:

1. **Given** datos de registro incompletos o inválidos, **When** se envía el registro, **Then** el
   sistema no crea la cuenta e identifica los errores de forma comprensible.
2. **Given** un correo ya registrado, **When** se intenta registrar otra cuenta con ese correo,
   **Then** el registro es rechazado sin crear una identidad duplicada.

## Rutas y permisos

| Ruta | Acceso | Resultado esperado |
|---|---|---|
| `/registro` | Público | Formulario para crear cuenta de anunciante |
| `/iniciar-sesion` | Público | Formulario para iniciar sesión |
| `/anuncios` | Público, sin registro | Exploración de anuncios públicos de demostración |
| `/anuncios/{id}` | Público, sin registro | Detalle de un anuncio público |
| `/anunciante/panel` | Anunciante autenticado | Panel privado del anunciante |
| `/cerrar-sesion` | Anunciante autenticado | Invalida la sesión y conduce a una ruta pública |

Las rutas públicas no conceden permisos de escritura. La identidad de anunciante no concede
acceso a datos privados de otros anunciantes. La autorización de operaciones sobre anuncios
propios deberá comprobar la propiedad en cada operación; el usuario común no puede crear ni
gestionar anuncios.

## Edge Cases

- Si una sesión expira o deja de ser válida al abrir el panel, se deniega el acceso privado y se
  solicita iniciar sesión nuevamente.
- Si un anunciante ya autenticado visita `/iniciar-sesion` o `/registro`, se le dirige al panel.
- Si el usuario común solicita un anuncio inexistente o no público, no se revela información
  privada y se muestra una respuesta de no disponible.
- Los anuncios válidos se publican inmediatamente, pero solo el propietario puede gestionarlos
  desde el área privada.
- El cierre de sesión debe invalidar la credencial de sesión, no limitarse a cambiar la pantalla.

## Requirements

### Functional Requirements

- **FR-001**: El sistema MUST permitir a una persona crear una cuenta de anunciante con correo
  electrónico y contraseña.
- **FR-002**: El sistema MUST validar que el correo tenga formato válido, los campos requeridos
  estén presentes y la contraseña cumpla la política de seguridad vigente antes de crear la
  cuenta.
- **FR-003**: El sistema MUST impedir cuentas duplicadas para un mismo correo electrónico.
- **FR-004**: El sistema MUST permitir a un anunciante iniciar sesión con credenciales válidas y
  rechazar credenciales inválidas con un mensaje que no permita enumerar cuentas.
- **FR-005**: El sistema MUST permitir al anunciante cerrar sesión e invalidar su sesión activa.
- **FR-006**: El sistema MUST permitir el acceso a `/anunciante/panel` solo a anunciantes con
  sesión válida.
- **FR-007**: El sistema MUST permitir explorar anuncios públicos sin registro ni autenticación.
- **FR-008**: El sistema MUST permitir explorar tanto anuncios públicos de demostración como
  anuncios públicos creados por cuentas.
- **FR-009**: El sistema MUST negar a usuarios comunes las funciones privadas de anunciante y las
  operaciones de creación o gestión de anuncios.
- **FR-010**: El sistema MUST verificar identidad, permisos y propiedad en cada operación privada;
  conocer o modificar una ruta o identificador no constituye autorización.
- **FR-011**: El sistema MUST mantener secretos de autenticación y contraseñas protegidos, no
  exponerlos en respuestas ni registrarlos en logs.
- **FR-012**: El sistema MUST presentar registro, inicio de sesión, panel y exploración pública
  utilizables en móvil, tableta y escritorio, con controles accesibles por teclado y etiquetas
  comprensibles.

### Key Entities

- **Anunciante**: identidad registrada que inicia sesión; incluye correo único y credencial
  protegida.
- **Sesión**: estado de autenticación asociado a un anunciante que puede invalidarse al cerrar
  sesión o expirar.
- **Anuncio**: contenido propiedad de un anunciante con estado; los anuncios válidos nuevos se
  publican inmediatamente.
- **Anuncio público de demostración**: contenido preexistente disponible para exploración pública
  durante Release 1.

## Success Criteria

### Measurable Outcomes

- **SC-001**: Una persona puede completar el registro válido en menos de 2 minutos.
- **SC-002**: Un anunciante puede completar inicio de sesión y llegar al panel en menos de
  1 minuto.
- **SC-003**: El 100% de los intentos no autenticados de acceder al panel privado son rechazados.
- **SC-004**: Una persona sin cuenta puede abrir la exploración y consultar cualquier anuncio
  público sin encontrar un requisito de registro.
- **SC-005**: Todo anuncio válido creado por una cuenta aparece en resultados y detalle público.

## Assumptions

- HU-01 cubre las experiencias de identidad y acceso descritas aquí; funciones específicas de
  gestión de anuncios se especificarán en sus historias correspondientes.
- La identificación del anunciante se basa en correo electrónico y contraseña; no se incluye
  inicio de sesión social ni autenticación multifactor en este alcance.
- El registro crea la cuenta, pero no inicia sesión automáticamente.
- Los anuncios públicos de demostración son datos preparados para el entorno de Release 1; la
  gestión de su contenido no forma parte de esta especificación.
- No se incluyen recuperación de contraseña, verificación de correo, pagos, moderación ni
  vencimiento automático.
