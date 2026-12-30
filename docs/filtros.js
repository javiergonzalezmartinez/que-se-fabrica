/* Filtros puros del mapa. Sin DOM y sin Leaflet: se pueden probar con Node. */
(function (raiz) {
  "use strict";

  function normaliza(texto) {
    return String(texto == null ? "" : texto)
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .trim();
  }

  function textoDe(empresa, sectores) {
    var sector = "";
    if (sectores) {
      for (var i = 0; i < sectores.length; i++) {
        if (sectores[i].id === empresa.sector) {
          sector = sectores[i].nombre;
          break;
        }
      }
    }
    return normaliza(
      [empresa.nombre, empresa.producto, empresa.municipio, empresa.poligono, empresa.notas, sector].join(" ")
    );
  }

  function coincide(empresa, consulta, sectores) {
    var q = normaliza(consulta);
    if (!q) return true;
    var texto = textoDe(empresa, sectores);
    return q.split(/\s+/).every(function (parte) {
      return texto.indexOf(parte) !== -1;
    });
  }

  function filtrar(empresas, opciones) {
    var o = opciones || {};
    var sectores = o.sectoresCatalogo || [];
    var activos = o.sectores || [];
    return empresas.filter(function (e) {
      if (!coincide(e, o.q, sectores)) return false;
      if (activos.length && activos.indexOf(e.sector) === -1) return false;
      if (o.municipio && e.municipio !== o.municipio) return false;
      if (o.estado && e.estado !== o.estado) return false;
      if (o.soloConEmpleo && !e.empleo) return false;
      return true;
    });
  }

  function contarEmpleo(empresas) {
    return empresas.reduce(function (total, e) {
      if (!e.empleo) return total;
      if (e.empleo_alcance === "grupo") return total;
      return total + e.empleo;
    }, 0);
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

  var api = {
    normaliza: normaliza,
    coincide: coincide,
    filtrar: filtrar,
    contarEmpleo: contarEmpleo,
    agruparPorMunicipio: agruparPorMunicipio,
    formateaNumero: formateaNumero
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  } else {
    raiz.Filtros = api;
  }
})(typeof window !== "undefined" ? window : globalThis);
