# Feature Specification: HU-07 Vencimiento automático de anuncios

**Feature Branch**: `mejoras/hu-07-vencimiento`

**Created**: 2026-11-27

**Status**: Draft

**Input**: HU-07: Como anunciante, quiero conocer los días restantes de mis anuncios y que estos
venzan automáticamente después de 15 días.

## User Scenarios & Testing

### User Story 1 - Conocer la vigencia de cada anuncio (Priority: P1)

Como anunciante, quiero consultar en “Mis anuncios” los días restantes y la fecha y hora exactas de
vencimiento de cada anuncio publicado, para saber hasta cuándo estará disponible públicamente.

**Why this priority**: El anunciante necesita información individual y confiable sobre el plazo de
cada publicación para comprender cuándo dejará de mostrarse.

**Independent Test**: Publicar un anuncio, consultar “Mis anuncios” en distintos momentos de sus
15 días y verificar el conteo, la fecha de vencimiento y el tratamiento cuando el plazo termina.

**Acceptance Scenarios**:

1. **Dado** un anuncio que acaba de pasar a publicado, **Cuando** el propietario abre “Mis anuncios”,
   **Entonces** ve la fecha y hora exactas en que vencerá, equivalentes a 15 días después de su
   publicación, y 15 días restantes.
2. **Dado** un anuncio publicado que todavía no venció, **Cuando** el propietario consulta “Mis
   anuncios”, **Entonces** ve los días restantes como días enteros redondeados hacia arriba y la
   fecha y hora exactas de vencimiento en hora de Perú.
3. **Dado** un anuncio con más de 72 horas y menos de 96 horas restantes, **Cuando** el propietario
   consulta “Mis anuncios”, **Entonces** ve el tiempo restante y la fecha exacta sin marcarlo como
   próximo a vencer.
4. **Dado** un anuncio con 72 horas o menos de vigencia restante y aún no vencido, **Cuando** el
   propietario consulta “Mis anuncios”, **Entonces** se identifica como próximo a vencer.

---

### User Story 2 - Consultar un resumen de vigencias (Priority: P1)

Como anunciante, quiero ver en mi dashboard un resumen de anuncios activos, próximos a vencer y
vencidos, para entender de un vistazo el estado temporal de mis publicaciones.

**Why this priority**: El resumen permite priorizar publicaciones próximas a terminar sin revisar
cada tarjeta por separado.

**Independent Test**: Preparar anuncios propios con más de 3 días restantes, con 3 días o menos y
con el plazo cumplido; verificar que cada anuncio se cuenta en la categoría correcta.

**Acceptance Scenarios**:

1. **Dado** que un anunciante tiene anuncios propios en distintos momentos de vigencia, **Cuando**
   abre el dashboard, **Entonces** ve los totales de activos, próximos a vencer y vencidos.
2. **Dado** un anuncio con más de 72 horas restantes, **Cuando** se calcula el resumen, **Entonces**
   se cuenta como activo y no como próximo a vencer ni vencido.
3. **Dado** un anuncio publicado con 72 horas o menos restantes, **Cuando** se calcula el resumen,
   **Entonces** se cuenta como próximo a vencer y no en la categoría de activos con más de 3 días.
4. **Dado** un anuncio cuyo vencimiento ya ocurrió, **Cuando** se calcula el resumen, **Entonces**
   se cuenta como vencido y no como activo ni próximo a vencer.
5. **Dado** un anunciante sin anuncios en una o más categorías, **Cuando** abre el dashboard,
   **Entonces** ve el valor cero para esas categorías sin errores ni información de otras cuentas.

---

### User Story 3 - Aplicar el vencimiento automáticamente (Priority: P1)

Como anunciante, quiero que mis anuncios dejen de estar disponibles públicamente al cumplir 15 días
desde su publicación, para que la plataforma no mantenga publicaciones caducadas en circulación.

**Why this priority**: El cumplimiento automático del plazo es el propósito central de HU-07 y debe
ser coherente en búsqueda, detalle público y espacio privado del propietario.

**Independent Test**: Avanzar el tiempo de un anuncio publicado hasta antes y después de su instante
de vencimiento; comprobar su visibilidad pública, estado privado, conservación del contenido y
clasificación en el dashboard.

**Acceptance Scenarios**:

1. **Dado** un anuncio propio publicado hace menos de 15 días, **Cuando** un visitante lo busca o
   abre su detalle, **Entonces** sigue disponible públicamente mientras no haya alcanzado su hora
   exacta de vencimiento.
