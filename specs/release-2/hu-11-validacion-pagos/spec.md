# Especificación: Pago con comprobante y validación manual

**Fecha:** 2026-12-02

**Estado:** Revisión, corrección y publicación implementadas en local.

**Alcance:** HU-11 continúa [HU-04.1](../hu-04-pagos/comprobantes/spec.md), que ya define
por separado el QR ficticio y el envío privado. Para validar la revisión local se conserva el QR
ficticio. La configuración del cobro real queda para una etapa posterior.

## Escenarios y criterios de aceptación

### HU-04.1 — Enviar comprobante de pago (P1)

Como anunciante, quiero ver cómo pagar, enviar el comprobante de mi anuncio y consultar su estado,
para saber cuándo se publicará o qué debo corregir.

**Prueba independiente:** Enviar un comprobante para un borrador propio y verificar que aparece
**En revisión** en «Mis anuncios» y sigue fuera del catálogo público.

1. **Dado** un borrador propio, **cuando** el anunciante inicia el pago, **entonces** ve el importe,
   el QR de la cuenta receptora, el nombre del destinatario que debe verificar en su aplicación y
   las instrucciones para pagar fuera de AnunciosYa. Puede guardar la imagen si está usando el
   mismo teléfono con el que pagará.
2. **Dado** un pago efectuado, **cuando** el anunciante envía una foto válida del comprobante y el
   número de operación, **entonces** el envío queda asociado a su anuncio, aparece **En revisión**
   y el anuncio sigue privado.
3. **Dado** un archivo inválido o un envío fallido, **cuando** se intenta registrar el comprobante,
   **entonces** el anunciante recibe un mensaje para corregirlo o reintentar y el anuncio sigue
   privado.
4. **Dado** un pago rechazado, **cuando** el anunciante consulta su anuncio, **entonces** ve el
   motivo y puede enviar una corrección sin crear otro anuncio ni tener que pagar de nuevo si la
   operación original es válida.

### HU-11 — Validar pagos para publicar anuncios (P1)

Como administrador autorizado, quiero revisar los comprobantes pendientes y cotejarlos con los
abonos de la cuenta receptora, para que solo se publiquen los anuncios cuyo pago confirmé.

**Prueba independiente:** Con dos comprobantes pendientes, cotejar y aprobar uno, rechazar otro con
motivo y comprobar que solo el primero se publica.

1. **Dado** un administrador autenticado, **cuando** abre la lista de pagos pendientes, **entonces**
   puede ver el anuncio asociado, el importe esperado, la referencia y el comprobante privado.
2. **Dado** un pago pendiente, **cuando** el administrador verifica que el destinatario, el importe
   y el número de operación coinciden con un abono recibido y que ese abono no se usó antes, y
   aprueba, **entonces** el sistema registra la aprobación y publica el anuncio en una sola acción.
3. **Dado** un pago que no puede verificarse, **cuando** el administrador lo rechaza, **entonces**
   debe indicar un motivo visible para el anunciante y el anuncio permanece privado.
4. **Dado** un visitante o un anunciante sin el permiso de revisión, **cuando** intenta abrir la
    lista o tomar una decisión, **entonces** no puede acceder ni cambiar el estado de un pago.
5. Una cuenta revisora no puede decidir sobre un pago de su propio anuncio.
6. La cuenta revisora tiene un panel exclusivo de pagos. No puede gestionar anuncios ni acceder
   al perfil de anunciante, incluso si conoce las direcciones privadas.

### Casos límite

- Un segundo envío mientras ya hay un comprobante en revisión no genera otra revisión pendiente.
- Dos aprobaciones simultáneas no duplican una publicación. Un mismo abono no activa dos anuncios.
- Si falla la aprobación o el anuncio ya no es elegible, el sistema no registra un pago aprobado
  sin su publicación.
- Las publicaciones que ya están vigentes conservan su fecha y no requieren un pago retroactivo.
- Si el QR no está configurado, la pantalla informa que el pago no está disponible y no solicita
  al anunciante que pague ni adjunte un comprobante nuevo.

## Requisitos

### Requisitos funcionales

- **RF-01:** Solo el anunciante autenticado puede adjuntar, consultar o corregir un comprobante
  asociado a un anuncio propio. El sistema valida que el archivo sea una imagen admitida.
- **RF-02:** «Mis anuncios» distingue **Pendiente de pago**, **En revisión** y **Pago rechazado**.
  Cada corrección conserva el historial de decisiones y vuelve a poner el pago en revisión.
- **RF-03:** Solo las cuentas autorizadas pueden revisar pagos. El registro público no concede el
  permiso. Cada comprobante es accesible únicamente al propietario del anuncio y a los revisores
  autorizados.
- **RF-04:** Cada decisión registra quién revisó, cuándo y con qué resultado. El rechazo exige un
  motivo; la aprobación exige confirmar el cotejo con el abono recibido.
- **RF-05:** El sistema impide aprobar más de un pago por anuncio o acreditar el mismo abono a
  distintos anuncios. La aprobación, la publicación y el inicio de vigencia se registran juntos.
- **RF-06:** Para los borradores del entorno comercial, solo el pago aprobado habilita la
  publicación. No hay una vía de activación simulada. Los 15 días de vigencia de
  [HU-07](../hu-07-vencimiento/spec.md) empiezan al publicarse. Cualquier visitante sigue
  pudiendo buscar, abrir anuncios publicados y contactar al anunciante sin cuenta.
- **RF-07:** El sistema muestra el QR de cobro proporcionado por el titular de la cuenta receptora
  en el flujo privado de pago, junto al importe, el destinatario y la aplicación compatible. El
  QR se puede sustituir desde la configuración operativa. AnunciosYa no genera el QR de la cuenta.

### Entidades principales

- **Envío de pago:** anuncio asociado, importe esperado, número de operación, comprobante privado
  y estado de revisión.
- **Decisión de revisión:** envío revisado, administrador, fecha, resultado y motivo si se rechaza.

## Criterios de éxito

- **CE-01:** El 100 % de los borradores con pago pendiente, en revisión o rechazado queda fuera de
  los resultados y del detalle público.
- **CE-02:** Cada pago aprobado habilita exactamente un anuncio con una única fecha de publicación.
  Intentar aprobar el mismo abono para otro anuncio no lo hace visible.
- **CE-03:** El anunciante puede identificar el estado de su pago en «Mis anuncios» y, si se
  rechaza, corregirlo desde el mismo anuncio.
- **CE-04:** Ningún comprobante se puede consultar desde el catálogo o desde una cuenta anunciante
  ajena.

## Supuestos y alcance

- El piloto usa un único QR de una cuenta receptora personal, proporcionado por su titular,
  y conserva los S/ 5 de referencia de HU-04. Para probar el flujo local no se necesita el QR
  real. Antes de cobrar se configura el QR real, el nombre del destinatario, la aplicación
  compatible y la cuenta con permiso de revisión.
- Las dos historias se prueban por separado y se habilitan juntas para clientes. El permiso
  administrativo se limita a pagos; la moderación de contenido, la gestión de usuarios, los
  reembolsos y la integración con una pasarela quedan fuera de esta propuesta.
