# Metodología

Este documento explica de dónde sale cada dato del mapa, cómo se ha tratado y qué no se puede concluir de él.

## 1. Ámbito

El mapa cubre la ciudad de Talavera de la Reina y su entorno industrial hasta **30 km** en línea recta desde el centro urbano (39,9633 / -4,8306). Ese radio cubre la comarca y su corona industrial inmediata (Cazalegas, Calera y Chozas, Pepino, Malpica de Tajo, El Carpio de Tajo…), y deja fuera instalaciones que ya pertenecen a otras comarcas.

La definición es operativa, no administrativa: «comarca de Talavera» tiene al menos tres lecturas oficiales distintas (comarca agraria del Ministerio, comarca turística de la Diputación y Tierras de Talavera). El mapa no elige una: usa un radio y lo dice.

## 2. Las dos capas

### Capa contrastada (marcador relleno)

Cada ficha se construye a mano a partir de fuentes públicas:

| Campo | De dónde sale |
| --- | --- |
| `nombre`, `producto` | Web de la empresa y prensa; se resume lo que fabrica, sin copiar el marketing |
| `en_breve` | El producto en dos o tres palabras, para la frase de la portada. Vacío si no es una fábrica (logística, centros de datos) |
| `municipio` | Dirección publicada; comprobada con el término municipal de OpenStreetMap |
| `poligono` | Dirección postal cuando existe |
| `empleo` y `empleo_anio` | Plantilla publicada por la empresa o por la prensa, con su año. Nunca estimado |
| `empleo_alcance` | `planta` si la cifra es solo de ese centro, `empresa` si es de la empresa en la comarca, `grupo` si incluye plantas de fuera |
| `superficie_m2` | Superficie construida o de parcela publicada por la empresa o el proyecto |
| `desde` | Año de puesta en marcha según la fuente |
| `estado` | `en funcionamiento`, `en reactivación`, `en proyecto`, `en tramitación` |
| `lat`/`lon` | Instalación de OSM cuando existe; si no, geocodificación de la dirección publicada (Nominatim) |
| `precision` | `exacta` (instalación de OSM), `calle` (geocodificación a nivel de calle), `poligono` (dentro del polígono industrial), `aproximada` (entorno industrial) |
| `confianza` | `alta`: dato de la empresa o de un organismo público; `media`: prensa local sin contraste con la empresa; `baja`: dato de directorio |
| `fuentes` | Enlaces con título y fecha, siempre `https` |

### Capa OpenStreetMap (marcador hueco)

Se descarga de Overpass API todo elemento con nombre y etiqueta industrial dentro de la caja de la comarca: `man_made=works`, `landuse=industrial` con nombre, `building=industrial` con nombre, `power=plant`, `industrial=*` y `landuse=quarry`. Después:

1. Se descarta el suelo industrial sin actividad (polígonos, sectores) y los servicios (depósitos, puntos limpios, desguaces, intercambiadores).
2. Se descarta lo que cae fuera del radio de 30 km.
3. Se descarta lo que ya tiene ficha contrastada: manda el `osm_id` escrito en la ficha; si no lo tiene, el mismo nombre a menos de 1,5 km o el mismo punto a menos de 80 m.
4. Se descartan duplicados internos (mismo nombre a menos de 400 m).
5. Se asigna municipio por punto en polígono sobre los términos municipales de OSM (admin_level 8).
6. Se infiere el sector por palabras del nombre y por la etiqueta `product`. Lo que no se reconoce queda como «Otros».

La actividad de esta capa **no está contrastada**: el mapa la presenta como pista, no como dato.

## 3. Validación automática

`que_se_fabrica/esquema.py` rechaza una ficha si le falta un campo, si su sector o su estado no están en el catálogo, si sus coordenadas caen fuera de la caja de la comarca, si el empleo no es un entero positivo, si alguna fuente no es una URL `https` con título o si una fecha no existe o está en el futuro. Las pruebas de `tests/` comprueban además que el resumen cuadra, que la capa OSM no duplica fichas, que la demo publicada sale exactamente de los datos y que este documento y el README están al día.

## 4. Cifras de cabecera

