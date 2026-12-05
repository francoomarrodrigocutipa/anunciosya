# Decisiones técnicas — Pago por QR

## QR configurado por el operador

- **Decisión:** cargar un PNG proporcionado por el titular, con nombre del destinatario e
  indicación de la app compatible. En local se usa un archivo de prueba; en Render se provisiona
  el archivo de configuración fuera de Git. El anunciante puede guardar el QR desde su pantalla.
- **Motivo:** se usa el QR emitido por la cuenta real y no se necesita una API del proveedor.
- **Alternativas:** generar un QR de pago requiere conocer el formato del proveedor; un enlace
  externo por sí solo no cubre el flujo acordado.

## Comprobantes privados

- **Decisión:** aceptar JPEG y PNG, limitar la solicitud y el tamaño decodificado, volver a
  codificar la imagen para quitar metadatos y guardar una copia de hasta 1 MiB en PostgreSQL.
  Servir la imagen mediante una ruta autorizada, distinta de los listados de pagos.
- **Motivo:** reduce exposición de datos y permite que la evidencia sobreviva al despliegue
  en Render sin sumar un servicio de almacenamiento para el piloto.
- **Alternativas:** el disco temporal de Render no garantiza persistencia. Un almacén de objetos
  privado sería una opción si el volumen supera el del piloto.

## Permiso y transacción de aprobación

- **Decisión:** habilitar revisores mediante identificadores de cuenta configurados fuera del
  registro público. Cerrar cada revisión y publicar dentro de la misma transacción. Identificar
  un abono por la fecha y referencia que el revisor coteja en la cuenta receptora.
- **Motivo:** reutiliza la sesión actual sin revivir la administración general. Una restricción
  de unicidad por abono aprobado protege incluso si llegan dos decisiones simultáneamente.
- **Alternativas:** el permiso por correo depende de un atributo que el público puede registrar;
  el identificador de cuenta asignado por el servidor evita esa dependencia.
