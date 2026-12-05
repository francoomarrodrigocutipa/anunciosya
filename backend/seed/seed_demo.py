import asyncio
from collections.abc import Iterable
from typing import Any

from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.models import Ad, AdSource, AdStatus
from app.database.session import SessionFactory
from app.locations.models import Department, Province
from seed.location_catalog import DEPARTMENTS, LOCATION_IDS, PROVINCES, stable_id

DEMO_NOTICE = "Anuncio de demostración: ubicación y condiciones ilustrativas."

# category, slug, price in soles, title, description, location
AD_SPECS = [
    (
        "LABORAL",
        "mozo-restaurante",
        1350,
        "Se busca mozo para restaurante",
        "Un restaurante familiar busca una persona para atender el salón durante el servicio "
        "de almuerzo. El trabajo incluye recibir a los clientes, tomar pedidos, coordinar con "
        "cocina y dejar las mesas preparadas para el siguiente servicio.\n\n"
        "El turno habitual es de 11:00 a. m. a 8:00 p. m., con pausa para almorzar y un descanso "
        "semanal rotativo. Se incluye almuerzo. Se valora experiencia previa en atención "
        "al público. Para postular, comparte tu experiencia y disponibilidad.\n\n"
        "Zona de trabajo: avenida Petit Thouars, cerca del cruce con la avenida Cuba, Lince.",
        "lima",
    ),
    (
        "LABORAL",
        "cuidador-hotel",
        1450,
        "Cuidador para hotel pequeño",
        "Hospedaje pequeño busca encargado para el turno nocturno. La persona recibirá a los "
        "huéspedes con llegada programada, controlará el ingreso y registrará las incidencias "
        "para entregarlas al personal de la mañana.\n\n"
        "Horario de 10:00 p. m. a 6:00 a. m., con descanso rotativo y remuneración mensual. "
        "Se requiere disponibilidad para el turno completo y dos referencias laborales. "
        "La entrevista se coordina durante el día.\n\n"
        "Referencia del hospedaje: jirón 28 de Julio, a una cuadra de la Plaza de Armas de Camaná.",
        "camana",
    ),
    (
        "LABORAL",
        "administrador",
        3200,
        "Administrador para empresa de transporte",
        "Empresa de transporte regional busca un administrador para coordinar su operación "
        "diaria. Tendrá a cargo la programación de unidades, el seguimiento del mantenimiento "
        "y el control de gastos de combustible, peajes y viáticos.\n\n"
        "Requisitos: título en Administración o carrera afín, dos años de experiencia en "
        "operaciones y manejo de hojas de cálculo. El puesto es presencial, de lunes a viernes "
        "y sábados por la mañana. Indica tu experiencia gestionando equipos o flotas en el CV.\n\n"
        "Oficina operativa: avenida Parra, cerca del cruce con avenida Salaverry, Arequipa.",
        "arequipa",
    ),
    (
        "LABORAL",
        "economista",
        4000,
        "Economista para proyecto regional",
        "Proyecto de desarrollo territorial requiere un economista colegiado para estimar "
        "costos, revisar la ejecución presupuestal y preparar informes mensuales con "
        "indicadores de avance. El trabajo combina análisis en oficina con salidas coordinadas "
        "a campo dentro de la provincia.\n\n"
        "Se solicita experiencia en proyectos públicos o sociales y dominio de Excel. "
        "La contratación inicial es por tres meses. Envía tu CV y un resumen de los proyectos "
        "en los que has participado.\n\n"
        "Punto de trabajo: jirón 28 de Julio, cerca de la Plaza Mayor de Ayacucho, Huamanga.",
        "huamanga",
    ),
    (
        "LABORAL",
        "cajero",
        1250,
        "Cajero para minimarket",
        "Minimarket de barrio necesita personal para cobrar compras en efectivo, con tarjeta "
        "o pago digital, emitir comprobantes y realizar el arqueo al cierre. En horas de menor "
        "afluencia también se apoya con la reposición de productos de caja.\n\n"
        "Se ofrecen turnos rotativos de mañana y tarde. Se valora haber usado un POS y tener "
        "experiencia de atención al público. Indica desde cuándo puedes comenzar y qué turnos "
        "puedes cubrir.\n\n"
        "Zona de trabajo: avenida Chancay, cerca del cruce con avenida Circunvalación, Huaral.",
        "huaral",
    ),
    (
        "LABORAL",
        "ayudante-cocina",
        1300,
        "Ayudante de cocina",
        "Cafetería busca ayudante para el servicio de desayunos. Las tareas incluyen lavar y "
        "porcionar insumos, preparar sándwiches y bebidas sencillas y dejar limpia la estación "
        "al finalizar el turno.\n\n"
        "Horario de 6:30 a. m. a 2:30 p. m., de lunes a sábado. La primera semana incluye "
        "capacitación en recetas y manipulación de alimentos. Se valora experiencia en cocina "
        "o panadería; lo indispensable es la puntualidad y el orden.\n\n"
        "Referencia del local: jirón Bellido, cerca del Mercado Carlos F. Vivanco, Ayacucho.",
        "huamanga",
    ),
    (
        "LABORAL",
        "conductor-reparto",
        1700,
        "Conductor para reparto local",
        "Distribuidora de abarrotes busca conductor para repartir pedidos a comercios de Lima "
        "Metropolitana. La empresa proporciona la unidad. El conductor revisa la mercadería "
        "al salir, entrega las guías y devuelve las constancias firmadas al cierre de ruta.\n\n"
        "Jornada completa de lunes a sábado. Se requiere licencia vigente adecuada para el "
        "vehículo, un año de experiencia en reparto y manejo de aplicaciones de navegación. "
        "Al postular, indica tu categoría de brevete y las zonas que conoces.\n\n"
        "Salida de ruta: entorno de las avenidas Argentina y Universitaria, Lima.",
        "lima",
    ),
    (
        "LABORAL",
        "recepcionista",
        1450,
        "Recepcionista para hospedaje",
        "Hospedaje turístico necesita recepcionista para confirmar reservas, registrar entradas "
        "y salidas, responder consultas por teléfono y dejar actualizado el reporte de ocupación "
        "para el siguiente turno.\n\n"
        "Hay turnos de mañana y tarde, incluidos fines de semana según rol. Se requiere manejo "
        "básico de computadora y trato cordial con visitantes. Se valora experiencia en hotelería "
        "o inglés conversacional. Envía tu CV e indica los turnos que puedes cubrir.\n\n"
        "Entrevista: jirón Asamblea, a dos cuadras de la Plaza Mayor de Ayacucho.",
        "huamanga",
    ),
    (
        "LABORAL",
        "tecnico-electricista",
        2300,
        "Técnico electricista para mantenimiento",
        "Empresa de mantenimiento busca técnico electricista para atender locales comerciales. "
        "El puesto incluye inspecciones preventivas, diagnóstico de fallas en circuitos de "
        "baja tensión y registro de los trabajos en órdenes de servicio.\n\n"
        "Se requiere formación técnica y experiencia comprobable en tableros e instalaciones "
        "comerciales. Jornada de lunes a sábado, con visitas coordinadas y equipo de protección "
        "proporcionado por la empresa. Envía tu CV con referencias de trabajos similares.\n\n"
        "Base operativa: avenida Dolores, cerca del cruce con avenida Estados Unidos, "
        "José Luis Bustamante y Rivero, Arequipa.",
        "arequipa",
    ),
    (
        "LABORAL",
        "vendedor-tienda",
        1250,
        "Vendedor para tienda de ropa",
        "Tienda de ropa casual busca vendedor para orientar a clientes sobre tallas, armar "
        "exhibiciones y registrar el ingreso y la salida de prendas. Al cierre se apoya con "
        "el conteo de inventario y el orden del salón.\n\n"
        "Turnos de tarde y fines de semana, con un día de descanso en la semana. La remuneración "
        "fija se complementa con comisión por ventas. Se valora experiencia en tiendas; también "
        "se reciben postulaciones de personas con experiencia de atención al público.\n\n"
        "Zona comercial: calle Derecha, en las inmediaciones de la Plaza de Armas de Huaral.",
        "huaral",
    ),
    (
        "LABORAL",
        "operario-almacen",
        1450,
        "Operario de almacén",
        "Almacén de distribución busca operario para recibir mercadería, contrastarla con las "
        "guías, etiquetar cajas y preparar pedidos. Se trabaja en equipo con carretillas de "
        "carga y se verifica el inventario al final de cada jornada.\n\n"
        "Horario diurno, de lunes a sábado. Se requiere disponibilidad para trabajo físico "
        "y se valora experiencia en almacén o despacho. Se entrega equipo de protección y se "
        "realiza una inducción antes de comenzar.\n\n"
        "Referencia de ingreso: zona de la Panamericana Sur, a la altura del acceso a Camaná.",
        "camana",
    ),
    (
        "LABORAL",
        "docente-ingles",
        1600,
        "Docente de inglés por horas",
        "Centro educativo necesita docente de inglés para grupos de hasta 12 adolescentes en "
        "niveles básico e intermedio. Cada docente prepara actividades de conversación, "
        "evalúa avances e informa a la coordinación cuando un estudiante necesita refuerzo.\n\n"
        "Las clases son presenciales por las tardes, tres días por semana, con pago mensual. "
        "Se solicita nivel B2 o superior y experiencia con adolescentes. La selección incluye "
        "una clase demostrativa de 15 minutos. Comparte tu CV y disponibilidad.\n\n"
        "Referencia del aula: calle Real, cerca de la Plaza Constitución, Huancayo.",
        "huancayo",
    ),
    (
        "INMUEBLES",
        "alquiler-departamento",
        1500,
        "Departamento de dos dormitorios en alquiler",
        "Departamento de 68 m² en el tercer piso, adecuado para una pareja o familia pequeña. "
        "Cuenta con dos dormitorios, un baño completo, sala-comedor con ventanas a la calle "
        "y cocina separada con lavandería ventilada. Se entrega sin muebles y sin cochera.\n\n"
        "La renta es mensual. Se solicita un mes de garantía y uno de adelanto; agua y luz "
        "se pagan aparte. El edificio tiene escaleras y no cuenta con ascensor. Las visitas "
        "se coordinan por la tarde.\n\n"
        "Ubicación de referencia: avenida Brasil, cerca del cruce con la avenida Bolívar, "
        "Pueblo Libre, Lima.",
        "lima",
    ),
    (
        "INMUEBLES",
        "alquiler-habitacion",
        500,
        "Habitación amoblada para estudiante",
        "Habitación individual de 12 m² para estudiante, con cama de una plaza, escritorio, "
        "clóset y ventana interior. Se comparte baño con una sola persona y hay acceso "
        "a una zona de lavandería.\n\n"
        "La renta mensual incluye agua, luz e internet. Se pide un mes de garantía y un mes "
        "de adelanto. El alquiler es para una persona, con horarios de descanso y visitas "
        "acordados con la familia.\n\n"
        "Referencia: cruce de las avenidas Independencia y Mariscal Cáceres, Ayacucho.",
        "huamanga",
    ),
    (
        "INMUEBLES",
        "alquiler-casa",
        1800,
        "Casa familiar en alquiler",
        "Casa familiar de 120 m² de un solo nivel. Tiene tres dormitorios, dos baños, "
        "sala-comedor, cocina ventilada y patio con lavandería. La cochera tiene espacio "
        "para un vehículo y está incluida en el alquiler.\n\n"
        "El contrato es por un año; se solicita un mes de garantía y referencias personales. "
        "Los servicios se pagan por consumo. Se alquila sin amoblar y se puede visitar los "
        "sábados con cita previa.\n\n"
        "Ubicación de referencia: avenida Ejército, a la altura del cruce con la avenida "
        "Cayma, Arequipa.",
        "arequipa",
    ),
    (
        "INMUEBLES",
        "alquiler-local",
        1200,
        "Local comercial en avenida principal",
        "Local a pie de calle, de 45 m², con frente aproximado de 4 metros y puerta enrollable. "
        "Dispone de un ambiente principal, baño propio y un espacio posterior para guardar "
        "mercadería o material de oficina.\n\n"
        "Adecuado para atención al público, tienda u oficina. La renta es mensual y los "
        "servicios se pagan aparte. Conviene verificar que el giro previsto sea compatible "
        "antes de contratar. Las visitas se coordinan en horario comercial.\n\n"
        "Referencia: avenida Chancay, cerca del cruce con la avenida Circunvalación, Huaral.",
        "huaral",
    ),
    (
        "INMUEBLES",
        "alquiler-oficina",
        950,
        "Oficina equipada en el centro",
        "Oficina privada de 30 m² en un segundo piso. Se entrega con escritorio, dos sillas "
        "para visitas, estantería e internet. El pasillo da acceso a una sala de espera "
        "compartida y al baño del piso.\n\n"
        "La mensualidad incluye agua, luz e internet para uso de oficina. El acceso al edificio "
        "es de lunes a sábado. Es una opción para trabajo administrativo o recepción de clientes "
        "con cita. Se solicita un mes de garantía.\n\n"
        "Referencia: jirón Puno, en el tramo próximo a la calle Real del centro de Huancayo.",
        "huancayo",
    ),
    (
        "INMUEBLES",
        "venta-terreno",
        85000,
        "Terreno urbano de 120 m²",
        "Lote urbano rectangular de 120 m² (8 m de frente por 15 m de fondo). El terreno "
        "se entrega sin construir y cuenta con redes de agua y electricidad en la vía; las "
        "conexiones domiciliarias se tramitan por separado.\n\n"
        "La venta es directa con el propietario. Durante la visita se pueden revisar los "
        "linderos y solicitar la partida registral y los documentos de la propiedad para "
        "verificarlos antes de acordar la compra.\n\n"
        "Referencia de acceso: vía hacia La Pampa, a la altura del desvío desde "
        "la Panamericana Sur, provincia de Camaná.",
        "camana",
    ),
    (
        "INMUEBLES",
        "venta-casa",
        420000,
        "Casa de dos pisos en venta",
        "Casa de dos pisos con 145 m² de terreno y 180 m² construidos. En el primer nivel "
        "hay sala-comedor, cocina, baño y patio. El segundo reúne cuatro dormitorios y "
        "dos baños. En la azotea se ha habilitado la lavandería y el tendal.\n\n"
        "Se vende sin muebles. Hay parques de barrio próximos y transporte en la avenida "
        "principal. Se reciben visitas previa coordinación y se entrega la documentación "
        "para la revisión del comprador.\n\n"
        "Ubicación de referencia: avenida Los Próceres, en el entorno de la avenida Ayacucho, "
        "Santiago de Surco, Lima.",
        "lima",
    ),
    (
        "INMUEBLES",
        "mini-departamento",
        650,
        "Mini departamento para una persona",
        "Mini departamento independiente de 28 m² para una persona. Tiene dormitorio "
        "separado, baño privado con ducha y kitchenette con lavadero y reposteros bajos. "
        "La entrada se comparte con el edificio, pero la unidad tiene su propia puerta.\n\n"
        "La renta se paga por mes. Agua y luz se abonan según consumo; internet no está "
        "incluido. Se entrega sin muebles, con un mes de garantía y un mes de adelanto. "
        "Disponible para visitas por la tarde.\n\n"
        "Referencia: avenida Celestino Manchego Muñoz, cerca del puente Ascensión, Huancavelica.",
        "huancavelica",
    ),
    (
        "INMUEBLES",
        "cochera",
        250,
        "Cochera techada en alquiler",
        "Cochera techada de 2,5 por 5 metros. La altura libre del ingreso es de 2,1 metros, "
        "suficiente para un auto o una camioneta pequeña. El portón se abre con control remoto "
        "y el acceso está disponible durante todo el día.\n\n"
        "El alquiler es mensual y se entrega un control con garantía reembolsable. "
        "El espacio se usa para estacionamiento. Está disponible de inmediato y se puede "
        "coordinar una visita para comprobar las medidas con el vehículo.\n\n"
        "Referencia: avenida Víctor Andrés Belaúnde, cerca de la avenida Metropolitana, "
        "Yanahuara, Arequipa.",
        "arequipa",
    ),
    (
        "INMUEBLES",
        "almacen",
        1800,
        "Almacén de 100 m² en alquiler",
        "Almacén de 100 m², con piso de concreto, altura libre aproximada de 4 metros "
        "y portón corredizo de 3,5 metros de ancho. Tiene tomas eléctricas, luminarias, "
        "baño y acceso para una unidad de carga liviana.\n\n"
        "El uso previsto es almacenamiento de mercadería no perecible. No tiene cámaras "
        "de frío ni estanterías instaladas. Se alquila por mes, con servicios aparte; "
        "se puede coordinar una visita para revisar la maniobra de ingreso.\n\n"
        "Referencia: avenida Circunvalación, en el tramo de salida hacia la variante de Huaral.",
        "huaral",
    ),
    (
        "VEHICULOS",
        "toyota-yaris",
        38500,
        "Toyota Yaris 2018 en buen estado",
        "Toyota Yaris 2018 de uso particular, con motor de 1,3 L, caja mecánica "
        "y 82 000 km. Tiene aire acondicionado, dos llaves y mantenimientos registrados. "
        "Las marcas de uso del parachoques posterior se pueden revisar durante la visita.\n\n"
        "La documentación y el historial de mantenimiento se muestran antes de cerrar la venta. "
        "Se admite inspección con un mecánico y prueba de manejo con cita previa.\n\n"
        "Punto de encuentro: avenida Angamos Este, cerca de la avenida Aviación, Surquillo, Lima.",
        "lima",
    ),
    (
        "VEHICULOS",
        "moto-honda",
        5200,
        "Moto Honda 150 cc",
        "Moto Honda de 150 cc, año 2021, con 24 500 km de recorrido. Se usó para "
        "traslados urbanos. Cuenta con arranque eléctrico, transmisión de cinco marchas "
        "y llanta posterior cambiada recientemente. El asiento tiene desgaste superficial.\n\n"
        "Se entrega con dos llaves, tarjeta de propiedad y SOAT vigente. "
        "Se puede revisar en frío y verificar los documentos antes de la transferencia. "
        "Visitas por la tarde en la avenida Ejército, cerca del puente Grau, Arequipa.",
        "arequipa",
    ),
    (
        "VEHICULOS",
        "bicicleta-montanera",
        550,
        "Bicicleta montañera aro 29",
        "Bicicleta montañera aro 29 de poco uso. Adecuada para trayectos urbanos y caminos "
        "de tierra compacta. El marco tiene pequeños raspones cosméticos en el tubo inferior.\n\n"
        "• Cuadro de aluminio, talla M, con suspensión delantera.\n"
        "• Frenos de disco mecánicos y transmisión de 21 velocidades.\n"
        "• Incluye portabotella y pata de apoyo; se puede probar el cambio y los frenos.\n\n"
        "Entrega coordinada en el entorno de la Alameda Valdelirios, por el jirón 28 de Julio, "
        "Ayacucho.",
        "huamanga",
    ),
    (
        "VEHICULOS",
        "minivan",
        36500,
        "Minivan para transporte familiar",
        "Minivan de 2017 con siete asientos y 108 000 km, en venta por renovación. "
        "Tiene caja mecánica, aire acondicionado operativo, puertas laterales corredizas "
        "y tercera fila abatible para ampliar el espacio de carga.\n\n"
        "Se realizó el cambio de aceite y filtros en el último mantenimiento. "
        "Hay desgaste leve en la tapicería de la segunda fila. Se muestran los documentos "
        "y se acepta una revisión mecánica antes de la transferencia.\n\n"
        "Visitas con cita en la zona de la avenida Chancay, cerca de Circunvalación, Huaral.",
        "huaral",
    ),
    (
        "VEHICULOS",
        "mototaxi",
        6800,
        "Mototaxi equipada para trabajo",
        "Mototaxi de 150 cc lista para revisión. Se reparó el motor recientemente y "
        "se entrega el comprobante del trabajo. Tiene toldo lateral, piso antideslizante, "
        "asientos conservados y luces operativas.\n\n"
        "La venta incluye tarjeta de propiedad y casco para el conductor. "
        "Se puede comprobar el arranque y hacer una revisión corta antes de comprar. "
        "Para trabajar en una ruta, consulta por separado los permisos aplicables.\n\n"
        "Lugar de revisión: avenida Mariscal Castilla, en la zona de ingreso a Camaná.",
        "camana",
    ),
    (
        "VEHICULOS",
        "llantas",
        600,
        "Juego de cuatro llantas seminuevas",
        "Juego de cuatro llantas 195/65 R15, retiradas al cambiar de medida. "
        "El desgaste es uniforme y el dibujo mide aproximadamente 6 mm. No incluyen aros "
        "y se venden juntas. Se pueden revisar el código de fabricación y el estado de "
        "cada neumático antes de retirarlos.\n\n"
        "Recojo diurno cerca del cruce de las avenidas Canadá y Aviación, San Luis, Lima. "
        "El montaje y el balanceo se coordinan por cuenta del comprador.",
        "lima",
    ),
    (
        "VEHICULOS",
        "scooter-electrico",
        1050,
        "Scooter eléctrico plegable",
        "Scooter plegable de uso personal con motor de 350 W y ruedas de 8,5 pulgadas. "
        "El tablero, la luz delantera y el freno trasero funcionan. La autonomía de referencia "
        "es de 25 km en terreno plano; puede variar según el peso y la pendiente.\n\n"
        "Incluye cargador original y muestra marcas leves en la base. La prueba de encendido "
        "y una vuelta corta se pueden coordinar por el jirón Pedro Canga, cerca de la "
        "Plaza de Armas de Moyobamba.",
        "moyobamba",
    ),
    (
        "COMERCIAL",
        "consola-ps5",
        1850,
        "Consola PlayStation 5 con dos mandos",
        "PlayStation 5 con lector de discos y almacenamiento de 825 GB. La venta incluye "
        "dos mandos DualSense, cables de poder y HDMI, base de apoyo y tres juegos físicos. "
        "Uno de los mandos tiene marcas de uso en la carcasa.\n\n"
        "La consola se entrega restablecida, sin cuentas vinculadas. Antes del recojo "
        "se puede comprobar que lee discos y que ambos mandos responden. "
        "Referencia de entrega: avenida La Marina, frente al entorno del Parque de las "
        "Leyendas, San Miguel, Lima.",
        "lima",
    ),
    (
        "COMERCIAL",
        "refrigeradora",
        780,
        "Refrigeradora de 300 litros",
        "Refrigeradora no frost de 300 litros, con congelador superior, bandejas de vidrio "
        "y cajón para verduras. Mide 170 × 60 × 65 cm (alto, ancho y fondo). Enfría y sella "
        "correctamente; tiene una abolladura pequeña en un costado que no afecta su uso.\n\n"
        "Se vende por mudanza. El traslado corre por cuenta del comprador y se puede "
        "coordinar una prueba de funcionamiento antes de desconectarla. "
        "Referencia de recojo: avenida Estados Unidos, cerca del cruce con avenida Dolores, "
        "Arequipa.",
        "arequipa",
    ),
    (
        "COMERCIAL",
        "laptop",
        1450,
        "Laptop para estudio y oficina",
        "Laptop de 14 pulgadas para estudio, trabajo de oficina y videollamadas. "
        "Tiene procesador Intel Core i5 de décima generación, 16 GB de RAM y SSD de 512 GB. "
        "La batería dura cerca de tres horas con navegación y documentos; la tapa tiene "
        "pequeñas marcas de uso.\n\n"
        "Se entrega formateada, con cargador y funda. Se puede revisar la pantalla, "
        "el teclado y los puertos en un punto acordado cerca del jirón Asamblea y "
        "la avenida Mariscal Cáceres, Ayacucho.",
        "huamanga",
    ),
    (
        "COMERCIAL",
        "sofa",
        620,
        "Sofá de tres cuerpos",
        "Sofá gris de tres cuerpos, de 205 cm de ancho, 85 cm de fondo y 82 cm de alto. "
        "La estructura está firme y los cojines del asiento son desmontables. "
        "El tapiz tiene una marca leve en el apoyabrazos derecho, visible en una visita.\n\n"
        "Se entrega armado, con las patas desmontables para facilitar el traslado. "
        "El recojo es por cuenta del comprador. Zona de referencia: calle Derecha, "
        "a dos cuadras de la Plaza de Armas de Huaral.",
        "huaral",
    ),
    (
        "COMERCIAL",
        "celular",
        580,
        "Celular Samsung de 128 GB",
        "Samsung Galaxy A32 de 128 GB, liberado y con ranura para dos SIM. La pantalla "
        "no tiene rajaduras; el marco presenta marcas leves. Se pueden probar la cámara, "
        "el lector de huella, el micrófono y el puerto de carga antes de comprar.\n\n"
        "Incluye caja y cargador. Se entrega sin cuentas asociadas y con el equipo "
        "restablecido. Punto de revisión: jirón 28 de Julio, cerca del mercado "
        "central de Camaná.",
        "camana",
    ),
    (
        "COMERCIAL",
        "comedor",
        820,
        "Juego de comedor para seis personas",
        "Juego de comedor de madera para seis personas. La mesa mide 150 × 90 cm, "
        "con 76 cm de alto. Las seis sillas tienen asientos tapizados color beige. "
        "El tablero conserva el barniz y presenta una marca superficial en una esquina.\n\n"
        "Se vende el conjunto completo por renovación del hogar. Las patas de la mesa "
        "son desmontables. Coordina el recojo por el jirón Virrey Toledo, en el entorno "
        "de la Plaza de Armas de Huancavelica.",
        "huancavelica",
    ),
    (
        "COMERCIAL",
        "lavadora",
        730,
        "Lavadora automática de 12 kg",
        "Lavadora automática de carga superior, capacidad de 12 kg y dos años de uso "
        "doméstico. Tiene ciclos rápido, normal y delicado, además de centrifugado separado. "
        "El panel funciona y la tapa tiene marcas superficiales.\n\n"
        "Incluye mangueras de entrada y desagüe. Puede probarse un ciclo corto antes "
        "del recojo. Mide 60 cm de ancho y 62 cm de fondo; verifica las medidas de tu "
        "espacio antes de coordinar el flete.\n\n"
        "Zona de recojo: avenida Arequipa, cerca del cruce con avenida Cuba, Lince.",
        "lima",
    ),
    (
        "COMERCIAL",
        "herramientas",
        380,
        "Juego de herramientas de construcción",
        "Lote para obra ligera y mantenimiento. Incluye:\n"
        "• Taladro percutor de 650 W con llave de mandril y brocas usadas.\n"
        "• Amoladora de 4½ pulgadas con mango auxiliar y guarda.\n"
        "• Nivel de 60 cm, flexómetro, alicates y caja de transporte.\n\n"
        "Los equipos tienen desgaste de trabajo y se pueden probar al recogerlos. "
        "El precio es por todo el conjunto; no se ofrece cada pieza por separado. "
        "Referencia: avenida Andrés Avelino Cáceres, sector comercial de Arequipa.",
        "arequipa",
    ),
    (
        "COMERCIAL",
        "maquina-coser",
        950,
        "Máquina de coser semiindustrial",
        "Máquina semiindustrial de puntada recta para arreglos y confección en tela ligera "
        "o de grosor medio. Incluye mesa de 110 × 55 cm, motor, pedal, portahilos "
        "y varios carretes vacíos. Recibió limpieza y ajuste de tensión recientemente.\n\n"
        "Puedes traer un retazo para probar el arrastre y la costura. Se vende con "
        "la mesa completa, por lo que se recomienda coordinar el traslado con espacio "
        "suficiente. Referencia de recojo: avenida Ferrocarril, a la altura del "
        "Mercado Modelo de Huancayo.",
        "huancayo",
    ),
    (
        "SERVICIOS",
        "electricista-domicilio",
        70,
        "Electricista para instalaciones domiciliarias",
        "Atención en casas y departamentos para revisar tomacorrientes, luminarias, "
        "interruptores y tableros eléctricos. La visita incluye diagnóstico y presupuesto "
        "antes de empezar. El monto anunciado corresponde a la visita inicial; los "
        "materiales y la mano de obra adicional se cotizan por separado.\n\n"
        "Al solicitar la cita, describe la falla, el número de puntos que necesitan "
        "revisión y el distrito. Horario de lunes a sábado; zona base en el cruce de "
        "las avenidas Venezuela y Universitaria, San Miguel, Lima.",
        "lima",
    ),
    (
        "SERVICIOS",
        "gasfiteria",
        60,
        "Servicio de gasfitería",
        "Reparación de fugas visibles, cambio de griferías, mantenimiento de "
        "inodoros y desatoro de lavaderos. El monto publicado cubre la evaluación "
        "en domicilio. Los repuestos y los trabajos que requieran abrir muros o "
        "pisos se cotizan con el cliente antes de intervenir.\n\n"
        "Atención de lunes a sábado en Huaral, con salida desde el sector de la avenida "
        "Solar, cerca de la Plaza de Armas. Para agendar, indica dónde aparece la fuga "
        "o qué instalación dejó de funcionar. Si hay una falla visible, una foto ayuda "
        "a prever las herramientas necesarias.",
        "huaral",
    ),
    (
        "SERVICIOS",
        "reparacion-electrodomesticos",
        50,
        "Reparación de electrodomésticos",
        "Diagnóstico a domicilio de lavadoras, refrigeradoras y cocinas. Se revisa el "
        "equipo y se informa qué pieza o ajuste necesita, el costo previsto y el plazo "
        "de reparación. El monto del anuncio es por el diagnóstico; el arreglo se "
        "realiza solo después de aprobar la cotización.\n\n"
        "Se entrega constancia del trabajo y garantía de 30 días sobre la reparación "
        "realizada. Las visitas se programan desde la avenida Independencia, cerca del "
        "estadio Melgar, Arequipa. Ten a mano la marca, el modelo y el síntoma de la falla.",
        "arequipa",
    ),
    (
        "SERVICIOS",
        "mudanzas",
        250,
        "Mudanzas y transporte local",
        "Traslado local de muebles, cajas y equipos de oficina en vehículo cerrado, "
        "con dos personas para carga y descarga y mantas para proteger superficies. "
        "El monto anunciado es la tarifa base de un traslado corto con acceso directo. "
        "El embalaje, los pisos sin ascensor y las paradas adicionales se cotizan aparte.\n\n"
        "Para cotizar, indica las calles de origen y destino, el piso de cada inmueble "
        "y qué objetos de mayor tamaño hay que mover. Operamos desde el entorno de la "
        "avenida Mariscal Cáceres y el óvalo Magdalena, Ayacucho.",
        "huamanga",
    ),
    (
        "SERVICIOS",
        "limpieza",
        150,
        "Limpieza profunda de casas",
        "Limpieza profunda para viviendas de hasta 65 m². Incluye desengrasado de "
        "superficies exteriores en cocina, limpieza de un baño, aspirado o barrido, "
        "trapeado y limpieza de ventanas interiores accesibles. El servicio base dura "
        "hasta cuatro horas e incluye insumos de limpieza de uso doméstico.\n\n"
        "Ambientes adicionales, patios y limpieza posterior a obra se cotizan según "
        "las condiciones del espacio. Se trabaja con reserva dentro del Cercado de Camaná, "
        "con la Plaza de Armas y el jirón 28 de Julio como referencia de cobertura.",
        "camana",
    ),
    (
        "SERVICIOS",
        "clases-matematica",
        35,
        "Clases particulares de matemática",
        "Clases individuales de matemática para primaria alta y secundaria. "
        "Se parte de una revisión corta del tema que le cuesta al estudiante y se trabaja "
        "con ejercicios graduados de aritmética, álgebra o geometría. Cada clase dura "
        "60 minutos e incluye una ficha para practicar en casa.\n\n"
        "El importe es por sesión. Se puede coordinar después de clases o los sábados "
        "por la mañana, en el entorno del jirón Victoria Garma y la Plaza de Armas de "
        "Huancavelica. Al consultar, indica el grado y el tema que quieres reforzar.",
        "huancavelica",
    ),
    (
        "SERVICIOS",
        "cuidado-adulto-mayor",
        25,
        "Cuidado de adulto mayor por horas",
        "Servicio por horas de acompañamiento a personas mayores que necesitan compañía "
        "en casa, ayuda para servir alimentos o apoyo durante una caminata corta. También "
        "puede coordinarse acompañamiento a citas y recordatorios conforme a las indicaciones "
        "escritas de la familia.\n\n"
        "El importe es por hora, con un mínimo de dos horas por visita. Es un servicio "
        "de compañía y apoyo cotidiano; no incluye atención de enfermería. Las visitas se "
        "coordinan en la zona de avenida Chancay y calle Derecha, Huaral. Indica el horario "
        "y qué apoyo necesita la persona antes de reservar.",
        "huaral",
    ),
    (
        "NEGOCIOS",
        "traspaso-restaurante",
        28000,
        "Traspaso de restaurante equipado",
        "Traspaso de restaurante de almuerzos con salón para 28 comensales y cocina "
        "operativa. La propuesta incluye mesas, sillas, cocina industrial, campana, "
        "refrigeradora, menaje básico y la lista de proveedores habituales.\n\n"
        "El local es alquilado; la continuidad del contrato se acuerda con el propietario. "
        "En una reunión se presenta el inventario, la renta del local, el resumen de "
        "ventas y la documentación que el comprador deberá revisar. No se transfiere "
        "la propiedad del inmueble.\n\n"
        "Zona comercial: avenida Petit Thouars, cerca del cruce con avenida Risso, Lince, Lima.",
        "lima",
    ),
    (
        "NEGOCIOS",
        "traspaso-bodega",
        18500,
        "Bodega abastecida en traspaso",
        "Bodega en funcionamiento en un local alquilado de 38 m². El traspaso considera "
        "mostrador, estanterías, congeladora horizontal y equipo básico de caja. La "
        "mercadería se inventaría en la visita y puede negociarse por separado.\n\n"
        "Se revisan las condiciones del alquiler, los equipos y el movimiento habitual "
        "del negocio antes de acordar el traspaso. Las visitas se coordinan al cierre, "
        "en el entorno de las calles Mercaderes y San Francisco, Cercado de Arequipa.",
        "arequipa",
    ),
    (
        "NEGOCIOS",
        "socio-cafeteria",
        15000,
        "Se busca socio para cafetería",
        "Cafetería de desayunos y postres busca socio operativo para ampliar los turnos "
        "y habilitar reparto en el centro de Ayacucho. Se busca a alguien que pueda "
        "participar en compras, control de inventario y coordinación de pedidos.\n\n"
        "El monto publicado es el aporte de referencia. La propuesta incluye un presupuesto "
        "de equipamiento, costos mensuales y proyección de ventas para discutir antes "
        "de definir participación y responsabilidades. No se ofrece una rentabilidad "
        "garantizada.\n\n"
        "Reuniones con cita cerca del cruce del jirón Asamblea con el jirón 28 de Julio, Ayacucho.",
        "huamanga",
    ),
    (
        "NEGOCIOS",
        "productos-agricolas",
        120,
        "Venta mayorista de productos agrícolas",
        "Venta por volumen de papa, maíz y hortalizas de temporada para restaurantes, "
        "bodegas y comedores. El importe de referencia corresponde a un lote de papa "
        "seleccionada de 25 kg; el precio del maíz y de las hortalizas se confirma "
        "según el peso y la disponibilidad de la semana.\n\n"
        "Se reciben pedidos con 24 horas de anticipación. Hay recojo coordinado en "
        "el sector del Mercado Central de Moyobamba, por el jirón Serafín Filomeno. "
        "El reparto dentro de la ciudad se cotiza según volumen y destino. Indica "
        "producto, cantidad, fecha y si necesitas entrega.",
        "moyobamba",
    ),
    (
        "OTROS",
        "mascota-extraviada",
        200,
        "Se busca perro extraviado",
        "Se busca a Bruno, un perro mediano de pelaje marrón, pecho blanco y una oreja "
        "ligeramente caída. Llevaba collar azul sin placa. Es tímido con desconocidos, "
        "aunque suele acercarse cuando está tranquilo.\n\n"
        "Última referencia: jirón 28 de Julio, a la altura de la Plaza de Armas de "
        "Camaná, al final de la tarde. Si lo ves, avisa indicando la calle, la hora "
        "y hacia dónde caminaba. Una foto tomada a distancia puede ayudar a identificarlo.\n\n"
        "Se ofrece una recompensa de S/ 200 por información que permita encontrarlo.",
        "camana",
    ),
]


