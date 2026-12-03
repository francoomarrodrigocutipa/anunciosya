# ruff: noqa: E501

import asyncio
import uuid
from collections.abc import Iterable
from typing import Any

from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.ads.models import Ad, AdSource
from app.database.session import SessionFactory
from app.locations.models import Department, Province

NAMESPACE = uuid.UUID("d6063fbe-a664-45ca-91e1-367ff0d3720d")


def stable_id(value: str) -> uuid.UUID:
    return uuid.uuid5(NAMESPACE, value)


DEPARTMENTS = [
    {"id": stable_id("department:lima"), "code": "LIM", "name": "Lima"},
    {"id": stable_id("department:arequipa"), "code": "ARE", "name": "Arequipa"},
    {"id": stable_id("department:cusco"), "code": "AYA", "name": "Ayacucho"},
    {"id": stable_id("department:junin"), "code": "JUN", "name": "Junín"},
    {
        "id": stable_id("department:huancavelica"),
        "code": "HUV",
        "name": "Huancavelica",
    },
    {
        "id": stable_id("department:san-martin"),
        "code": "SAM",
        "name": "San Martín",
    },
]

PROVINCES = [
    {
        "id": stable_id("province:lima:lima"),
        "department_id": stable_id("department:lima"),
        "code": "LIM-LIM",
        "name": "Lima",
    },
    {
        "id": stable_id("province:lima:huaral"),
        "department_id": stable_id("department:lima"),
        "code": "LIM-HUA",
        "name": "Huaral",
    },
    {
        "id": stable_id("province:arequipa:arequipa"),
        "department_id": stable_id("department:arequipa"),
        "code": "ARE-ARE",
        "name": "Arequipa",
    },
    {
        "id": stable_id("province:arequipa:camana"),
        "department_id": stable_id("department:arequipa"),
        "code": "ARE-CAM",
        "name": "Camaná",
    },
    {
        "id": stable_id("province:cusco:cusco"),
        "department_id": stable_id("department:cusco"),
        "code": "AYA-HUA",
        "name": "Huamanga",
    },
    {
        "id": stable_id("province:cusco:urubamba"),
        "department_id": stable_id("department:cusco"),
        "code": "AYA-HUT",
        "name": "Huanta",
    },
    {
        "id": stable_id("province:junin:huancayo"),
        "department_id": stable_id("department:junin"),
        "code": "JUN-HYO",
        "name": "Huancayo",
    },
    {
        "id": stable_id("province:huancavelica:huancavelica"),
        "department_id": stable_id("department:huancavelica"),
        "code": "HUV-HUV",
        "name": "Huancavelica",
    },
    {
        "id": stable_id("province:san-martin:moyobamba"),
        "department_id": stable_id("department:san-martin"),
        "code": "SAM-MOY",
        "name": "Moyobamba",
    },
]

LOCATION_IDS = {
    "lima": (
        stable_id("department:lima"),
        stable_id("province:lima:lima"),
    ),
    "huaral": (
        stable_id("department:lima"),
        stable_id("province:lima:huaral"),
    ),
    "arequipa": (
        stable_id("department:arequipa"),
        stable_id("province:arequipa:arequipa"),
    ),
    "camana": (
        stable_id("department:arequipa"),
        stable_id("province:arequipa:camana"),
    ),
    "huamanga": (
        stable_id("department:cusco"),
        stable_id("province:cusco:cusco"),
    ),
    "huancayo": (
        stable_id("department:junin"),
        stable_id("province:junin:huancayo"),
    ),
    "huancavelica": (
        stable_id("department:huancavelica"),
        stable_id("province:huancavelica:huancavelica"),
    ),
    "moyobamba": (
        stable_id("department:san-martin"),
        stable_id("province:san-martin:moyobamba"),
    ),
}

