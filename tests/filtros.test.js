/* Pruebas de los filtros del navegador: node tests/filtros.test.js */
const assert = require("assert");
const path = require("path");
const F = require(path.join(__dirname, "..", "docs", "filtros.js"));

const SECTORES = [
  { id: "alimentacion", nombre: "Alimentación", descripcion: "Lácteos y helados" },
  { id: "metal-mecanica", nombre: "Metal y maquinaria", descripcion: "Aluminio y forja" }
];

const EMPRESAS = [
  { id: "a", nombre: "Helados Casty", sector: "alimentacion", producto: "Helados y postres congelados", municipio: "Talavera de la Reina", estado: "en funcionamiento", empleo: 250, empleo_alcance: "empresa" },
  { id: "b", nombre: "Schreiber Foods España", sector: "alimentacion", producto: "Yogur", municipio: "Talavera de la Reina", estado: "en funcionamiento", empleo: 810, empleo_alcance: "grupo" },
  { id: "c", nombre: "Proalsa", sector: "metal-mecanica", producto: "Lacado de aluminio", municipio: "Talavera de la Reina", estado: "en funcionamiento", empleo: null },
  { id: "d", nombre: "Agua Doy", sector: "alimentacion", producto: "Agua mineral", municipio: "Calera y Chozas", estado: "en funcionamiento", empleo: null },
  { id: "e", nombre: "Substrate AI", sector: "metal-mecanica", producto: "Centro de datos", municipio: "Talavera de la Reina", estado: "en proyecto", empleo: 50, empleo_alcance: "empresa" }
];

function ids(lista) { return lista.map((e) => e.id).sort().join(","); }

// normaliza: mayúsculas y acentos no deben importar
assert.strictEqual(F.normaliza("Cerámica ARTÍSTICA"), "ceramica artistica");

// búsqueda por nombre, producto, municipio y nombre de sector
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "helados", sectoresCatalogo: SECTORES })), "a");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "CERAMICA", sectoresCatalogo: SECTORES })), "");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "ceramica", sectoresCatalogo: SECTORES })), "");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "aluminio", sectoresCatalogo: SECTORES })), "c");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "calera", sectoresCatalogo: SECTORES })), "d");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "metal", sectoresCatalogo: SECTORES })), "c,e");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "yogur", sectoresCatalogo: SECTORES })), "b");

// varias palabras: se exigen todas
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "helados talavera", sectoresCatalogo: SECTORES })), "a");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { q: "helados calera", sectoresCatalogo: SECTORES })), "");

// filtro por sector
assert.strictEqual(ids(F.filtrar(EMPRESAS, { sectores: ["alimentacion"], sectoresCatalogo: SECTORES })), "a,b,d");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { sectores: ["alimentacion", "metal-mecanica"], sectoresCatalogo: SECTORES })), "a,b,c,d,e");

// municipio y estado
assert.strictEqual(ids(F.filtrar(EMPRESAS, { municipio: "Calera y Chozas", sectoresCatalogo: SECTORES })), "d");
assert.strictEqual(ids(F.filtrar(EMPRESAS, { estado: "en proyecto", sectoresCatalogo: SECTORES })), "e");

// solo con empleo
assert.strictEqual(ids(F.filtrar(EMPRESAS, { soloConEmpleo: true, sectoresCatalogo: SECTORES })), "a,b,e");

// ni el empleo de un grupo con plantas fuera ni el de un proyecto se suman al total de la comarca
assert.strictEqual(F.contarEmpleo(EMPRESAS), 250);
assert.strictEqual(F.contarEmpleo([]), 0);

// agrupación por municipio, ordenada
const grupos = F.agruparPorMunicipio(EMPRESAS);
assert.strictEqual(grupos[0].municipio, "Talavera de la Reina");
assert.strictEqual(grupos[0].n, 4);
assert.strictEqual(grupos[1].municipio, "Calera y Chozas");

// formato de números en español
assert.strictEqual(F.formateaNumero(1086), "1.086");

// producto de la portada
const CON_BREVE = [
  { nombre: "Uno", sector: "a", en_breve: "piensos", empleo: null, lat: 39.96, lon: -4.83 },
  { nombre: "Dos", sector: "a", en_breve: "piensos", empleo: 20, lat: 39.91, lon: -4.69 },
  { nombre: "Tres", sector: "b", en_breve: "vino", empleo: 90, lat: 39.87, lon: -4.65 },
  { nombre: "Cuatro", sector: "c", en_breve: null, empleo: 500, lat: 39.98, lon: -4.74 }
];
assert.deepStrictEqual(F.productos(CON_BREVE), [{ hace: "vino", sector: "b" }, { hace: "piensos", sector: "a" }]);
assert.strictEqual(F.filtrar(CON_BREVE, { hace: "piensos" }).length, 2);

