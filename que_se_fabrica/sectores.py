"""Catálogo de sectores: una sola fuente para el mapa, los filtros y las estadísticas."""

# El icono es el trazo (atributo d) de un SVG de 24x24: el mapa no depende solo del color.
SECTORES = [
    {"id": "alimentacion", "nombre": "Alimentación", "color": "#c2410c",
     "descripcion": "Lácteos, helados, cárnicos, congelados y otros alimentos elaborados",
     "icono": "M7 3v7a2.5 2.5 0 0 1-5 0V3M4.5 3v18M18 21v-8c-2 0-4-1-4-5s2-5 4-5z"},
    {"id": "bebidas", "nombre": "Bebidas", "color": "#0e7c9b",
     "descripcion": "Agua mineral embotellada y vino",
     "icono": "M12 3s6.5 7 6.5 11.5a6.5 6.5 0 0 1-13 0C5.5 10 12 3 12 3z"},
    {"id": "agroindustria", "nombre": "Agroindustria", "color": "#4d7c0f",
     "descripcion": "Piensos, almazaras, cooperativas y primera transformación agraria",
     "icono": "M5 19C4 10 10 4 20 4c0 10-6 16-15 15zM5 19l8-8"},
    {"id": "ceramica", "nombre": "Cerámica", "color": "#1f4fb5",
     "descripcion": "Cerámica artística, azulejo y alfarería",
     "icono": "M4 4h16v16H4zM12 4l8 8-8 8-8-8z"},
    {"id": "construccion", "nombre": "Construcción", "color": "#8a6d3b",
     "descripcion": "Ladrillos, áridos, hormigón, ventanas y piscinas",
     "icono": "M3 5h18v14H3zM3 9.7h18M3 14.3h18M9 5v4.7M15 9.7v4.6M9 14.3V19"},
    {"id": "metal-mecanica", "nombre": "Metal y maquinaria", "color": "#475569",
     "descripcion": "Aluminio, forja, matricería, carrocerías y maquinaria",
     "icono": "M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zM12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.2 2.2M16.2 16.2l2.2 2.2M5.6 18.4l2.2-2.2M16.2 7.8l2.2-2.2"},
    {"id": "envases", "nombre": "Envases y química", "color": "#7c3aed",
     "descripcion": "Envases industriales, plásticos y química",
     "icono": "M4 8l8-4 8 4v8l-8 4-8-4zM4 8l8 4 8-4M12 12v8"},
    {"id": "quimica-farma", "nombre": "Ingredientes y farma", "color": "#be185d",
     "descripcion": "Ingredientes naturales, vitaminas y nutracéuticos",
     "icono": "M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3M7.5 15h9"},
    {"id": "energia", "nombre": "Energía", "color": "#a16207",
     "descripcion": "Hidroeléctricas, fotovoltaicas y otras instalaciones de generación",
     "icono": "M13 3L5 13.5h6L10 21l9-11h-6z"},
    {"id": "datos", "nombre": "Datos y digital", "color": "#0f766e",
     "descripcion": "Centros de datos y proyectos digitales",
     "icono": "M4 5h16v6H4zM4 13h16v6H4zM7.5 8h1M7.5 16h1"},
    {"id": "logistica", "nombre": "Logística", "color": "#78350f",
     "descripcion": "Plataformas logísticas y almacenaje industrial",
     "icono": "M2 6h12v10H2zM14 10h4l4 3v3h-8M6.5 18.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3zM17.5 18.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z"},
    {"id": "otros", "nombre": "Otros", "color": "#6b7280",
     "descripcion": "Mobiliario e instalaciones sin actividad identificada",
     "icono": "M3 20V9l6 4V9l6 4V4h5v16z"},
]

POR_ID = {s["id"]: s for s in SECTORES}

ESTADOS = ["en funcionamiento", "en reactivación", "en proyecto", "en tramitación"]
PRECISIONES = ["exacta", "portal", "calle", "poligono", "aproximada"]
CONFIANZAS = ["alta", "media", "baja"]

# Caja envolvente de la comarca de Talavera con margen (sur, oeste, norte, este).
BBOX = (39.60, -5.20, 40.30, -4.45)
