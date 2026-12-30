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

// el empleo de un grupo con plantas fuera no se suma al total de la comarca
assert.strictEqual(F.contarEmpleo(EMPRESAS), 300);
assert.strictEqual(F.contarEmpleo([]), 0);

// agrupación por municipio, ordenada
const grupos = F.agruparPorMunicipio(EMPRESAS);
assert.strictEqual(grupos[0].municipio, "Talavera de la Reina");
assert.strictEqual(grupos[0].n, 4);
assert.strictEqual(grupos[1].municipio, "Calera y Chozas");

// formato de números en español
assert.strictEqual(F.formateaNumero(1086), "1.086");

console.log("filtros.test.js: todas las comprobaciones pasan");
