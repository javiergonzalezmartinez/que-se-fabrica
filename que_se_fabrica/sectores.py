"""Catálogo de sectores: una sola fuente para el mapa, los filtros y las estadísticas."""

SECTORES = [
    {"id": "alimentacion", "nombre": "Alimentación", "color": "#c2410c",
     "descripcion": "Lácteos, helados, congelados y otros alimentos elaborados"},
    {"id": "bebidas", "nombre": "Bebidas", "color": "#0e7490",
     "descripcion": "Agua mineral embotellada y vino"},
    {"id": "agroindustria", "nombre": "Agroindustria", "color": "#4d7c0f",
     "descripcion": "Piensos, cooperativas y primera transformación agraria"},
    {"id": "ceramica", "nombre": "Cerámica y materiales", "color": "#a16207",
     "descripcion": "Cerámica artística, azulejo, terrazos, áridos y mármol"},
    {"id": "metal-mecanica", "nombre": "Metal y maquinaria", "color": "#475569",
     "descripcion": "Aluminio, forja, matricería, carrocerías y maquinaria"},
    {"id": "envases", "nombre": "Envases y química", "color": "#7c3aed",
     "descripcion": "Envases industriales, plásticos y química"},
    {"id": "quimica-farma", "nombre": "Ingredientes y farma", "color": "#be123c",
     "descripcion": "Ingredientes naturales, vitaminas y nutracéuticos"},
    {"id": "energia", "nombre": "Energía", "color": "#0369a1",
     "descripcion": "Hidroeléctricas, fotovoltaicas y otras instalaciones de generación"},
    {"id": "datos", "nombre": "Datos y digital", "color": "#1d4ed8",
     "descripcion": "Centros de datos y proyectos digitales"},
    {"id": "logistica", "nombre": "Logística", "color": "#57534e",
     "descripcion": "Plataformas logísticas y almacenaje industrial"},
    {"id": "otros", "nombre": "Otros", "color": "#6b7280",
     "descripcion": "Instalaciones industriales sin actividad identificada"},
]

POR_ID = {s["id"]: s for s in SECTORES}

ESTADOS = ["en funcionamiento", "en reactivación", "en proyecto", "en tramitación"]
PRECISIONES = ["exacta", "calle", "poligono", "aproximada"]
CONFIANZAS = ["alta", "media", "baja"]

# Caja envolvente de la comarca de Talavera con margen (sur, oeste, norte, este).
BBOX = (39.60, -5.20, 40.30, -4.45)
