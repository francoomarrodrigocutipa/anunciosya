# Guía de validación — Pago por QR

Usar dos cuentas distintas: una envía el comprobante y otra lo revisa. El QR integrado es ficticio.

1. Aplicar `uv run alembic upgrade head` desde `backend/` e iniciar la app con `npm run dev`
   desde la raíz. Registrar o elegir la cuenta revisora y obtener su `id` en la respuesta
   privada de `GET /api/v1/auth/me` con esa cuenta.
2. Agregar `ANUNCIOSYA_PAYMENT_REVIEWER_IDS=["UUID-DE-LA-CUENTA"]` en `backend/.env`.
   Reiniciar el backend y volver a iniciar sesión. La cuenta revisora abre directamente
   `/revision/pagos` y no tiene acceso al panel de anuncios ni al perfil de anunciante.
3. Crear un borrador como anunciante. Abrir el pago, comprobar S/ 5, el QR y su descarga en
   móvil. Enviar un comprobante JPEG o PNG con la referencia; confirmar **En revisión**.
   Verificar desde otra sesión que el detalle y la búsqueda públicos no muestran el anuncio.
4. Como revisor, abrir el comprobante y rechazarlo con un motivo. Como anunciante, comprobar el
   motivo y reenviar. Para aprobar, usar como fecha del abono una fecha de prueba hasta hoy,
   escribir la referencia del envío y confirmar el cotejo. Comprobar un solo anuncio público
   y 15 días de vigencia desde la aprobación.
5. Verificar que otra cuenta no puede acceder al comprobante o a la revisión. Intentar aprobar
   la misma referencia verificada para dos anuncios y comprobar que solo uno se publica.
6. Ejecutar `uv run pytest -q` y `uv run alembic check` en `backend/`, y `npm test`,
   `npm run build` y `npm run test:e2e` en `frontend/`.

La prueba unitaria y E2E utiliza una cuenta revisora de prueba configurada en su propia base.
El QR real y los datos del destinatario se añadirán antes de habilitar el cobro comercial.