def build_ad(index: int, spec: tuple[str, str, int, str, str, str]) -> dict[str, object]:
    category, slug, price, title, description, location = spec
    department_id, province_id = LOCATION_IDS[location]
    phone = f"+51 000 00 {index:04d}" if index % 3 else None
    email = f"contacto-{index:02d}@example.invalid" if index % 2 == 0 or phone is None else None
    return {
        "id": stable_id(f"ad:demo:{slug}"),
        "owner_advertiser_id": None,
        "source": "DEMO",
        "status": "PUBLIC",
        "category": category,
        "title": title,
        "description": f"{description}\n\n{DEMO_NOTICE}",
        "price": price,
        "department_id": department_id,
        "province_id": province_id,
        "contact_name": "Contacto del anuncio",
        "contact_phone": phone,
        "contact_email": email,
    }


ADS = [build_ad(index, spec) for index, spec in enumerate(AD_SPECS, start=1)]


async def upsert_rows(
    session: AsyncSession,
    model: type[Department] | type[Province] | type[Ad],
    rows: Iterable[dict[str, object]],
) -> None:
    for row in rows:
        statement = insert(model).values(**row)
        update_values = {key: value for key, value in row.items() if key != "id"}
        if model is Ad:
            # Loading the catalog must never publish an existing withdrawn ad.
            update_values.pop("status")
        await session.execute(
            statement.on_conflict_do_update(
                index_elements=[model.id],
                set_=update_values,
            )
        )


async def seed_locations(session: AsyncSession) -> None:
    await upsert_rows(session, Department, DEPARTMENTS)
    await upsert_rows(session, Province, PROVINCES)


async def seed(session_factory: Any = SessionFactory) -> None:
    async with session_factory() as session, session.begin():
        await seed_locations(session)
        await upsert_rows(session, Ad, ADS)
        await session.execute(
            delete(Ad).where(
                Ad.source == AdSource.DEMO,
                Ad.status == AdStatus.PUBLIC,
                Ad.id.not_in([row["id"] for row in ADS]),
            )
        )


if __name__ == "__main__":
    asyncio.run(seed())