2. **Dado** un anuncio propio que alcanza los 15 días desde su publicación, **Cuando** ocurre el
   instante exacto de vencimiento, **Entonces** deja de aparecer en búsquedas y su detalle público
   se muestra como no disponible.
3. **Dado** un anuncio vencido, **Cuando** su propietario consulta “Mis anuncios” o el dashboard,
   **Entonces** permanece visible como vencido con su fecha de vencimiento, pero no como anuncio
   público activo.
4. **Dado** un anuncio que acaba de vencer, **Cuando** se consulta su vigencia, **Entonces** no se
   muestran días restantes negativos ni una fecha de vencimiento nueva.
5. **Dado** un error al actualizar o presentar la vigencia, **Cuando** se consulta el anuncio,
   **Entonces** el sistema no lo elimina físicamente ni inventa una nueva fecha de publicación o
   vencimiento.

### Edge Cases

- La vigencia se mide como un período fijo de 15 × 24 horas desde el instante de publicación
  registrado, sin depender de cambios de horario o del número de días del mes.
- Exactamente al cumplirse el instante de vencimiento, el anuncio ya se considera vencido y deja de
  estar disponible en búsqueda y detalle públicos.
- Para mostrar días restantes se redondea hacia arriba cualquier fracción de día; a las 72 horas
  exactas el anuncio pertenece a “Próximos a vencer”.
- La fecha y hora se presenta en hora de Perú e identifica la zona horaria para evitar ambigüedad.
- Un borrador no tiene inicio ni vencimiento de vigencia; iniciar o cancelar una simulación de HU-04
  tampoco inicia el plazo.
- Un anuncio retirado conforme a HU-05 conserva su estado y decisión de retiro; el vencimiento no lo
  vuelve a publicar, no reemplaza su retiro ni reinicia su plazo.
- Un anuncio ya vencido no se reactiva por editar campos, iniciar una simulación, volver a abrirlo o
  consultar su detalle privado.
- Anuncios `DEMO` no son publicaciones administradas por un anunciante y no se incluyen en los
  contadores personales ni en la vigencia de HU-07.
- Los anuncios históricos ya publicados que no tienen una fecha de publicación confiable no reciben
  una fecha inferida ni un vencimiento retroactivo; conservan su disponibilidad existente fuera del
  cómputo de vigencias hasta que exista un inicio de publicación registrado.
- Los cambios de hora local no adelantan ni prolongan el plazo: la hora de Perú solo afecta la
  presentación, no el instante de vencimiento.
- Consultar un anuncio de otra cuenta, incluso si está vencido, no permite leer su estado privado,
  fecha de vencimiento ni datos de vigencia.

## Requirements

### Functional Requirements

- **FR-001**: Cada anuncio de anunciante que pase correctamente a estado publicado MUST iniciar una
  vigencia fija de 15 días desde el instante de esa transición.
- **FR-002**: El sistema MUST registrar de forma inequívoca el instante de publicación y el instante
  de vencimiento de cada anuncio elegible.
- **FR-003**: El instante de vencimiento MUST ser exactamente 15 × 24 horas después del instante de
  publicación registrado; ningún evento ajeno a la publicación puede alterar esa duración.
- **FR-004**: “Mis anuncios” MUST mostrar al propietario la fecha y hora exactas de vencimiento y
  los días restantes de cada anuncio publicado que aún no haya vencido.
- **FR-005**: Los días restantes MUST expresarse como número entero no negativo, redondeado hacia
  arriba mientras quede cualquier fracción del período de 24 horas; al vencer no se mostrarán
  valores negativos.
- **FR-006**: La fecha y hora de vencimiento MUST presentarse en hora de Perú, con formato legible e
  inequívoco.
- **FR-007**: El dashboard del anunciante MUST mostrar un resumen de sus anuncios activos, próximos
  a vencer y vencidos, considerando únicamente anuncios propios.
- **FR-008**: Para el resumen, “activos” MUST identificar publicaciones con más de 72 horas de
  vigencia restante; “próximos a vencer” MUST identificar publicaciones con vigencia restante
  mayor que cero y menor o igual a 72 horas; “vencidos” MUST identificar publicaciones cuyo plazo
  haya terminado. Las categorías del resumen MUST ser mutuamente excluyentes.
- **FR-009**: Al alcanzar o superar el instante de vencimiento, el anuncio MUST dejar de aparecer en
  las búsquedas y MUST tratar su detalle público como no disponible.
