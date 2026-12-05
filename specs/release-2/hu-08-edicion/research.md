# Research: HU-08 Edición de anuncios

## Decision 1: Actualización completa mediante PUT

**Decision**: Usar `PUT /api/v1/advertiser/ads/{ad_id}` con todos los campos editables.

**Rationale**: El formulario carga y guarda una representación completa. Los campos obligatorios y
la regla de contacto pueden validarse exactamente igual que en creación, sin distinguir entre
campo omitido y campo que se desea vaciar.

**Alternatives considered**:

- `PATCH`: descartado porque añade semántica de actualización parcial y combinaciones de
  validación que HU-08 no necesita.
- `POST /{id}/edit`: descartado por no representar de forma REST la actualización del recurso.

## Decision 2: Reutilizar la validación de creación

**Decision**: Definir `AdUpdateRequest` a partir de `AdCreateRequest` y añadir solo
`expected_updated_at`; compartir también la validación de ubicación en el servicio.

**Rationale**: Título, descripción, categoría, ubicación y contacto tienen reglas idénticas en
HU-02 y HU-08. Pydantic ya normaliza espacios, teléfono y correo, mientras
`LocationRepository` ya comprueba departamento y provincia.

**Alternatives considered**:

- Copiar validadores en un esquema nuevo: descartado por riesgo de divergencia.
- Confiar solo en validaciones HTML: descartado porque los límites deben aplicarse en la API.

## Decision 3: Autorización propietaria y estado en el servicio

**Decision**: Cargar para actualización una fila `ADVERTISER` limitada por `id` y anunciante de la
sesión. Después de adquirir bloqueo, exigir `DRAFT`.

**Rationale**: Evita IDOR, no confía en valores del cliente y vuelve atómicas las comprobaciones de
propiedad, estado y escritura. El dueño de un anuncio público puede recibir un rechazo específico,
mientras un anuncio ajeno, demo o inexistente produce la misma respuesta no disponible.

**Alternatives considered**:

- Comprobar propiedad únicamente en React: descartado por inseguro.
- Consultar por ID y comparar propietario después: descartado porque facilita errores de
  enumeración y amplía la exposición innecesaria.
- Incluir `status = DRAFT` en la única consulta y responder siempre `404`: seguro, pero no permite
  explicar al propietario que su anuncio ya no es editable.

## Decision 4: Concurrencia optimista con updated_at

**Decision**: Enviar el `updated_at` cargado como `expected_updated_at`, bloquear la fila y
compararlo antes de asignar cambios. Un desacuerdo produce `409 edit_conflict`.

**Rationale**: Cumple la prohibición de sobrescribir silenciosamente y reutiliza una columna ya
existente. El bloqueo también evita que estado o contenido cambien entre comprobación y escritura.

**Alternatives considered**:

- Añadir una columna entera `version`: buena opción a largo plazo, pero requiere una migración
  innecesaria para este alcance.
- “Último guardado gana”: descartado por contradecir FR-013.
- ETag/`If-Match`: estándar HTTP válido, pero exige introducir y propagar cabeceras nuevas en GET y
  PUT; el token explícito encaja mejor con el contrato actual basado en JSON.

## Decision 5: Sin cambios de base de datos

**Decision**: Reutilizar la tabla `ads` y sus restricciones actuales.

**Rationale**: Ya existen estados, propiedad, procedencia, campos editables, claves de ubicación,
contacto y marcas temporales. La actualización no necesita historial, moderación ni nueva entidad.

**Alternatives considered**:

- Tabla de revisiones o auditoría: fuera de HU-08 y de los límites actuales.
- Nuevo estado “EDITING”: innecesario; abrir un formulario no cambia el ciclo de vida.

## Decision 6: Un solo formulario React configurable

**Decision**: Generalizar `AdForm` con valores iniciales, textos de acción y cancelación, conservando
`LocationSelect`, `ContactFields` y `FieldErrorSummary`.

**Rationale**: Mantiene una única experiencia y las mismas restricciones de creación. La página de
edición aporta carga, navegación y tratamiento de errores, no un formulario duplicado.

**Alternatives considered**:

- Copiar `AdForm` a `EditAdForm`: descartado por duplicación.
- Convertir inmediatamente todo el formulario a una biblioteca nueva: descartado por introducir
  dependencia y refactor fuera de alcance.

## Decision 7: Reutilizar el GET privado existente

**Decision**: `EditAdPage` precarga con `GET /advertiser/ads/{ad_id}` y renderiza el formulario solo
si el estado devuelto es `DRAFT`.

**Rationale**: El endpoint ya valida sesión y propiedad y devuelve todos los campos necesarios.
Mantener su semántica preserva compatibilidad para consultar anuncios propios públicos.
El `PUT` vuelve a verificar estado bajo transacción, por lo que la decisión de UI no concede
permisos.

**Alternatives considered**:

- Añadir `GET /{id}/edit`: descartado porque duplicaría la representación privada.
- Cambiar el GET existente para ocultar anuncios públicos propios: descartado por posible regresión
  y porque leer un anuncio propio no equivale a editarlo.

## Decision 8: Borradores de E2E aislados

**Decision**: Crear el borrador requerido por el recorrido E2E mediante una fixture exclusiva de la
base `_test`.

**Rationale**: HU-02 implementada crea anuncios públicos. Cambiarla o introducir borradores en el
seed de producto sería una modificación de comportamiento no autorizada.

**Alternatives considered**:

- Cambiar creación para producir borradores: descartado por incompatibilidad con HU-02.
- Convertir anuncios reales desde la interfaz: no existe una transición autorizada para ello.
- Añadir una ruta HTTP de prueba a la aplicación: descartado por aumentar superficie innecesaria.
