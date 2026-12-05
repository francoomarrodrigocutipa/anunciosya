import uuid

NAMESPACE = uuid.UUID("d6063fbe-a664-45ca-91e1-367ff0d3720d")


def stable_id(value: str) -> uuid.UUID:
    return uuid.uuid5(NAMESPACE, value)


# UBIGEO. Selección de hasta tres provincias por departamento según población
# proyectada para 2020 (INEI, Boletín especial n.º 26, sección 3.2).
# Se conserva Huaral por compatibilidad con las ubicaciones existentes.
# https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1715/libro.pdf
DEPARTMENT_NAMES = {
    "01": "Amazonas",
    "02": "Áncash",
    "03": "Apurímac",
    "04": "Arequipa",
    "05": "Ayacucho",
    "06": "Cajamarca",
    "07": "Callao",
    "08": "Cusco",
    "09": "Huancavelica",
    "10": "Huánuco",
    "11": "Ica",
    "12": "Junín",
    "13": "La Libertad",
    "14": "Lambayeque",
    "15": "Lima",
    "16": "Loreto",
    "17": "Madre de Dios",
    "18": "Moquegua",
    "19": "Pasco",
    "20": "Piura",
    "21": "Puno",
    "22": "San Martín",
    "23": "Tacna",
    "24": "Tumbes",
    "25": "Ucayali",
}

# Nombre de la provincia y ciudad de referencia si el nombre difiere.
PROVINCE_NAMES = {
    "0101": ("Chachapoyas", None),
    "0102": ("Bagua", None),
    "0107": ("Utcubamba", "Bagua Grande"),
    "0201": ("Huaraz", None),
    "0210": ("Huari", None),
    "0218": ("Santa", "Chimbote"),
    "0301": ("Abancay", None),
    "0302": ("Andahuaylas", None),
    "0305": ("Cotabambas", "Tambobamba"),
    "0401": ("Arequipa", None),
    "0402": ("Camaná", None),
    "0405": ("Caylloma", "Chivay"),
    "0501": ("Huamanga", "Ayacucho"),
    "0504": ("Huanta", None),
    "0505": ("La Mar", "San Miguel"),
    "0601": ("Cajamarca", None),
    "0604": ("Chota", None),
    "0608": ("Jaén", None),
    "0701": ("Callao", None),
    "0801": ("Cusco", None),
    "0806": ("Canchis", "Sicuani"),
    "0809": ("La Convención", "Quillabamba"),
    "0901": ("Huancavelica", None),
    "0903": ("Angaraes", "Lircay"),
    "0907": ("Tayacaja", "Pampas"),
    "1001": ("Huánuco", None),
    "1002": ("Ambo", None),
    "1006": ("Leoncio Prado", "Tingo María"),
    "1101": ("Ica", None),
    "1102": ("Chincha", "Chincha Alta"),
    "1105": ("Pisco", None),
    "1201": ("Huancayo", None),
    "1203": ("Chanchamayo", "La Merced"),
    "1206": ("Satipo", None),
    "1301": ("Trujillo", None),
    "1302": ("Ascope", None),
    "1309": ("Sánchez Carrión", "Huamachuco"),
    "1401": ("Chiclayo", None),
    "1402": ("Ferreñafe", None),
    "1403": ("Lambayeque", None),
    "1501": ("Lima", None),
    "1505": ("Cañete", "San Vicente de Cañete"),
    "1506": ("Huaral", None),
    "1508": ("Huaura", "Huacho"),
    "1601": ("Maynas", "Iquitos"),
    "1602": ("Alto Amazonas", "Yurimaguas"),
    "1603": ("Loreto", "Nauta"),
    "1701": ("Tambopata", "Puerto Maldonado"),
    "1702": ("Manu", "Salvación"),
    "1703": ("Tahuamanu", "Iñapari"),
    "1801": ("Mariscal Nieto", "Moquegua"),
    "1802": ("General Sánchez Cerro", "Omate"),
    "1803": ("Ilo", None),
    "1901": ("Pasco", "Cerro de Pasco"),
    "1902": ("Daniel Alcides Carrión", "Yanahuanca"),
    "1903": ("Oxapampa", None),
    "2001": ("Piura", None),
    "2004": ("Morropón", "Chulucanas"),
    "2006": ("Sullana", None),
    "2101": ("Puno", None),
    "2102": ("Azángaro", None),
    "2111": ("San Román", "Juliaca"),
    "2201": ("Moyobamba", None),
    "2208": ("Rioja", None),
    "2209": ("San Martín", "Tarapoto"),
    "2301": ("Tacna", None),
    "2303": ("Jorge Basadre", "Locumba"),
    "2304": ("Tarata", None),
    "2401": ("Tumbes", None),
    "2402": ("Contralmirante Villar", "Zorritos"),
    "2403": ("Zarumilla", None),
    "2501": ("Coronel Portillo", "Pucallpa"),
    "2502": ("Atalaya", None),
    "2503": ("Padre Abad", "Aguaytía"),
}

