# Decisiones — HU-04.1

- **QR de texto sin datos de pago.** El QR incluido es escaneable y contiene únicamente un mensaje
  de demostración. Un QR real depende de la cuenta del operador y se configurará con HU-11.
- **Comprobante en PostgreSQL.** Permite validar la persistencia sin un servicio nuevo ni archivos
  públicos. La imagen se obtiene por separado del resumen.
- **Captura acotada.** JSON con Base64 simplifica acotar el cuerpo antes de parsear, incluido el
  envío por partes. Pillow decodifica JPEG/PNG y normaliza a JPEG sin metadatos.
- **Simulación aislada.** Se conserva para las regresiones de publicación en la base de pruebas,
  sin una ruta de simulación habilitada en la aplicación normal.
