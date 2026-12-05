# Modelo de datos — Pago por QR

## `PaymentReceipt`

Un envío de comprobante por intento de publicación. Conserva `id`, `ad_id`, `advertiser_id`,
versión del anuncio, importe fijo de S/ 5 en PEN, número de operación declarado, fecha de envío
y estado `PENDING`, `APPROVED` o `REJECTED`. La imagen privada y su tipo se consultan por separado
de los metadatos del intento.

Una decisión añade ID del revisor y fecha. El rechazo requiere un motivo. La aprobación requiere la
fecha y referencia normalizada del abono verificado en la cuenta receptora. Los estados finales
son inmutables; corregir un envío crea otro intento.

**Restricciones:** un pago pendiente y uno aprobado como máximo por anuncio; un abono verificado
(fecha y referencia) como máximo por aprobación para la cuenta receptora del piloto. Restricciones
en PostgreSQL y bloqueo del anuncio durante el envío o la decisión evitan carreras. Al decidir,
se bloquea primero el anuncio y después el envío, verificando el estado y la versión vigentes.
La aprobación actualiza el anuncio a `PUBLIC`, `published_at` y `expires_at` en la misma
transacción.

## Anuncio y revisor

Se mantiene `Ad.status`: pendiente de pago, en revisión y pago rechazado se derivan del estado
del borrador y su último intento. Un borrador en revisión no se elimina hasta resolver el pago;
un rechazo devuelve la gestión del borrador y permite corregirlo. El revisor es una cuenta
autenticada existente con permiso de pagos concedido por configuración operativa.

Las operaciones de `SimulatedPayment` conservan su significado histórico y no otorgan aprobación
en el flujo comercial. No se modifica la vigencia de los anuncios existentes.

La migración `0019` conserva como pendientes los comprobantes de HU-04.1 que ya estaban guardados.
