# Contrato REST — Comprobantes y revisión manual

Todas las rutas están bajo `/api/v1`. Las mutaciones requieren la cabecera CSRF del cliente
actual. Los errores mantienen el formato de AnunciosYa.

| Método y ruta | Permiso | Resultado |
| --- | --- | --- |
| `GET /advertiser/ads/{ad_id}/payment-receipt` | Propietario | Estado del intento más reciente, anuncio e importe. |
| `POST /advertiser/ads/{ad_id}/payment-receipt` | Propietario | `201`; recibe `operation_reference`, `expected_updated_at` e `image_base64` en JSON. El anuncio sigue privado. |
| `GET /advertiser/ads/{ad_id}/payment-receipt/image` | Propietario | Imagen privada del intento más reciente o de `receipt_id`, si se indica. |
| `GET /payment-reviews` | Revisor | Lista paginada por `status` (`PENDING` por defecto, `APPROVED` o `REJECTED`) con anuncio, importe, referencia y fecha de envío. |
| `GET /payment-reviews/{receipt_id}` | Revisor | Detalle del envío y su decisión, si ya se revisó. |
| `GET /payment-reviews/{receipt_id}/receipt` | Revisor | Imagen privada para revisión. |
| `POST /payment-reviews/{receipt_id}/decision` | Revisor ajeno al anuncio | Con `status: REJECTED` exige `reason`; con `status: APPROVED` exige `verified_reference` y `verified_payment_date` (`AAAA-MM-DD`). Devuelve el resultado de la decisión. |

La vista privada de «Mis anuncios» identifica el estado y, si fue rechazado, el motivo. Las
imágenes se sirven sin caché compartida. Los resultados incluyen `401` sin sesión, `403` sin
permiso de revisión o CSRF, `404` ante anuncio o comprobante ajeno, `409` cuando el estado
impide la operación o se repite un abono, `413` para tamaño excesivo y `422` para datos o
imágenes inválidos. Las rutas de simulación solo están habilitadas para pruebas aisladas. El QR
ficticio se sirve desde el frontend; el QR de cobro queda pendiente.
