# Datos

- `empresas.json`: fichas contrastadas. Es el fichero que se edita a mano cuando aparece una empresa nueva o cambia un dato. `en_breve` es lo que hace, en dos o tres palabras y en minúscula («agua mineral»): sale en la frase de la portada, y va a `null` si no fabrica nada. Cada ficha necesita, como mínimo: `id`, `nombre`, `sector`, `producto`, `municipio`, `lat`, `lon`, `estado`, `precision`, `confianza` y al menos una `fuente` con `titulo` y `url` https.
- `osm_industrial.json`: extracción de OpenStreetMap generada por `scripts/extraer_osm.py` y completada con el municipio por `scripts/asignar_municipios.py`. No se edita a mano.
- `geocodificacion.json`: direcciones publicadas y su geocodificación (Nominatim). Sirve para justificar las coordenadas de las fichas que no tienen instalación en OSM.
- `osm/`: caché de las consultas a Overpass y la consulta usada, para no repetir descargas.

Los sectores válidos están en `que_se_fabrica/sectores.py`: alimentación, bebidas, agroindustria, cerámica y materiales, metal y maquinaria, envases y química, ingredientes y farma, energía, datos y digital, logística y otros.

Para añadir una empresa: copia una ficha existente en `empresas.json`, cambia los datos, añade al menos una fuente y ejecuta:

```bash
python3 scripts/validar_datos.py
python3 scripts/generar_demo.py
python3 -m unittest discover -s tests
```
