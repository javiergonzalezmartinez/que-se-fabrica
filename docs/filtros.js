/* Filtros puros del mapa. Sin DOM y sin Leaflet: se pueden probar con Node. */
(function (raiz) {
  "use strict";

  var EN_MARCHA = "en funcionamiento";

  function normaliza(texto) {
    return String(texto == null ? "" : texto)
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  function nombreDeSector(id, sectores) {
    for (var i = 0; i < (sectores || []).length; i++) {
      if (sectores[i].id === id) return sectores[i].nombre;
    }
    return "";
  }

  function coincideTexto(texto, consulta) {
    var q = normaliza(consulta);
    if (!q) return true;
    texto = normaliza(texto);
    return q.split(/\s+/).every(function (parte) {
      return texto.indexOf(parte) !== -1;
    });
  }

  function coincide(empresa, consulta, sectores) {
    return coincideTexto(
      [empresa.nombre, empresa.en_breve, empresa.producto, empresa.municipio, empresa.poligono, empresa.notas,
        nombreDeSector(empresa.sector, sectores)].join(" "),
      consulta
    );
  }

  /* La fábrica y, si los tiene, sus otros centros. */
  function sitios(empresa) {
    return [empresa].concat(empresa.centros || []);
  }

  function filtrar(empresas, opciones) {
    var o = opciones || {};
    var activos = o.sectores || [];
    return empresas.filter(function (e) {
      if (!coincide(e, o.q, o.sectoresCatalogo)) return false;
      if (activos.length && activos.indexOf(e.sector) === -1) return false;
      if (o.municipio && !sitios(e).some(function (s) { return s.municipio === o.municipio; })) return false;
      if (o.estado && e.estado !== o.estado) return false;
      if (o.soloConEmpleo && !e.empleo) return false;
      if (o.hace && e.en_breve !== o.hace) return false;
      return true;
    });
  }

  /* La capa de OpenStreetMap solo sabe nombre, municipio y sector probable.
     Con un filtro que no puede responder (situación, empleo, producto) no se enseña nada. */
  function filtrarOsm(osm, opciones) {
    var o = opciones || {};
    if (o.estado || o.soloConEmpleo || o.hace) return [];
    var activos = o.sectores || [];
    return osm.filter(function (i) {
      if (activos.length && activos.indexOf(i.sector) === -1) return false;
      if (o.municipio && i.municipio !== o.municipio) return false;
      return coincideTexto([i.nombre, i.municipio, nombreDeSector(i.sector, o.sectoresCatalogo)].join(" "), o.q);
    });
  }

  /* Solo empleo comparable: ni grupos con plantas fuera ni proyectos sin arrancar. */
  function contarEmpleo(empresas) {
    return empresas.reduce(function (total, e) {
      if (!e.empleo || e.empleo_alcance === "grupo" || e.estado !== EN_MARCHA) return total;
      return total + e.empleo;
    }, 0);
  }

  function distanciaKm(a, b) {
    var rad = Math.PI / 180;
    var dLat = (b.lat - a.lat) * rad;
    var dLon = (b.lon - a.lon) * rad;
    var h = Math.pow(Math.sin(dLat / 2), 2) +
      Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.pow(Math.sin(dLon / 2), 2);
    return 2 * 6371.0088 * Math.asin(Math.sqrt(h));
  }

  /* De los centros de la empresa, el más próximo, y a cuánto queda. */
  function masCerca(posicion, empresa) {
    return sitios(empresa).reduce(function (a, b) { return distanciaKm(posicion, b) < distanciaKm(posicion, a) ? b : a; });
  }
  function kmHasta(posicion, empresa) { return distanciaKm(posicion, masCerca(posicion, empresa)); }

  function ordenar(lista, orden, posicion) {
    function porNombre(a, b) { return a.nombre.localeCompare(b.nombre, "es"); }
    var copia = lista.slice();
    if (orden === "cerca" && posicion) {
      return copia.sort(function (a, b) { return kmHasta(posicion, a) - kmHasta(posicion, b) || porNombre(a, b); });
    }
    if (orden === "empleo") {
      return copia.sort(function (a, b) { return (b.empleo || 0) - (a.empleo || 0) || porNombre(a, b); });
    }
    return copia.sort(porNombre);
  }

  /* Lo que se fabrica, sin repetir y de más a menos empleo: los azulejos de la portada. */
  function productos(empresas) {
    var vistos = {};
    return ordenar(empresas, "empleo").filter(function (e) {
      if (!e.en_breve || vistos[e.en_breve]) return false;
      vistos[e.en_breve] = true;
      return true;
    }).map(function (e) { return { hace: e.en_breve, sector: e.sector }; });
  }

  function agruparPorMunicipio(empresas) {
    var mapa = {};
    empresas.forEach(function (e) {
      mapa[e.municipio] = (mapa[e.municipio] || 0) + 1;
    });
    return Object.keys(mapa)
      .map(function (m) {
        return { municipio: m, n: mapa[m] };
      })
      .sort(function (a, b) {
        return b.n - a.n || a.municipio.localeCompare(b.municipio, "es");
      });
  }

  function formateaNumero(n) {
    // Agrupación de miles al estilo español, sin depender del ICU del navegador.
    var entero = Math.round(Number(n) || 0).toString();
    return entero.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  function formateaKm(km) {
    if (km < 1) return "menos de 1 km";
    return (km < 10 ? km.toFixed(1).replace(".", ",").replace(",0", "") : formateaNumero(km)) + " km";
  }

  var MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
    "septiembre", "octubre", "noviembre", "diciembre"];

  /* «2026-12-04» -> «4 de diciembre de 2026». Admite también «2026-12» y «2026». */
  function formateaFecha(iso) {
    var p = String(iso || "").split("-");
    var mes = MESES[Number(p[1]) - 1];
    if (p.length === 1 || !mes) return p[0];
    return (p[2] ? Number(p[2]) + " de " : "") + mes + " de " + p[0];
  }

  /* La vista (filtros y ficha abierta) viaja en la parte # de la dirección. */
  function leerVista(hash) {
    var v = { q: "", hace: "", sectores: [], municipio: "", estado: "", soloConEmpleo: false, verOsm: false, orden: "empleo", ficha: "" };
    var p = new URLSearchParams(String(hash || "").replace(/^#/, "").replace(/\+/g, "%2B"));
    v.q = p.get("q") || "";
    v.hace = p.get("hace") || "";
    v.sectores = (p.get("sec") || "").split(",").filter(Boolean);
    v.municipio = p.get("mun") || "";
    v.estado = p.get("est") || "";
    v.soloConEmpleo = p.get("empleo") === "1";
    v.verOsm = p.get("osm") === "1";
    if (p.get("ord") === "nombre") v.orden = "nombre";
    v.ficha = p.get("f") || "";
    return v;
  }

  function escribirVista(v) {
    var p = [];
    function pon(clave, valor) { if (valor) p.push(clave + "=" + encodeURIComponent(valor)); }
    pon("q", v.q);
    pon("hace", v.hace);
    if (v.sectores.length) p.push("sec=" + v.sectores.map(encodeURIComponent).join(","));
    pon("mun", v.municipio);
    pon("est", v.estado);
    if (v.soloConEmpleo) p.push("empleo=1");
    if (v.verOsm) p.push("osm=1");
    if (v.orden === "nombre") p.push("ord=nombre");
    pon("f", v.ficha);
    return p.length ? "#" + p.join("&") : "";
  }

  var api = {
    normaliza: normaliza,
    coincide: coincide,
    filtrar: filtrar,
    filtrarOsm: filtrarOsm,
    contarEmpleo: contarEmpleo,
    distanciaKm: distanciaKm,
    kmHasta: kmHasta,
    masCerca: masCerca,
    sitios: sitios,
    ordenar: ordenar,
    productos: productos,
    agruparPorMunicipio: agruparPorMunicipio,
    formateaNumero: formateaNumero,
    formateaKm: formateaKm,
    formateaFecha: formateaFecha,
    leerVista: leerVista,
    escribirVista: escribirVista
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    raiz.Filtros = api;
  }
})(typeof window !== "undefined" ? window : globalThis);
