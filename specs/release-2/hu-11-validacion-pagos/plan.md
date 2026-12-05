# Plan de implementación: Pago por QR y revisión de comprobantes

**Feature:** `hu-11-validacion-pagos` · **Fecha:** 2026-12-02 · **Estado:** implementada en local; cobro real diferido.

**Especificación:** [HU-04.1 y HU-11](spec.md)

**Base:** el [primer incremento](../hu-04-pagos/comprobantes/plan.md) cubre el QR ficticio y
el comprobante. Esta continuación añade la revisión y conserva el QR ficticio para pruebas.

## Resumen

El anunciante adjunta una imagen y recibe un estado de revisión. El revisor coteja la referencia
con el abono e indica si aprueba o rechaza. Una aprobación válida publica el anuncio e inicia
sus 15 días de vigencia. El flujo local se prueba con comprobantes ficticios.

## Contexto técnico

- FastAPI y SQLAlchemy en `backend/app/`; React, TypeScript y Tailwind en `frontend/src/`.
- PostgreSQL con Alembic para persistir la evidencia privada y el resultado. Render sirve
  la aplicación y Supabase conserva los datos sin depender del disco local del contenedor.
- Pytest sobre PostgreSQL para transacciones y autorización; Vitest y Playwright para el
  formulario de pago, la revisión y la visibilidad sin cuenta.

## Diseño y orden de implementación

1. **API del anunciante.** Validar y guardar cada comprobante, vincularlo al borrador propio y
   exponer su estado en «Mis anuncios». Admitir correcciones tras un rechazo, conservando el
   intento anterior mientras exista el anuncio.
2. **Revisión y publicación.** Autorizar una cuenta existente por su identificador interno y
   añadir una lista privada de pagos pendientes. Reutilizar la fecha de publicación y la regla
   de vigencia de anuncios. Bloquear edición y eliminación mientras se resuelve un pago
   pendiente; impedir pagos y decisiones duplicados en PostgreSQL.
3. **Integración y verificación.** Añadir la pantalla de pago y el panel de revisión. Limitar
   las rutas y el servicio de simulación a las pruebas. Preservar publicaciones y vencimientos
   existentes. Probar con el QR ficticio, sin mover dinero. La configuración del QR de cobro y
   el aviso cuando no esté disponible quedan para habilitar el flujo comercial.

## Revisión de la constitución

- **Alcance:** el flujo pertenece a Release 2 y requiere aprobación de la especificación y
  del plan antes de implementar. No devuelve la administración general ni requiere una cuenta
  para consultar el catálogo.
- **Privacidad:** sesión y autorización por operación, CSRF en mutaciones y comprobantes fuera
  del catálogo y de los archivos públicos. El QR propio se configura fuera de Git.
- **Arquitectura:** contrato REST en el módulo de anuncios; frontend separado mediante su cliente
  actual. La migración no reinterpreta pagos simulados como cobros reales.
- **Verificación:** probar límites de imagen, visitas anónimas, propietarios ajenos, permisos de
  revisión, aprobación/rechazo, duplicados concurrentes, vigencia y simulación deshabilitada en
  producción. Revisar uso con teclado y en escritorio, móvil y tableta.

## Artefactos

- [Decisiones técnicas](research.md)
- [Modelo de datos](data-model.md)
- [Contrato REST](contracts/manual-payments.md)
- [Guía de validación](quickstart.md)
