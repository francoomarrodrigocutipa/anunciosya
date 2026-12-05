# Verificación — HU-04.1

1. Ejecutar `npm run dev`, iniciar sesión y guardar un borrador.
2. Abrir **Enviar comprobante**. Descargar o escanear el QR y verificar que muestra texto de
   demostración. No transferir dinero.
3. Adjuntar un JPEG o PNG de prueba, introducir una referencia y enviar. Recargar el panel:
   el anuncio figura **En revisión**. Abrir el comprobante desde el mismo anuncio.
4. Abrir el catálogo y el detalle del anuncio en una sesión anónima; el borrador no se muestra.
5. Ejecutar las pruebas de backend, frontend y el escenario Playwright del comprobante.
   Las regresiones de la simulación se ejecutan de forma aislada en `test`.

## Resultado local

- Migración `0015` aplicada; `alembic check` sin cambios pendientes.
- Backend: 173 pruebas y análisis de Ruff aprobados. Frontend: 63 pruebas, verificación de tipos
  y compilación aprobadas.
- Navegador: 27 pruebas aprobadas. El envío se comprobó en escritorio, móvil y tableta;
  el comprobante se conserva, el anuncio sigue privado y otra cuenta no puede acceder.
- El QR se renderizó y un lector independiente confirmó que contiene solo el texto
  `AnunciosYa DEMOSTRACION. No realizar transferencias.`