# category, slug, title, description, location
AD_SPECS = [
    (
        "LABORAL",
        "mozo-restaurante",
        "Se busca mozo para restaurante",
        "Restaurante familiar busca mozo con buen trato al público. Jornada completa, almuerzo incluido y un día de descanso semanal.",
        "lima",
    ),
    (
        "LABORAL",
        "cuidador-hotel",
        "Cuidador para hotel pequeño",
        "Hotel local requiere una persona responsable para vigilancia nocturna y apoyo básico a huéspedes. Se ofrece pago mensual.",
        "camana",
    ),
    (
        "LABORAL",
        "administrador",
        "Administrador para empresa de transporte",
        "Empresa de transporte busca administrador titulado con experiencia en operaciones, control de gastos y coordinación de personal.",
        "arequipa",
    ),
    (
        "LABORAL",
        "economista",
        "Economista para proyecto regional",
        "Se requiere economista colegiado para elaborar presupuestos, indicadores y reportes de un proyecto de desarrollo regional.",
        "huamanga",
    ),
    (
        "LABORAL",
        "cajero",
        "Cajero para minimarket",
        "Minimarket solicita cajero con disponibilidad para turnos rotativos. Se valorará experiencia en atención al cliente y manejo de POS.",
        "huaral",
    ),
    (
        "LABORAL",
        "ayudante-cocina",
        "Ayudante de cocina",
        "Cafetería busca ayudante para preparación de alimentos, orden y limpieza del área. Horario de mañana y capacitación inicial.",
        "huamanga",
    ),
    (
        "LABORAL",
        "conductor-reparto",
        "Conductor para reparto local",
        "Distribuidora necesita conductor con licencia vigente para reparto de mercadería dentro de la provincia. Contrato de jornada completa.",
        "lima",
    ),
    (
        "LABORAL",
        "recepcionista",
        "Recepcionista para hospedaje",
        "Hospedaje turístico busca recepcionista con manejo básico de computadora. Se requiere disponibilidad para turnos y trato cordial.",
        "huamanga",
    ),
    (
        "LABORAL",
        "tecnico-electricista",
        "Técnico electricista para mantenimiento",
        "Empresa de mantenimiento requiere técnico electricista con experiencia comprobable y disponibilidad para atender instalaciones comerciales.",
        "arequipa",
    ),
    (
        "LABORAL",
        "vendedor-tienda",
        "Vendedor para tienda de ropa",
        "Tienda de ropa solicita vendedor con iniciativa para atención, orden de productos y apoyo en inventario. Sueldo fijo más comisión.",
        "huaral",
    ),
    (
        "LABORAL",
        "operario-almacen",
        "Operario de almacén",
        "Se busca operario para recepción, clasificación y despacho de productos. El puesto requiere puntualidad y capacidad para trabajo físico.",
        "camana",
    ),
    (
        "LABORAL",
        "docente-ingles",
        "Docente de inglés por horas",
        "Centro educativo requiere docente de inglés para grupos pequeños en horario de tarde. Se solicita experiencia enseñando a jóvenes.",
        "huancayo",
    ),
    (
        "INMUEBLES",
        "alquiler-departamento",
        "Departamento de dos dormitorios en alquiler",
        "Se alquila departamento iluminado con dos dormitorios, sala, cocina y lavandería. Cerca de transporte público. Renta mensual de S/ 1,500.",
        "lima",
    ),
    (
        "INMUEBLES",
        "alquiler-habitacion",
        "Habitación amoblada para estudiante",
        "Habitación individual amoblada con acceso a internet y servicios incluidos. Ambiente familiar, a pocas cuadras del centro.",
        "huamanga",
    ),
    (
        "INMUEBLES",
        "alquiler-casa",
        "Casa familiar en alquiler",
        "Casa de tres dormitorios con patio, cocina amplia y cochera. Se solicita un mes de garantía y referencias personales.",
        "arequipa",
    ),
    (
        "INMUEBLES",
        "alquiler-local",
        "Local comercial en avenida principal",
        "Local de 45 m² con baño y puerta enrollable, apropiado para tienda u oficina. Alto tránsito peatonal. Alquiler mensual de S/ 1,200.",
        "huaral",
    ),
    (
        "INMUEBLES",
        "alquiler-oficina",
        "Oficina equipada en el centro",
        "Oficina de 30 m² con escritorio, estantería e internet. Incluye sala de espera compartida y servicios básicos.",
        "huancayo",
    ),
    (
        "INMUEBLES",
        "venta-terreno",
        "Terreno urbano de 120 m²",
        "Se vende terreno saneado de 120 m² con acceso a agua y electricidad. Documentación en regla y trato directo con propietario.",
        "camana",
    ),
    (
        "INMUEBLES",
        "venta-casa",
        "Casa de dos pisos en venta",
        "Casa de dos pisos con cuatro dormitorios, tres baños y azotea. Ubicada en zona residencial con parques cercanos.",
        "lima",
    ),
    (
        "INMUEBLES",
        "mini-departamento",
        "Mini departamento para una persona",
        "Mini departamento independiente con dormitorio, kitchenette y baño privado. Servicios de agua y luz según consumo.",
        "huancavelica",
    ),
    (
        "INMUEBLES",
        "cochera",
        "Cochera techada en alquiler",
        "Se alquila cochera techada con acceso controlado, adecuada para auto o camioneta pequeña. Disponible de inmediato.",
        "arequipa",
    ),
    (
        "INMUEBLES",
        "almacen",
        "Almacén de 100 m² en alquiler",
        "Almacén con portón amplio, energía eléctrica y acceso para vehículo de carga. Ideal para mercadería no perecible.",
        "huaral",
    ),
    (
        "VEHICULOS",
        "toyota-yaris",
        "Toyota Yaris 2018 en buen estado",
        "Se vende Toyota Yaris 2018, transmisión mecánica, mantenimiento al día y documentos vigentes. Precio referencial: US$ 10,500.",
        "lima",
    ),
    (
        "VEHICULOS",
        "moto-honda",
        "Moto Honda 150 cc",
        "Moto Honda de 150 cc para uso urbano, año 2021, con tarjeta de propiedad y SOAT vigente. Se acepta revisión mecánica.",
        "arequipa",
    ),
    (
        "VEHICULOS",
        "bicicleta-montanera",
        "Bicicleta montañera aro 29",
        "Bicicleta aro 29 con marco de aluminio, frenos de disco y 21 velocidades. Poco uso y lista para recorrido.",
        "huamanga",
    ),
    (
        "VEHICULOS",
        "minivan",
        "Minivan para transporte familiar",
        "Minivan de siete asientos, año 2017, aire acondicionado y mantenimiento reciente. Venta por renovación de vehículo.",
        "huaral",
    ),
    (
        "VEHICULOS",
        "mototaxi",
        "Mototaxi equipada para trabajo",
        "Se vende mototaxi operativa con motor reparado recientemente, asientos conservados y documentos en regla.",
        "camana",
    ),
    (
        "VEHICULOS",
        "llantas",
        "Juego de cuatro llantas seminuevas",
        "Cuatro llantas 195/65 R15 con poco recorrido y desgaste uniforme. Se venden juntas y pueden revisarse antes de comprar.",
        "lima",
    ),
    (
        "VEHICULOS",
        "scooter-electrico",
        "Scooter eléctrico plegable",
        "Scooter eléctrico con autonomía aproximada de 25 km, cargador original y luces operativas. Uso personal moderado.",
        "moyobamba",
    ),
    (
        "COMERCIAL",
        "consola-ps5",
        "Consola PlayStation 5 con dos mandos",
        "Se vende consola PlayStation 5 en buen estado, con dos mandos, cables originales y tres juegos. Se puede probar antes de la compra.",
        "lima",
    ),
    (
        "COMERCIAL",
        "refrigeradora",
        "Refrigeradora de 300 litros",
        "Refrigeradora de 300 litros con sistema no frost, funcionando correctamente. Se vende por mudanza y el recojo es coordinado.",
        "arequipa",
    ),
    (
        "COMERCIAL",
        "laptop",
        "Laptop para estudio y oficina",
        "Laptop con procesador Core i5, 16 GB de RAM y disco SSD de 512 GB. Incluye cargador y funda protectora.",
        "huamanga",
    ),
    (
        "COMERCIAL",
        "sofa",
        "Sofá de tres cuerpos",
        "Sofá de tres cuerpos color gris, estructura firme y tapiz conservado. Medidas disponibles al contactar; recojo en domicilio.",
        "huaral",
    ),
    (
        "COMERCIAL",
        "celular",
        "Celular Samsung de 128 GB",
        "Celular Samsung con 128 GB de almacenamiento, pantalla sin rajaduras y batería en buen estado. Incluye caja y cargador.",
        "camana",
    ),
    (
        "COMERCIAL",
        "comedor",
        "Juego de comedor para seis personas",
        "Mesa de madera con seis sillas tapizadas, todo en buen estado. Se vende el juego completo por renovación del hogar.",
        "huancavelica",
    ),
    (
        "COMERCIAL",
        "lavadora",
        "Lavadora automática de 12 kg",
        "Lavadora automática de 12 kg con varios ciclos y centrifugado operativo. Tiene dos años de uso doméstico.",
        "lima",
    ),
    (
        "COMERCIAL",
        "herramientas",
        "Juego de herramientas de construcción",
        "Lote con taladro, amoladora, nivel y herramientas manuales. Equipos probados y disponibles para venta conjunta.",
        "arequipa",
    ),
    (
        "COMERCIAL",
        "maquina-coser",
        "Máquina de coser semiindustrial",
        "Máquina de coser semiindustrial con mesa y pedal, adecuada para emprendimiento de confección. Mantenimiento reciente.",
        "huancayo",
    ),
    (
        "SERVICIOS",
        "electricista-domicilio",
        "Electricista para instalaciones domiciliarias",
        "Servicio de revisión e instalación de tomacorrientes, luminarias y tableros eléctricos. Presupuesto según trabajo y visita coordinada.",
        "lima",
    ),
    (
        "SERVICIOS",
        "gasfiteria",
        "Servicio de gasfitería",
        "Reparación de fugas, griferías, desagües y conexiones de agua. Atención previa coordinación y cotización antes de iniciar.",
        "huaral",
    ),
    (
        "SERVICIOS",
        "reparacion-electrodomesticos",
        "Reparación de electrodomésticos",
        "Técnico con experiencia repara lavadoras, refrigeradoras y cocinas. Diagnóstico en domicilio y garantía por el servicio realizado.",
        "arequipa",
    ),
    (
        "SERVICIOS",
        "mudanzas",
        "Mudanzas y transporte local",
        "Servicio de mudanza para hogares y oficinas con unidad cerrada y apoyo para carga. Tarifas según distancia y volumen.",
        "huamanga",
    ),
    (
        "SERVICIOS",
        "limpieza",
        "Limpieza profunda de casas",
        "Servicio de limpieza profunda para casas y departamentos. Incluye cocina, baños, ventanas y áreas comunes.",
        "camana",
    ),
    (
        "SERVICIOS",
        "clases-matematica",
        "Clases particulares de matemática",
        "Clases presenciales de matemática para primaria y secundaria, con material de práctica y horarios coordinables.",
        "huancavelica",
    ),
    (
        "SERVICIOS",
        "cuidado-adulto-mayor",
        "Cuidado de adulto mayor por horas",
        "Acompañamiento responsable por horas para adulto mayor, apoyo en alimentación, caminatas y recordatorio de medicación indicada.",
        "huaral",
    ),
    (
        "NEGOCIOS",
        "traspaso-restaurante",
        "Traspaso de restaurante equipado",
        "Se traspasa restaurante en funcionamiento con cocina, mesas, permisos y cartera de proveedores. Información financiera en reunión.",
        "lima",
    ),
    (
        "NEGOCIOS",
        "traspaso-bodega",
        "Bodega abastecida en traspaso",
        "Bodega de barrio con clientela estable, estanterías, congeladora e inventario negociable. Alquiler del local vigente.",
        "arequipa",
    ),
    (
        "NEGOCIOS",
        "socio-cafeteria",
        "Se busca socio para cafetería",
        "Emprendimiento de cafetería busca socio operativo para ampliar atención y reparto. Se presentará plan de inversión y ventas.",
        "huamanga",
    ),
    (
        "NEGOCIOS",
        "productos-agricolas",
        "Venta mayorista de productos agrícolas",
        "Productores locales ofrecen papa, maíz y hortalizas por volumen para restaurantes y comercios. Entrega según pedido.",
        "moyobamba",
    ),
    (
        "OTROS",
        "mascota-extraviada",
        "Se busca perro extraviado",
        "Se busca perro mediano de color marrón con collar azul, visto por última vez cerca de la plaza. La familia agradece cualquier información.",
        "camana",
    ),
]