// orden por empleo, nombre y cercanía, sin tocar la lista original
const nombres = (l) => l.map((e) => e.nombre).join(",");
assert.strictEqual(nombres(F.ordenar(CON_BREVE, "empleo")), "Cuatro,Tres,Dos,Uno");
assert.strictEqual(nombres(F.ordenar(CON_BREVE, "nombre")), "Cuatro,Dos,Tres,Uno");
assert.strictEqual(nombres(F.ordenar(CON_BREVE, "cerca", { lat: 39.88, lon: -4.66 })), "Tres,Dos,Cuatro,Uno");
assert.strictEqual(nombres(CON_BREVE), "Uno,Dos,Tres,Cuatro");
assert.ok(Math.abs(F.distanciaKm({ lat: 39.9633, lon: -4.8306 }, { lat: 40.4168, lon: -3.7038 }) - 108.2) < 0.5);

// una empresa con varios centros cuenta en todos sus pueblos y a la distancia del más cercano
const CON_CENTROS = [
  { nombre: "Tres sedes", municipio: "Talavera de la Reina", lat: 39.931, lon: -4.888, centros: [{ nombre: "Otra", municipio: "Pepino", lat: 39.994, lon: -4.795 }] },
  { nombre: "Una sede", municipio: "Pepino", lat: 39.99, lon: -4.82, centros: [] }
];
const EN_PEPINO = { lat: 39.994, lon: -4.796 };
assert.strictEqual(F.filtrar(CON_CENTROS, { municipio: "Pepino" }).length, 2);
assert.strictEqual(F.filtrar(CON_CENTROS, { municipio: "Talavera de la Reina" }).length, 1);
assert.ok(F.kmHasta(EN_PEPINO, CON_CENTROS[0]) < 0.2);
assert.strictEqual(F.masCerca(EN_PEPINO, CON_CENTROS[0]).nombre, "Otra");
assert.strictEqual(nombres(F.ordenar(CON_CENTROS, "cerca", EN_PEPINO)), "Tres sedes,Una sede");

// la capa de OSM obedece a los filtros que puede contestar y calla con los demás
const INSTALACIONES = [
  { nombre: "Ceramica Peño", municipio: "Talavera de la Reina", sector: "alimentacion" },
  { nombre: "Almazara", municipio: "Santa Ana de Pusa", sector: "metal-mecanica" }
];
assert.strictEqual(F.filtrarOsm(INSTALACIONES, { q: "peno" }).length, 1);
assert.strictEqual(F.filtrarOsm(INSTALACIONES, { municipio: "Santa Ana de Pusa" }).length, 1);
assert.strictEqual(F.filtrarOsm(INSTALACIONES, { sectores: ["alimentacion"] }).length, 1);
assert.strictEqual(F.filtrarOsm(INSTALACIONES, { soloConEmpleo: true }).length, 0);

// la vista va y vuelve por la dirección, y una dirección rota no rompe la página
const VISTA = { q: "aceite 50% & más", hace: "agua mineral", sectores: ["alimentacion", "bebidas"], municipio: "Belvís de la Jara", estado: "en proyecto", soloConEmpleo: true, verOsm: true, orden: "nombre", ficha: "casty" };
assert.deepStrictEqual(F.leerVista(F.escribirVista(VISTA)), VISTA);
assert.strictEqual(F.escribirVista(F.leerVista("")), "");
assert.strictEqual(F.leerVista("#mun=Calera%20y%20Chozas").municipio, "Calera y Chozas");
assert.doesNotThrow(() => F.leerVista("#q=%E0%A4%A&&=&f"));

// fechas y distancias en español
assert.strictEqual(F.formateaFecha("2026-12-04"), "4 de diciembre de 2026");
assert.strictEqual(F.formateaFecha("2022-06"), "junio de 2022");
assert.strictEqual(F.formateaFecha("2021"), "2021");
assert.strictEqual(F.formateaKm(0.4), "menos de 1 km");
assert.strictEqual(F.formateaKm(3.42), "3,4 km");
assert.strictEqual(F.formateaKm(6), "6 km");
assert.strictEqual(F.formateaKm(1234), "1.234 km");

console.log("filtros.test.js: todas las comprobaciones pasan");
