# Qué se fabrica cerca de ti

Mapa interactivo de la industria de la **comarca de Talavera de la Reina** (Toledo): qué produce cada fábrica, cuánto emplea, dónde está y de qué fuente sale cada dato.

**Demo:** https://javiergonzalezmartinez.github.io/que-se-fabrica/

La idea es sencilla: cuando alguien pregunta «¿y aquí qué se fabrica?», la respuesta suele ser «cerámica» y poco más. En la comarca hay yogur para medio Mercadona, helados, agua mineral, IBC para medio mundo, lacado de aluminio, maquinaria ferroviaria, piensos, vino, congelados y dos centros de datos en camino. Este mapa los pone juntos, con nombre y con fuente.

## Qué hay dentro

- **29 fichas contrastadas** de plantas y empresas, cada una con producto, empleo publicado, superficie cuando se conoce, año de puesta en marcha, coordenadas y enlaces a la fuente.
- **42 instalaciones** tomadas de OpenStreetMap como capa aparte: aparecen con marcador hueco y la etiqueta «sin contrastar», porque la actividad se deduce del nombre y de las etiquetas de OSM, no de la empresa.
- **Buscador y filtros** por texto, sector, municipio y situación (en funcionamiento, en proyecto, en tramitación). El estado de los filtros se guarda en la URL, así que un enlace puede compartir una vista concreta.
- **Ficha por empresa** con el detalle, las advertencias de cada cifra y las fuentes enlazadas.

Cifras que salen hoy del conjunto:

| Dato | Valor |
| --- | --- |
| Fichas contrastadas | 29 |
| Sectores representados | 10 |
| Municipios con ficha | 9 (Talavera de la Reina, Cazalegas, Calera y Chozas, Malpica de Tajo, Pepino, El Carpio de Tajo, Montearagón, La Pueblanueva y Belvís de la Jara) |
| Empleo publicado y comparable | 1.086 |
| Empleo si se suman cifras de grupo | 1.896 |
| Instalaciones de OpenStreetMap | 42 |

> El empleo «comparable» excluye las cifras que se refieren a toda una empresa con plantas fuera de la comarca (el caso de Schreiber Foods, cuya plantilla publicada suma Noblejas y Talavera). Cada ficha dice a qué se refiere su número.

## Por qué este proyecto

Es un ejercicio de tres cosas que se piden mucho y se hacen poco:

1. **Datos con procedencia.** Cada cifra lleva su fuente y su fecha. Lo que no está contrastado no se disfraza de dato: va en otra capa y marcado.
2. **Incertidumbre visible.** Cada ficha declara su confianza (alta, media, baja) y la precisión del marcador (exacta, a nivel de calle, dentro del polígono, aproximada).
3. **Reproducibilidad.** Los datos se generan con scripts: la capa de OSM se descarga de Overpass, los municipios se asignan por punto-en-polígono y la demo se construye desde los JSON. Nada se edita a mano en el HTML.

## Cómo se construye

```bash
# 1. Descargar las instalaciones industriales con nombre de OpenStreetMap
python3 scripts/extraer_osm.py

# 2. Asignar a cada una su municipio (punto en polígono sobre los términos de OSM)
python3 scripts/asignar_municipios.py

# 3. Regenerar los datos de la demo (docs/datos.js)
python3 scripts/generar_demo.py

# 4. Comprobar que todo cuadra
python3 scripts/validar_datos.py
python3 -m unittest discover -s tests
node tests/filtros.test.js
```

Solo hace falta Python 3.9 o superior y Node para las pruebas del navegador. La demo no tiene build: son cuatro ficheros estáticos y Leaflet desde CDN.

Para verla en local:

```bash
cd docs && python3 -m http.server 8000
# http://localhost:8000
```

## Estructura

```
datos/
  empresas.json          fichas contrastadas (la fuente de verdad editorial)
  osm_industrial.json    extracción limpia de OpenStreetMap
  geocodificacion.json   resultado de geocodificar las direcciones publicadas
que_se_fabrica/
  esquema.py             validación de fichas y del conjunto
  geo.py                 distancias y ámbito
  capa_osm.py            limpieza, deduplicación y clasificación de la capa OSM
  estadisticas.py        resúmenes y sumas de empleo
  demo.py                genera docs/datos.js
  sectores.py            catálogo de sectores (una sola fuente para todo)
scripts/                 los cuatro pasos de arriba
docs/                    la demo publicada en GitHub Pages
tests/                   42 pruebas de Python y una batería en Node
```

## Límites, dichos a la cara

- **No es un censo.** Es una selección de las industrias con información pública localizable. La comarca tiene más naves y más talleres de los que aparecen, y hay pueblos enteros todavía sin ficha propia.
- **El empleo publicado envejece.** Cada ficha lleva el año de la cifra; algunas son de 2022.
- **OpenStreetMap no es una fuente empresarial.** Sirve para saber que una instalación existe y dónde está; no para saber qué fabrica. Por eso va aparte.
- **Los proyectos cambian.** Meta y Substrate AI están en tramitación: sus fichas llevan la fecha de la última noticia y un marcador aproximado.
- **El ámbito es discutible.** «Comarca de Talavera» admite varias definiciones; aquí se usa la ciudad y su entorno industrial de hasta 30 km, que es lo que cabe en un mapa legible.

## Fuentes principales

Prensa local y regional (La Tribuna de Talavera, La Voz del Tajo, COPE Castilla-La Mancha, CLM21, Toledodiario, El Español-CLM, ABC Toledo, Alimarket, pv magazine), webs de las propias empresas, el Ayuntamiento de Talavera, la Junta de Castilla-La Mancha, el Instituto de Promoción Económica de Talavera y OpenStreetMap (ODbL). La lista completa, ficha a ficha, está en [docs/METODOLOGIA.md](docs/METODOLOGIA.md) y en cada ficha de la demo.

## Licencia

Código y textos: MIT, © 2026 Javier González Martínez. Los datos de OpenStreetMap son de sus colaboradores y se usan bajo ODbL 1.0.