def build_ad(index: int, spec: tuple[str, str, str, str, str]) -> dict[str, object]:
    category, slug, title, description, location = spec
    department_id, province_id = LOCATION_IDS[location]
    phone = f"+51 000 00 {index:04d}" if index % 3 else None
    email = f"demo-{index:02d}@example.invalid" if index % 2 == 0 or phone is None else None
    return {
        "id": stable_id(f"ad:demo:{slug}"),
        "owner_advertiser_id": None,
        "source": "DEMO",
        "status": "PUBLIC",
        "category": category,
        "title": title,
        "description": description,
        "department_id": department_id,
        "province_id": province_id,
        "contact_name": "Contacto de demostración",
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
        await session.execute(
            statement.on_conflict_do_update(
                index_elements=[model.id],
                set_=update_values,
            )
        )


async def seed(session_factory: Any = SessionFactory) -> None:
    async with session_factory() as session, session.begin():
        await upsert_rows(session, Department, DEPARTMENTS)
        await upsert_rows(session, Province, PROVINCES)
        await upsert_rows(session, Ad, ADS)
        await session.execute(
            delete(Ad).where(
                Ad.source == AdSource.DEMO,
                Ad.id.not_in([row["id"] for row in ADS]),
            )
        )


if __name__ == "__main__":
    asyncio.run(seed())
