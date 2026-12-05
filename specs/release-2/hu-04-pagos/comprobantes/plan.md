# Plan de implementación — HU-04.1

**Especificación:** [HU-04.1](spec.md) · **Alcance aprobado:** envío de comprobante con QR ficticio.

## Resumen

Sustituir la experiencia normal de activación por un formulario de pago de prueba que guarda un
comprobante privado y no publica. Mantener la simulación anterior solo en el entorno de pruebas
para verificar la compatibilidad de HU-04 original y las historias que necesitan anuncios públicos.

## Contexto y constitución

FastAPI, SQLAlchemy, PostgreSQL/Alembic y React/TypeScript. Reutilizar la sesión, CSRF, permisos por
propietario, diseño del panel y bloqueo de filas. Guardar los comprobantes en PostgreSQL para
persistir al reiniciar la aplicación; no añadirlos al directorio público. El catálogo anónimo sigue
siendo el mismo. Verificar privacidad, errores, duplicados, migración y uso en navegador.

## Diseño

1. Añadir un envío de prueba único por anuncio en `backend/app/ads/models.py` y migración `0015`.
2. Añadir rutas privadas de resumen, carga y consulta en `backend/app/ads/receipt_router.py`.
   Acotar el cuerpo antes de parsearlo, verificar el contenido y recodificar la imagen sin
   metadatos. Usar un indicador derivado de la existencia del envío en el panel privado.
3. Bloquear mutaciones incompatibles y aislar las antiguas rutas de simulación en `test`.
4. Reutilizar `/anunciante/anuncios/:id/activar` para el nuevo formulario. Mostrar el QR de
   texto ficticio y el estado, con acceso a la imagen para su propietario.
5. Validar con pytest, Vitest y Playwright. La [guía](quickstart.md) describe la prueba manual.

El [modelo](data-model.md), el [contrato](contracts/receipts.md) y las [decisiones](research.md)
detallan el alcance técnico. La aprobación de pagos reales queda en HU-11.
