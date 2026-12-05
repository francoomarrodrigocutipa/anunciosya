# Tareas — HU-04.1

## Preparación

- [x] T001 Alinear el flujo actual y la continuación de HU-11 en `specs/release-2/hu-04-pagos/comprobantes/spec.md` y sus artefactos.

## Base

- [x] T002 Añadir PostgreSQL/Alembic para el comprobante único por anuncio en `backend/app/ads/models.py` y `backend/migrations/versions/0015_payment_receipts.py`.
- [x] T003 Aislar la simulación histórica en `backend/app/ads/router.py` y preparar su entorno de regresión.

## US1 — Enviar comprobante y ver su estado (P1)

**Prueba independiente:** enviar una imagen propia y verificar tras recargar que el anuncio está
en revisión, fuera del catálogo, y el comprobante sigue accesible solo al propietario.

- [x] T004 [US1] Cubrir recepción, autorización, errores, duplicados y catálogo en `backend/tests/integration/test_payment_receipts.py`.
- [x] T005 [US1] Implementar el resumen, validación y consulta en `backend/app/ads/receipt_router.py` y derivar el estado privado en `backend/app/ads/repository.py`.
- [x] T006 [US1] Integrar el panel, el QR ficticio y el formulario en `frontend/src/features/advertiser/PaymentReceiptPage.tsx`.
- [x] T007 [US1] Verificar el flujo con Playwright en `frontend/tests/e2e/advertiser-receipt-flow.spec.ts`.

## Validación final

- [x] T008 Aplicar la migración, ejecutar backend, frontend y navegador y documentar el resultado en `specs/release-2/hu-04-pagos/comprobantes/quickstart.md`.

**Orden:** T001 → T002/T003 → T004–T007 → T008. El escenario de navegador se ejecuta después
de integrar frontend y backend. La validación administrativa pertenece a HU-11.