# Claves históricas utilizadas para calcular los UUID y códigos ya publicados.
# Ayacucho conserva las claves "cusco" del catálogo anterior.
EXISTING_DEPARTMENTS = {
    "04": ("department:arequipa", "ARE"),
    "05": ("department:cusco", "AYA"),
    "09": ("department:huancavelica", "HUV"),
    "12": ("department:junin", "JUN"),
    "15": ("department:lima", "LIM"),
    "22": ("department:san-martin", "SAM"),
}
EXISTING_PROVINCES = {
    "0401": ("province:arequipa:arequipa", "ARE-ARE"),
    "0402": ("province:arequipa:camana", "ARE-CAM"),
    "0501": ("province:cusco:cusco", "AYA-HUA"),
    "0504": ("province:cusco:urubamba", "AYA-HUT"),
    "0901": ("province:huancavelica:huancavelica", "HUV-HUV"),
    "1201": ("province:junin:huancayo", "JUN-HYO"),
    "1501": ("province:lima:lima", "LIM-LIM"),
    "1506": ("province:lima:huaral", "LIM-HUA"),
    "2201": ("province:san-martin:moyobamba", "SAM-MOY"),
}


def department_row(ubigeo: str, name: str) -> dict[str, object]:
    key, code = EXISTING_DEPARTMENTS.get(ubigeo, (f"department:ubigeo:{ubigeo}", ubigeo))
    return {"id": stable_id(key), "code": code, "name": name}


DEPARTMENTS_BY_UBIGEO = {
    ubigeo: department_row(ubigeo, name) for ubigeo, name in DEPARTMENT_NAMES.items()
}
DEPARTMENTS = tuple(DEPARTMENTS_BY_UBIGEO.values())


def province_row(ubigeo: str, name: str, principal_city: str | None) -> dict[str, object]:
    key, code = EXISTING_PROVINCES.get(ubigeo, (f"province:ubigeo:{ubigeo}", ubigeo))
    return {
        "id": stable_id(key),
        "department_id": DEPARTMENTS_BY_UBIGEO[ubigeo[:2]]["id"],
        "code": code,
        "name": name,
        "principal_city": principal_city,
    }


PROVINCES_BY_UBIGEO = {
    ubigeo: province_row(ubigeo, *names) for ubigeo, names in PROVINCE_NAMES.items()
}
PROVINCES = tuple(PROVINCES_BY_UBIGEO.values())

AD_LOCATION_UBIGEOS = {
    "lima": "1501",
    "huaral": "1506",
    "arequipa": "0401",
    "camana": "0402",
    "huamanga": "0501",
    "huancayo": "1201",
    "huancavelica": "0901",
    "moyobamba": "2201",
}
LOCATION_IDS = {
    name: (
        DEPARTMENTS_BY_UBIGEO[ubigeo[:2]]["id"],
        PROVINCES_BY_UBIGEO[ubigeo]["id"],
    )
    for name, ubigeo in AD_LOCATION_UBIGEOS.items()
}
