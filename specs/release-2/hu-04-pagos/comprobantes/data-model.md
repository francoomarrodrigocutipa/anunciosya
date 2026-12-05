# Modelo de datos — HU-04.1

`payment_receipts` guarda un ID, un único `ad_id`, `advertiser_id`, versión del anuncio,
`operation_reference` de 1 a 64 caracteres, fecha del envío e imagen JPEG de hasta 1 MiB.
El sistema muestra un importe de referencia fijo de S/ 5 en PEN. La tabla contiene solo
evidencias de demostración en esta fase. La imagen es un campo de carga diferida que solo se
consulta desde su ruta privada.

El anuncio conserva `DRAFT`; la interfaz deriva **En revisión** de la existencia de su
comprobante. Un bloqueo de fila del anuncio y la restricción única evitan duplicados.
Las tablas y fechas de las publicaciones previas conservan su significado.