- **Empleo publicado y comparable:** suma de las cifras cuyo alcance es `planta` o `empresa` en fábricas en funcionamiento. Excluye las de alcance `grupo`, que incluyen centros de fuera de la comarca, y las que promete un proyecto sin arrancar.
- **Empleo si se suma todo:** suma de todas. Sirve para comparar órdenes de magnitud, no para decir cuántos empleos industriales hay en la comarca.

Ninguna de las dos cifras es el empleo industrial de la comarca: solo suma lo que está publicado en las fichas.

## 5. Lo que este mapa no dice

- No dice cuántas empresas industriales hay en la comarca.
- No dice cuánto empleo industrial hay: solo suma lo publicado.
- No dice qué fabrica cada instalación de la capa OSM.
- No dice si una empresa sigue activa hoy: dice lo que decía su última fuente, con fecha.

## 6. Fuentes, ficha a ficha

| Ficha | Fuentes |
| --- | --- |
| Schreiber Foods España | CLM21 (09/11/2026) · schreiberfoods.com |
| Helados Casty | casty.com · Instituto de Promoción Económica de Talavera (2021) · Alimarket |
| Uniproca | COPE (16/06/2026) · La Voz del Tajo (2014) · Food Team · oviganic.com |
| Kensing (antes Vitae Naturals) | kensingsolutions.com (2022) · Invest in Spain (2022) · vitaenaturals.com (2019) |
| Proalsa | Polígono Torrehierro · Asociación Española de Aluminio |
| Lacalum | lacalum.es |
| Forjas 2000 | forjas2000.com |
| ZPSF | Ayuntamiento de Talavera (2022) · zpsrailspain.com |
| Industrias Reymat | reymat.com |
| Cajisa | Empresite · El País Motor |
| Piensos Robledo | gruporobledo.es |
| ACOAGA | Polígono Torrehierro |
| Cerámica Franpesa | franpesa.com · Catálogo de Artesanía de Castilla-La Mancha |
| Logística Carosan | COPE (09/03/2026) · carosan.es |
| Manitou Center Talavera | Ayuntamiento de Talavera (03/07/2026) |
| Substrate AI | CLM21 (20/11/2026) · ABC (06/02/2026) · Cadena SER (09/07/2026) |
| Meta Data Center Campus | pv magazine (04/12/2026) · Toledodiario (04/12/2026) · Junta de Castilla-La Mancha (11/08/2026) |
| SCHÜTZ Ibérica | Invest in Spain (2022) · schuetz-packaging.net · Óleo Revista |
| Agua Doy | aguadoy.com · Importaco · Alimarket |
| Comagra Food Ingredients | comagra.es |
| Bodegas Osborne | Ingeser · Cinco Días (2002) |
| Piscinas Talavera (PISTAL) | piscinastalavera.com.es · Freatia |
| Mobicolor Diseños | mobicolor.es · Instituto de Promoción Económica de Talavera |
| Frupesa | frupesa.com |
| Coop. Nuestra Señora de Ronda | Grupo Vidabol · elDiario.es (2025) · Informa |
| Coop. Santa Cruz de la Jara | D.O. Montes de Toledo · Ayuntamiento de La Pueblanueva |
| Piensos Cosad | piensoscosad.com · Ayuntamiento de La Pueblanueva |
| Jisap (La Pueblanueva) | jisap.com (2016) · Ayuntamiento de La Pueblanueva |
| Agua Valtorre | valtorre.es |
| DeRaza Ibérico | deraza.es · eComercio Agrario (10/01/2025) · AKIS (2025) |
| Pistake | pistake.es · Proveedores.com |
| Cerámica Artística San Ginés | ceramicasangines.com · Catálogo de Artesanía de Castilla-La Mancha (2021) |
| Artesanía Talaverana | artesaniatalaverana.com · Ayuntamiento de Talavera (26/03/2026) · Catálogo de Artesanía (2021) |
| Centro Cerámico Talavera | ceramicatalavera.es · Catálogo de Artesanía (2021) · Homo Faber |
| Cerámica Artística Pinero (arTalavera) | artalavera.com · Catálogo de Artesanía (2021) |

Los datos geográficos de base son de OpenStreetMap, © colaboradores de OpenStreetMap, bajo ODbL 1.0. La geocodificación de direcciones se hizo con Nominatim, respetando su política de uso (una petición por segundo y agente identificado).