- **FR-010**: El propietario MUST conservar acceso privado de solo lectura a cada anuncio vencido,
  su contenido y la fecha de vencimiento.
- **FR-011**: El vencimiento MUST ser automático y MUST actualizar la condición efectiva del anuncio
  sin requerir una acción del anunciante ni una renovación.
- **FR-012**: Los anuncios vencidos MUST permanecer almacenados; vencer MUST NOT equivaler a borrar
  físicamente el anuncio ni sus datos históricos asociados.
- **FR-013**: Los borradores MUST NOT iniciar una vigencia. La cancelación o el abandono de la
  simulación de HU-04 MUST NOT registrar inicio o vencimiento.
- **FR-014**: Un anuncio retirado conforme a HU-05 MUST conservar su estado y metadatos de retiro;
  no iniciará ni reiniciará una vigencia como resultado del retiro.
- **FR-015**: Una vez iniciado el período, cambios de contenido, consultas, errores, operaciones de
  pago o el paso por el dashboard MUST NOT reiniciar, extender ni reemplazar los instantes de
  publicación y vencimiento.
- **FR-016**: Solo el propietario autenticado MUST poder consultar días restantes, fecha de
  vencimiento y resumen privados de sus anuncios; el servidor MUST aplicar la separación por
  propietario en cada consulta privada.
- **FR-017**: La búsqueda y el detalle públicos MUST excluir anuncios vencidos además de anuncios
  que ya sean no públicos por las reglas existentes.
- **FR-018**: Un anuncio vencido MUST NOT volver a ser público por los flujos existentes de edición,
  eliminación, simulación o publicación.
- **FR-019**: HU-07 MUST NOT incluir renovaciones, nueva publicación de anuncios vencidos, cobros
  adicionales ni cambios a las condiciones de pago de HU-04.
- **FR-020**: La incorporación de HU-07 MUST conservar intactos los estados, motivos y auditoría de
  retiro definidos por HU-05; las decisiones de retiro no se convertirán en vencimientos.
- **FR-021**: Los anuncios históricos sin un instante de publicación confiable MUST NOT recibir una
  fecha de inicio o vencimiento inventada ni ser vencidos retroactivamente por una fecha inferida.
- **FR-022**: Los datos del dashboard y de “Mis anuncios” MUST reflejar el vencimiento y sus
  categorías al volver a consultarse, sin mostrar información de otras cuentas.
- **FR-023**: La información de vigencia y los controles asociados MUST ser accesibles con teclado,
  tener etiquetas comprensibles y funcionar en móvil, tableta y escritorio sin desbordamiento
  horizontal.

### Business Rules

- **BR-001 — Duración fija**: Toda publicación de anunciante elegible dura exactamente 15 × 24 horas
  desde el instante exitoso en que pasa a publicado.
- **BR-002 — Inicio único**: El plazo comienza una sola vez al publicar; no comienza al crear un
  borrador, iniciar una simulación o guardar contenido.
- **BR-003 — Límite inclusivo**: El anuncio se considera vencido cuando el instante actual es igual
  o posterior a su instante de vencimiento.
- **BR-004 — Próximo a vencer**: Una publicación aún no vencida con hasta 72 horas restantes,
  incluyendo exactamente 72 horas, se clasifica como próxima a vencer.
- **BR-005 — Categorías de resumen**: “Activos” corresponde a más de 72 horas restantes;
  “próximos a vencer”, a más de cero y hasta 72 horas; “vencidos”, a cero o menos. Cada anuncio
  propio computable pertenece a una sola categoría.
- **BR-006 — Conteo de días**: Mientras el anuncio esté vigente, los días mostrados corresponden al
  número de períodos de 24 horas iniciados que faltan, redondeando hacia arriba; el resultado no
  puede ser menor que cero.
- **BR-007 — Disponibilidad pública**: Un anuncio se muestra públicamente solo mientras siga
  publicado y su instante de vencimiento no haya llegado, además de cumplir las demás reglas
  vigentes de visibilidad.
- **BR-008 — Conservación**: El vencimiento cambia la disponibilidad y clasificación del anuncio,
  no borra el anuncio, su propietario, contenido ni sus fechas históricas.
- **BR-009 — Retiro prevalece**: Si un anuncio fue retirado conforme a HU-05, esa condición y su
  motivo permanecen; el vencimiento no sustituye ni deshace la decisión administrativa.
