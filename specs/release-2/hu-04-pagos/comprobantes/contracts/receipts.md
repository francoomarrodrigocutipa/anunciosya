# Contrato privado — HU-04.1

Prefijo: `/api/v1/advertiser/ads/{ad_id}/payment-receipt`. Todas las operaciones requieren
una sesión válida del propietario.

| Método | Resultado |
| --- | --- |
| `GET` | `200`: `ad` (ID, título, versión), `mode` (`receipt` o `simulation` solo en pruebas), importe, moneda y `receipt` (ID, referencia, fecha; nulo antes de enviar). |
| `POST` | `201`: resumen actualizado. Requiere CSRF y JSON con `operation_reference`, `expected_updated_at` e `image_base64`. Cuerpo máximo de 3 MiB; imagen JPEG o PNG de hasta 2 MiB y 12 megapíxeles. |
| `GET /image` | `200`: JPEG del comprobante propio, sin caché. |

Errores: `401` sin sesión, `403` por CSRF, `404` para anuncio/comprobante ajeno o inexistente,
`409` por estado, duplicado o versión distinta, `413` si excede el tamaño y `422` para datos
o imagen inválidos. El listado privado añade `payment_in_review`.
