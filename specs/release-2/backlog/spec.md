# Backlog actualizado — Release 2 de AnunciosYa

**Fuente**: Tabla 3 del backlog actualizado y alcance acordado para el MVP.

## Historias principales del MVP

El alcance documentado incluye **10 historias principales**:

| Release | Historias principales |
| --- | --- |
| 1 (4) | [HU-01 — Roles y autenticación](../../release-1/hu-01-roles-autenticacion/spec.md), [HU-02 — Creación de anuncios](../../release-1/hu-02-publicacion/spec.md), [HU-03 — Búsqueda pública](../../release-1/hu-03-busqueda/spec.md), [HU-06 — Detalle y contacto](../../release-1/hu-06-detalles-contacto/spec.md) |
| 2 (6) | [HU-04 — Pago y publicación](../hu-04-pagos/spec.md), [HU-07 — Vigencia](../hu-07-vencimiento/spec.md), [HU-08 — Edición](../hu-08-edicion/spec.md), [HU-09 — Eliminación y retiro](../hu-09-eliminacion/spec.md), [HU-10 — Perfil](../hu-10-perfil/spec.md), [HU-11 — Validación de pagos](../hu-11-validacion-pagos/spec.md) |

**HU-05 — Administración general** queda fuera del MVP; se conserva el salto en la numeración.
Las historias con sufijo `.1` amplían una historia principal y no incrementan el total.

## Incremento implementado y criterios de aceptación

### HU-04 — Pago simulado y publicación

**Prioridad:** Alta (1.º) · **Origen:** Backlog pendiente · **Impacto/esfuerzo:** Alto/medio.

Flujo histórico conservado para pruebas: confirmar el pago simulado de S/ 5 publicaba el
anuncio; cancelar lo mantenía privado. La pantalla actual usa
[HU-04.1 — Envío de comprobante de prueba](../hu-04-pagos/comprobantes/spec.md).

### HU-07 — Vigencia de los anuncios

**Prioridad:** Alta (2.º) · **Origen:** Backlog pendiente · **Impacto/esfuerzo:** Alto/medio.

Como anunciante, quiero que mis publicaciones duren 15 días y ver los días restantes. Al cumplirse las 360 horas desde la publicación, el anuncio desaparece de la búsqueda y del detalle público, y sigue disponible en el historial privado. Véase [HU-07](../hu-07-vencimiento/spec.md).

### HU-03.1 — Búsqueda por palabras clave

**Prioridad:** Alta (3.º) · **Origen:** Ambos equipos · **Impacto/esfuerzo:** Alto/medio.
Extiende [HU-03 — Búsqueda pública](../../release-1/hu-03-busqueda/spec.md).

Como visitante, quiero buscar por palabras clave y combinar esa búsqueda con ubicación y categoría para encontrar oportunidades.

- Cada palabra escrita debe aparecer en el título o la descripción. Mayúsculas y tildes vocálicas no cambian las coincidencias. La búsqueda vacía muestra los resultados normales con los filtros elegidos.
- Al aplicar o limpiar criterios se vuelve a la primera página. La consulta y los filtros se conservan al paginar o regresar desde un detalle.
- Los borradores, retirados y vencidos no se muestran, aunque coincidan. Si nada coincide se ofrece limpiar la búsqueda.

### HU-06.1 — Contacto por WhatsApp, teléfono o correo

**Prioridad:** Alta (4.º) · **Origen:** Ambos equipos · **Impacto/esfuerzo:** Alto/bajo.
Extiende [HU-06 — Detalle y contacto](../../release-1/hu-06-detalles-contacto/spec.md).

Como visitante, quiero elegir un medio de contacto disponible en el detalle sin iniciar sesión.

- Si hay un número internacional en formato compatible, o un celular peruano de nueve dígitos que empieza por 9, el teléfono visible abre directamente el chat de WhatsApp. La apertura no garantiza que el número esté registrado en ese servicio.
- Si no se puede determinar un número compatible, el teléfono se muestra como texto. Se conserva el enlace de correo. No hay botón de llamada ni postulación interna.

### HU-01.1 — Ayuda de contraseña en el registro

**Prioridad:** Alta (5.º) · **Origen:** Ambos equipos · **Impacto/esfuerzo:** Medio/bajo.
Extiende [HU-01 — Registro e inicio de sesión](../../release-1/hu-01-roles-autenticacion/spec.md).

Como anunciante, quiero poder revisar mi contraseña y saber qué requisitos cumple mientras escribo para evitar errores al registrarme.

- La contraseña se oculta inicialmente. La persona puede mostrarla y volver a ocultarla con teclado sin perder lo escrito.
- El registro indica en tiempo real si se cumple cada condición: entre 8 y 128 caracteres, al menos una letra y al menos un dígito decimal. La validación al registrar sigue siendo obligatoria.
- El acceso opcional con Google se mantiene como una decisión posterior al backlog original, independiente del registro por correo.

### HU-02.1 — Creación por pantallas y guardado manual del anuncio

**Prioridad:** Alta (6.º) · **Origen:** Ambos equipos · **Impacto/esfuerzo:** Alto/bajo.
Extiende [HU-02 — Creación de anuncios](../../release-1/hu-02-publicacion/spec.md).

Como anunciante, quiero completar el anuncio por pantallas, revisar lo ingresado y guardarlo cuando esté listo.

- La creación muestra una pantalla a la vez: información principal, ubicación y contacto,
  sin números de paso ni barra de progreso. **Continuar** valida la pantalla actual y **Atrás**
  conserva lo escrito y lo elegido.
- En la última pantalla se puede elegir un contacto guardado o agregar uno con teléfono,
  correo o ambos. Solo **Guardar borrador** crea un anuncio privado.

## Criterios de éxito

- Una búsqueda de dos palabras puede combinarse con un filtro sin perder los criterios al paginar o volver del detalle.
- Cada anuncio ofrece los medios de contacto que pueden construirse con sus datos públicos.
- Las tres condiciones de contraseña reaccionan a la escritura, y el resultado del registro respeta las mismas reglas.
- En móvil, tableta y escritorio se puede recorrer las tres pantallas con teclado y guardar el borrador.

La recuperación de contraseña y el guardado automático quedan fuera de esta actualización.

## Propuesta para el MVP comercial

- **[HU-04.1 — Enviar comprobante de pago](../hu-04-pagos/comprobantes/spec.md):**
  implementada. Muestra un QR ficticio y guarda un comprobante de prueba para consultar su estado.
- **[HU-11 — Validar pagos para publicar anuncios](../hu-11-validacion-pagos/spec.md#hu-11--validar-pagos-para-publicar-anuncios-p1):**
  implementada en local. Un administrador coteja el abono recibido y aprueba o rechaza el pago. La aprobación
  publica el anuncio y da inicio a su vigencia.

El cobro comercial se mantiene pendiente de la configuración del QR real.
Los visitantes siguen usando el catálogo sin cuenta.