- **BR-010 — Sin renovación**: HU-07 no ofrece mecanismo para extender o reiniciar el plazo, ni
  para reactivar o republicar un anuncio vencido.
- **BR-011 — Hora de referencia**: El cálculo usa instantes inequívocos; la presentación al
  anunciante usa hora de Perú y no modifica la duración real.
- **BR-012 — Historial sin fecha**: Los anuncios históricos sin fecha confiable de publicación no
  reciben una fecha artificial ni una decisión retroactiva de vencimiento.
- **BR-013 — Alcance de producto**: HU-07 define vencimiento automático como mejora posterior a
  Release 1, sin añadir cobros, renovaciones ni flujos de retiro administrativo.

### Key Entities

- **Anuncio publicado**: publicación de anunciante con propietario, contenido, instante de inicio
  de vigencia y plazo fijo.
- **Vigencia**: intervalo temporal de 15 × 24 horas entre el instante de publicación y el
  vencimiento.
- **Anuncio vencido**: anuncio cuya vigencia terminó; no es público, no se elimina y permanece
  visible para su propietario.
- **Resumen de vigencias**: conteos privados del anunciante para anuncios activos, próximos a
  vencer y vencidos.
- **Anuncio retirado**: anuncio sujeto a la decisión administrativa de HU-05, con estado y auditoría
  que prevalecen frente a la clasificación temporal de vigencia.

## Success Criteria

### Measurable Outcomes

- **SC-001**: El 100% de publicaciones elegibles tiene una fecha de publicación y una fecha de
  vencimiento separadas exactamente por 15 × 24 horas.
- **SC-002**: El 100% de anuncios vencidos deja de aparecer en búsquedas y detalles públicos al
  cumplirse el instante exacto de vencimiento.
- **SC-003**: El 100% de anuncios vencidos permanece visible para su propietario y conserva
  contenido e historial, sin eliminación física.
- **SC-004**: El 100% de anuncios de anunciantes con vigencia computable aparece en exactamente una
  categoría del resumen privado; los límites de 72 horas y vencimiento se clasifican correctamente.
- **SC-005**: El propietario puede identificar los días restantes y la fecha exacta de vencimiento
  de un anuncio vigente en menos de 30 segundos desde “Mis anuncios”.
- **SC-006**: El 100% de borradores, anuncios retirados y publicaciones históricas sin fecha
  confiable evita iniciar o reiniciar indebidamente una vigencia.
- **SC-007**: Ninguna cuenta puede consultar el resumen o datos privados de vigencia pertenecientes
  a otro anunciante.
- **SC-008**: El dashboard y el detalle privado de vigencia son utilizables con teclado y sin
  desbordamiento horizontal en móvil, tableta y escritorio.

## Assumptions

- HU-07 es una mejora posterior a Release 1. La constitución excluye el vencimiento automático de
  Release 1; esta especificación no cambia retroactivamente ese alcance y la implementación
  requiere aprobación y planificación conforme al proceso SDD.
- HU-04 ya registra `published_at` para publicaciones exitosas. Ese instante es la fuente de verdad
  para iniciar los 15 días; HU-07 es responsable de registrar o derivar el instante de vencimiento
  de manera consistente.
- “15 días” significa un período exacto de 360 horas, no 15 cambios de fecha calendario.
- La regla aplica a anuncios publicados por anunciantes. Los anuncios de demostración no pertenecen
  a una cuenta anunciante ni se incluyen en sus contadores.
- Los anuncios históricos que no poseen un `published_at` confiable, incluidos anuncios públicos
  anteriores a HU-04, permanecen sin vencimiento calculable; no se inventan fechas para hacerlos
  caducar.
- “Activos” en el resumen es una categoría separada de “próximos a vencer” y, por tanto, significa
  más de 72 horas de vigencia restante. Los tres contadores no se solapan.
- El tiempo mostrado se expresa en hora de Perú; la precisión de la decisión de vencimiento se basa
  en el instante temporal, no en redondeos de presentación.
- HU-05 conserva su decisión de retiro y sus metadatos. Un anuncio retirado no se convierte en
  vencido como resultado de HU-07 ni puede volver a publicación mediante esta historia.
- La clasificación y visibilidad deben ser correctas al consultar el sistema después del
  vencimiento; la estrategia operativa para evaluar el tiempo queda para el plan técnico.
- HU-07 no define notificaciones, renovación, publicación posterior, cobros adicionales ni
  eliminación permanente de anuncios vencidos.
