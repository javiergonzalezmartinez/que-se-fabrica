/* Mapa industrial de la comarca de Talavera: pinta datos.js y conecta los filtros. */
(function () {
  "use strict";

  var D = window.QSF;
  var F = window.Filtros;
  if (!D || !F) return;

  var SECTORES = D.sectores;
  var EMPRESAS = D.empresas;
  var OSM = D.osm || [];

  var estado = {
    q: "",
    sectores: [],
    municipio: "",
    estado: "",
    soloConEmpleo: false,
    verOsm: false
  };

  var mapa, capaVerificadas, capaOsm, marcadores = {}, marcadoresOsm = {};
  var fichaActual = null;

  function $(id) { return document.getElementById(id); }
  function esc(t) {
    return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function sectorDe(id) {
    for (var i = 0; i < SECTORES.length; i++) if (SECTORES[i].id === id) return SECTORES[i];
    return { id: id, nombre: id, color: "#6b7280", descripcion: "" };
  }

  /* ---------- cabecera ---------- */
  function pintarCifras() {
    var r = D.resumen;
    var cifras = [
      [r.fichas, "fichas contrastadas"],
      [F.formateaNumero(r.empleo_comparable), "empleos publicados"],
      [r.municipios, "municipios"],
      [OSM.length, "instalaciones OSM"]
    ];
    $("cifras").innerHTML = cifras
      .map(function (c) {
        return '<div class="cifra"><dt>' + esc(c[0]) + "</dt><dd>" + esc(c[1]) + "</dd></div>";
      })
      .join("");
    $("fecha-datos").textContent = D.meta.actualizado;
  }

  /* ---------- filtros ---------- */
  function pintarSectores() {
    var cuenta = {};
    EMPRESAS.forEach(function (e) { cuenta[e.sector] = (cuenta[e.sector] || 0) + 1; });
    $("sectores").innerHTML = SECTORES.filter(function (s) { return cuenta[s.id]; })
      .map(function (s) {
        return (
          '<button type="button" class="chip" data-sector="' + esc(s.id) + '" aria-pressed="false" ' +
          'style="--color:' + esc(s.color) + '" title="' + esc(s.descripcion) + '">' +
          '<span class="chip__punto"></span>' + esc(s.nombre) +
          '<span class="chip__cuenta">' + cuenta[s.id] + "</span></button>"
        );
      })
      .join("");
    Array.prototype.forEach.call($("sectores").querySelectorAll(".chip"), function (b) {
      b.addEventListener("click", function () {
        var id = b.dataset.sector;
        var i = estado.sectores.indexOf(id);
        if (i === -1) estado.sectores.push(id); else estado.sectores.splice(i, 1);
        b.setAttribute("aria-pressed", i === -1 ? "true" : "false");
        aplicar();
      });
    });
  }

  function pintarMunicipios() {
    var municipios = {};
    EMPRESAS.forEach(function (e) { municipios[e.municipio] = true; });
    var lista = Object.keys(municipios).sort(function (a, b) { return a.localeCompare(b, "es"); });
    $("municipio").innerHTML =
      '<option value="">Todos</option>' +
      lista.map(function (m) { return '<option value="' + esc(m) + '">' + esc(m) + "</option>"; }).join("");
  }

  function pintarEstados() {
    var estados = {};
    EMPRESAS.forEach(function (e) { estados[e.estado] = (estados[e.estado] || 0) + 1; });
    var lista = Object.keys(estados).sort();
    $("estado").innerHTML =
      '<option value="">Todas</option>' +
      lista.map(function (s) { return '<option value="' + esc(s) + '">' + esc(s) + "</option>"; }).join("");
  }

  /* ---------- mapa ---------- */
  function pintarMapa() {
    mapa = L.map("mapa", { zoomControl: true, scrollWheelZoom: true }).setView([D.meta.centro[0], D.meta.centro[1]], 11);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18,
      attribution: 'Datos del mapa © colaboradores de <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(mapa);

    capaVerificadas = L.layerGroup().addTo(mapa);
    capaOsm = L.layerGroup();

    EMPRESAS.forEach(function (e) {
      var s = sectorDe(e.sector);
      var m = L.circleMarker([e.lat, e.lon], {
        radius: e.empleo && e.empleo >= 250 ? 12 : e.empleo && e.empleo >= 50 ? 10 : 8,
        color: "#ffffff",
        weight: 2,
        fillColor: s.color,
        fillOpacity: 0.95
      });
      m.bindTooltip(esc(e.nombre), { direction: "top", offset: [0, -6] });
      m.on("click", function () { abrirFicha(e); });
      marcadores[e.id] = m;
      m.addTo(capaVerificadas);
    });

    OSM.forEach(function (o) {
      var s = sectorDe(o.sector);
      var m = L.circleMarker([o.lat, o.lon], {
        radius: 5,
        color: s.color,
        weight: 2,
        fillColor: s.color,
        fillOpacity: 0.12,
        dashArray: "2 2"
      });
      m.bindPopup(
        "<strong>" + esc(o.nombre) + "</strong><br>" +
        esc(o.municipio || "") + " · " + esc(s.nombre) +
        (o.superficie_m2 ? "<br>" + F.formateaNumero(Math.round(o.superficie_m2)) + " m² de parcela (OSM)" : "") +
        '<br><span class="popup-aviso">Instalación tomada de OpenStreetMap; actividad sin contrastar.</span><br>' +
        '<a href="' + esc(o.url) + '" target="_blank" rel="noopener">Ver en OpenStreetMap</a>'
      );
      marcadoresOsm[o.osm_id] = m;
      m.addTo(capaOsm);
    });

    var limites = L.latLngBounds(EMPRESAS.map(function (e) { return [e.lat, e.lon]; }));
    if (limites.isValid()) mapa.fitBounds(limites.pad(0.35));
  }

  function pintarLeyenda() {
    var usados = {};
    EMPRESAS.forEach(function (e) { usados[e.sector] = true; });
    $("leyenda").innerHTML =
      '<p class="leyenda__titulo">Sectores</p>' +
      SECTORES.filter(function (s) { return usados[s.id]; })
        .map(function (s) {
          return '<span class="leyenda__item"><span class="leyenda__punto" style="background:' + esc(s.color) + '"></span>' + esc(s.nombre) + "</span>";
        })
        .join("") +
      '<p class="leyenda__nota"><span class="leyenda__punto leyenda__punto--hueco"></span> Instalación de OSM sin contrastar</p>';
  }

  /* ---------- listado ---------- */
  function pintarLista(lista) {
    if (!lista.length) {
      $("lista").innerHTML = '<li class="vacio">Ninguna ficha con estos filtros. Prueba a quitar alguno.</li>';
      return;
    }
    $("lista").innerHTML = lista
      .map(function (e) {
        var s = sectorDe(e.sector);
        return (
          '<li><button type="button" class="tarjeta" data-id="' + esc(e.id) + '">' +
          '<span class="tarjeta__punto" style="background:' + esc(s.color) + '"></span>' +
          '<span class="tarjeta__cuerpo">' +
          '<span class="tarjeta__nombre">' + esc(e.nombre) + "</span>" +
          '<span class="tarjeta__linea">' + esc(s.nombre) + " · " + esc(e.municipio) + "</span>" +
          '<span class="tarjeta__producto">' + esc(e.producto) + "</span>" +
          "</span>" +
          (e.empleo ? '<span class="tarjeta__empleo">' + F.formateaNumero(e.empleo) + "<small>empl.</small></span>" : "") +
          "</button></li>"
        );
      })
      .join("");
    Array.prototype.forEach.call($("lista").querySelectorAll(".tarjeta"), function (b) {
      b.addEventListener("click", function () {
        var e = EMPRESAS.filter(function (x) { return x.id === b.dataset.id; })[0];
        if (e) seleccionar(e);
      });
    });
  }

  function actualizarResultado(lista) {
    var empleo = F.contarEmpleo(lista);
    var municipios = F.agruparPorMunicipio(lista).length;
    var texto = lista.length + (lista.length === 1 ? " ficha" : " fichas");
    if (empleo) texto += " · " + F.formateaNumero(empleo) + " empleos publicados";
    texto += " · " + municipios + (municipios === 1 ? " municipio" : " municipios");
    $("resultado").textContent = texto;
  }

  /* ---------- ficha ---------- */
  function abrirFicha(e) {
    fichaActual = e;
    var s = sectorDe(e.sector);
    var filas = [];
    function fila(k, v) {
      if (v === null || v === undefined || v === "") return;
      filas.push('<div class="dato"><dt>' + esc(k) + "</dt><dd>" + v + "</dd></div>");
    }
    fila("Municipio", esc(e.municipio));
    fila("Ubicación", e.poligono ? esc(e.poligono) : null);
    if (e.empleo) {
      fila("Empleo", F.formateaNumero(e.empleo) + (e.empleo_anio ? " (" + e.empleo_anio + ")" : ""));
    }
    if (e.superficie_m2) fila("Superficie", F.formateaNumero(e.superficie_m2) + " m²");
    if (e.desde) fila("En marcha desde", esc(e.desde));
    fila("Situación", esc(e.estado));
    fila("Ubicación en el mapa", { exacta: "exacta", calle: "a nivel de calle", poligono: "dentro del polígono", aproximada: "aproximada" }[e.precision] || esc(e.precision));
    fila("Confianza del dato", esc(e.confianza));

    var avisos = [];
    if (e.empleo_nota) avisos.push(esc(e.empleo_nota));
    if (e.precision === "aproximada" || e.precision === "poligono") {
      avisos.push("El marcador señala el entorno industrial, no la puerta exacta de la planta.");
    }

    $("ficha").innerHTML =
      '<button type="button" class="ficha__cerrar" id="ficha-cerrar" aria-label="Cerrar">×</button>' +
      '<p class="ficha__sector" style="color:' + esc(s.color) + '">' + esc(s.nombre) + "</p>" +
      "<h2>" + esc(e.nombre) + "</h2>" +
      '<p class="ficha__producto">' + esc(e.producto) + "</p>" +
      '<dl class="ficha__datos">' + filas.join("") + "</dl>" +
      (e.notas ? '<p class="ficha__notas">' + esc(e.notas) + "</p>" : "") +
      (avisos.length ? '<p class="ficha__aviso">' + avisos.join("<br>") + "</p>" : "") +
      '<div class="ficha__fuentes"><p>Fuentes</p><ul>' +
      e.fuentes.map(function (f) {
        return '<li><a href="' + esc(f.url) + '" target="_blank" rel="noopener">' + esc(f.titulo) + "</a>" +
          (f.fecha ? ' <span class="fecha">' + esc(f.fecha) + "</span>" : "") + "</li>";
      }).join("") +
      "</ul>" +
      (e.osm_id ? '<p class="ficha__osm"><a href="https://www.openstreetmap.org/' + (String(e.osm_id).length > 9 ? "relation" : "node") + "/" + esc(e.osm_id) + '" target="_blank" rel="noopener">Ver la instalación en OpenStreetMap</a></p>' : "") +
      "</div>";
    $("ficha").hidden = false;
    $("cerrar-ficha").hidden = false;
    $("ficha-cerrar").addEventListener("click", cerrarFicha);
  }

  function cerrarFicha() {
    fichaActual = null;
    $("ficha").hidden = true;
    $("cerrar-ficha").hidden = true;
  }

  function seleccionar(e) {
    var m = marcadores[e.id];
    if (m) {
      mapa.setView([e.lat, e.lon], Math.max(mapa.getZoom(), 14));
      m.openTooltip();
    }
    abrirFicha(e);
  }

  /* ---------- ciclo ---------- */
  function aplicar() {
    var lista = F.filtrar(EMPRESAS, {
      q: estado.q,
      sectores: estado.sectores,
      sectoresCatalogo: SECTORES,
      municipio: estado.municipio,
      estado: estado.estado,
      soloConEmpleo: estado.soloConEmpleo
    });
    pintarLista(lista);
    actualizarResultado(lista);

    var visibles = {};
    lista.forEach(function (e) { visibles[e.id] = true; });
    Object.keys(marcadores).forEach(function (id) {
      var m = marcadores[id];
      if (visibles[id]) { if (!capaVerificadas.hasLayer(m)) capaVerificadas.addLayer(m); }
      else if (capaVerificadas.hasLayer(m)) capaVerificadas.removeLayer(m);
    });

    if (estado.verOsm) { if (!mapa.hasLayer(capaOsm)) capaOsm.addTo(mapa); }
    else if (mapa.hasLayer(capaOsm)) mapa.removeLayer(capaOsm);

    if (fichaActual && !visibles[fichaActual.id]) cerrarFicha();
    guardarEstadoEnUrl();
  }

  function guardarEstadoEnUrl() {
    var p = [];
    if (estado.q) p.push("q=" + encodeURIComponent(estado.q));
    if (estado.sectores.length) p.push("sec=" + estado.sectores.join(","));
    if (estado.municipio) p.push("mun=" + encodeURIComponent(estado.municipio));
    if (estado.estado) p.push("est=" + encodeURIComponent(estado.estado));
    if (estado.soloConEmpleo) p.push("empleo=1");
    if (estado.verOsm) p.push("osm=1");
    var url = p.length ? "#" + p.join("&") : location.pathname + location.search;
    if (p.length) history.replaceState(null, "", url);
    else history.replaceState(null, "", url);
  }

  function leerEstadoDeUrl() {
    if (!location.hash) return;
    location.hash.slice(1).split("&").forEach(function (par) {
      var kv = par.split("=");
      var k = kv[0], v = decodeURIComponent(kv[1] || "");
      if (k === "q") { estado.q = v; $("busqueda").value = v; }
      if (k === "sec") estado.sectores = v ? v.split(",") : [];
      if (k === "mun") { estado.municipio = v; $("municipio").value = v; }
      if (k === "est") { estado.estado = v; $("estado").value = v; }
      if (k === "empleo") { estado.soloConEmpleo = v === "1"; $("solo-empleo").checked = estado.soloConEmpleo; }
      if (k === "osm") { estado.verOsm = v === "1"; $("ver-osm").checked = estado.verOsm; }
    });
    Array.prototype.forEach.call($("sectores").querySelectorAll(".chip"), function (b) {
      b.setAttribute("aria-pressed", estado.sectores.indexOf(b.dataset.sector) !== -1 ? "true" : "false");
    });
  }

  function arrancar() {
    pintarCifras();
    pintarSectores();
    pintarMunicipios();
    pintarEstados();
    pintarMapa();
    pintarLeyenda();
    leerEstadoDeUrl();

    var temporizador;
    $("busqueda").addEventListener("input", function (ev) {
      estado.q = ev.target.value;
      clearTimeout(temporizador);
      temporizador = setTimeout(aplicar, 120);
    });
    $("municipio").addEventListener("change", function (ev) { estado.municipio = ev.target.value; aplicar(); });
    $("estado").addEventListener("change", function (ev) { estado.estado = ev.target.value; aplicar(); });
    $("solo-empleo").addEventListener("change", function (ev) { estado.soloConEmpleo = ev.target.checked; aplicar(); });
    $("ver-osm").addEventListener("change", function (ev) { estado.verOsm = ev.target.checked; aplicar(); });
    $("cerrar-ficha").addEventListener("click", cerrarFicha);

    aplicar();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arrancar);
  else arrancar();
})();
