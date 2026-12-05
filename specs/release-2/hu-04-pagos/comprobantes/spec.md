# HU-04.1 — Enviar el comprobante de pago

**Estado:** Implementada y verificada en local.

**Alcance:** implementar primero la experiencia del anunciante de [HU-04](../spec.md). La revisión
del abono y la publicación se completarán en [HU-11](../../hu-11-validacion-pagos/spec.md).

## Historia y aceptación (P1)

Como anunciante, quiero encontrar las instrucciones de pago, adjuntar un comprobante y consultar
su estado, para que mi anuncio pueda pasar a revisión.

1. Al abrir el pago de un borrador propio, veo **S/ 5** como importe de referencia y un QR
   escaneable de demostración, marcado como ficticio. Al escanearlo obtengo un texto de prueba,
   sin destinatario de pago. Puedo descargarlo.
2. Al enviar un comprobante JPEG o PNG válido y un número de operación, veo **En revisión** en
   la pantalla de pago y en «Mis anuncios», incluso tras recargar. Puedo abrir mi comprobante.
3. Si falta un dato o el archivo es inválido, recibo un mensaje y puedo reintentar. Otro
   anunciante y los visitantes no pueden consultar ni modificar el envío. El catálogo continúa
   disponible sin cuenta, pero ese anuncio sigue privado.
4. Si el envío se repite o coincide con otro, se guarda como máximo un comprobante por borrador.
   Durante la revisión no se puede editar, eliminar ni publicar el anuncio desde el panel
   anunciante. La simulación histórica no es una vía de publicación en la aplicación normal.

**Prueba independiente:** crear un borrador, descargar el QR, enviar una imagen de prueba,
recargar «Mis anuncios» y comprobar que el anuncio sigue fuera del catálogo y su detalle público.

## Requisitos

- **RF-01:** El QR es ficticio y la pantalla indica que no debe efectuarse una transferencia.
- **RF-02:** Se guarda el envío de prueba con el anuncio, el anunciante, la referencia y la imagen
  privada. El importe y la moneda los fija el sistema. La fecha de publicación no cambia.
- **RF-03:** Solo el propietario autenticado puede abrir sus instrucciones, enviar o consultar su
  comprobante. Los clientes no pueden marcarlo como aprobado.
- **RF-04:** Una validación fallida deja el borrador disponible para reintentar. Se rechazan las
  imágenes que no sean JPEG o PNG legibles o que excedan los límites del formulario.
- **RF-05:** El estado de revisión y la evidencia persisten al volver al panel. Los datos de la
  aplicación pública y las publicaciones previas conservan su estado y su vigencia.

## Resultado medible

- Dos envíos del mismo anuncio producen un solo comprobante. Ningún borrador con comprobante de
  prueba aparece en búsqueda ni en el detalle público.
- El propietario puede completar el formulario y comprobar el estado desde móvil y escritorio.

## Alcance posterior

No se usa una cuenta real ni se pide dinero. HU-11 añade el QR de cobro, la gestión de intentos
rechazados, la validación por un revisor y la publicación tras su aprobación.
