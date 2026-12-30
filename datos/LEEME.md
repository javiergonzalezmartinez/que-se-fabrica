# Datos

- `empresas.json`: fichas contrastadas. Es el fichero que se edita a mano cuando aparece una empresa nueva o cambia un dato. `en_breve` es lo que hace, en dos o tres palabras y en minúscula («agua mineral»): es su azulejo en la portada, y va a `null` si no fabrica nada. Un producto nuevo necesita su dibujo en `que_se_fabrica/productos.py`. Cada ficha necesita, como mínimo: `id`, `nombre`, `sector`, `producto`, `municipio`, `lat`, `lon`, `estado`, `precision`, `ubicacion_como`, `confianza` y al menos una `fuente` con `titulo` y `url` https.
  - `ubicacion_como`: con qué se ha comprobado el sitio (callejero oficial, OpenStreetMap, foto aérea…).
  - `centros`: otros centros de la misma empresa, cada uno con `nombre`, `municipio`, `lat`, `lon` y `precision`.
  - `foto_m`: ancho en metros de la foto aérea, o `null` si en la foto no se reconoce la nave.
- `osm_industrial.json`: extracción de OpenStreetMap generada por `scripts/extraer_osm.py` y completada con el municipio por `scripts/asignar_municipios.py`. No se edita a mano.
- `contornos.json`: contorno de las naves que están en OpenStreetMap. Lo genera `scripts/descargar_fotos.py`, igual que las imágenes de `docs/fotos/`.
- `consulta.overpass`: la consulta usada para descargar las instalaciones de OpenStreetMap.

Los sectores válidos están en `que_se_fabrica/sectores.py`: alimentación, bebidas, agroindustria, cerámica, construcción, metal y maquinaria, envases y química, ingredientes y farma, energía, datos y digital, logística y otros.

Para añadir una empresa: copia una ficha existente en `empresas.json`, cambia los datos, añade al menos una fuente y ejecuta:

```bash
python3 scripts/validar_datos.py
python3 scripts/descargar_fotos.py id-de-la-ficha
python3 scripts/generar_demo.py
python3 -m unittest discover -s tests
```
