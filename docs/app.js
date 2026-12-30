/* Mapa industrial de la comarca de Talavera: pinta datos.js y conecta los filtros. */
(function () {
  "use strict";

  var D = window.QSF;
  var F = window.Filtros;
  if (!D || !F) return;

  var SECTORES = D.sectores;
  var EMPRESAS = D.empresas;
  var OSM = D.osm || [];
  var EN_MARCHA = "en funcionamiento";
  var REPO = "https://github.com/javiergonzalezmartinez/que-se-fabrica";

  var vista = F.leerVista("");
  var posicion = null;
  var mapa = null, grupo = null, capaOsm = null, capaNaves = null, puntoYo = null;
  var marcadores = {}, naves = {}, marcadoresOsm = {}; // marcadores[id]: uno por centro, el principal primero
  var volverFoco = null;
  var arrancado = false;

  function $(id) { return document.getElementById(id); }
  function esc(t) {
    return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function sectorDe(id) {
    return SECTORES.filter(function (s) { return s.id === id; })[0] ||
      { id: id, nombre: id, color: "#6b7280", descripcion: "", icono: "" };
  }
  function empresaDe(id) { return EMPRESAS.filter(function (e) { return e.id === id; })[0]; }
  function dibujo(hace) {
    return D.dibujos[hace] ? '<svg viewBox="0 0 48 48" aria-hidden="true">' + D.dibujos[hace] + "</svg>" : "";
  }
  function icono(s) { return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + esc(s.icono) + '"/></svg>'; }
  function mayuscula(t) { return t.charAt(0).toUpperCase() + t.slice(1); }
  function enMovil() { return !window.matchMedia("(min-width: 900px) and (min-height: 600px)").matches; }
  function sinMovimiento() { return window.matchMedia("(prefers-reduced-motion: reduce)").matches; }
  function opciones() { return Object.assign({ sectoresCatalogo: SECTORES }, vista); }
  function hayFiltros() {
    return !!(vista.q || vista.hace || vista.sectores.length || vista.municipio || vista.estado || vista.soloConEmpleo);
  }

  /* ---------- portada ---------- */
  function pintarPortada() {
    var lista = F.productos(EMPRESAS);
    $("productos").innerHTML = lista.map(function (p) {
      return '<a class="producto azulejo" href="' + esc(F.escribirVista(Object.assign(F.leerVista(""), { hace: p.hace }))) +
        '" data-hace="' + esc(p.hace) + '">' + dibujo(p.hace) + '<span class="azulejo__nombre">' + esc(mayuscula(p.hace)) + "</span></a>";
    }).join("");
    var fila = $("productos");
    function pasos() {
      var antes = fila.scrollLeft >= 8;
      var despues = fila.scrollLeft + fila.clientWidth <= fila.scrollWidth - 8;
      $("mural-atras").hidden = !antes;
      $("mural-sigue").hidden = !despues;
      $("mural").classList.toggle("mural--antes", antes);
      $("mural").classList.toggle("mural--despues", despues);
    }
    [["mural-atras", -1], ["mural-sigue", 1]].forEach(function (par) {
      $(par[0]).addEventListener("click", function () {
        fila.scrollBy({ left: par[1] * fila.clientWidth * 0.8, behavior: sinMovimiento() ? "auto" : "smooth" });
      });
    });
    fila.addEventListener("scroll", pasos, { passive: true });
    window.addEventListener("resize", pasos);
    pasos();
    $("productos").addEventListener("click", function (ev) {
      var a = ev.target.closest(".producto");
      if (!a || ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
      ev.preventDefault();
      var hace = vista.hace === a.dataset.hace ? "" : a.dataset.hace;
      vista = Object.assign(F.leerVista(""), { verOsm: vista.verOsm, orden: vista.orden, hace: hace });
      aplicar(true);
      if (!hace) return;
      var quien = F.filtrar(EMPRESAS, opciones());
      if (quien.length === 1) abrir(quien[0], a);
      else if (enMovil()) $("mapa-caja").scrollIntoView({ behavior: sinMovimiento() ? "auto" : "smooth", block: "center" });
    });
    $("fecha-datos").textContent = F.formateaFecha(D.meta.actualizado);
  }

  /* ---------- controles ---------- */
  function pintarSectores() {
    var cuenta = {};
    EMPRESAS.concat(vista.verOsm ? OSM : []).forEach(function (e) { cuenta[e.sector] = (cuenta[e.sector] || 0) + 1; });
    $("sectores").innerHTML = SECTORES.filter(function (s) { return cuenta[s.id] || vista.sectores.indexOf(s.id) !== -1; })
      .map(function (s) {
        return '<button type="button" class="chip" data-sector="' + esc(s.id) + '" aria-pressed="' +
          (vista.sectores.indexOf(s.id) !== -1) + '" style="--color:' + esc(s.color) + '" title="' + esc(s.descripcion) + '">' +
          '<span class="simbolo">' + icono(s) + "</span>" + esc(s.nombre) +
          ' <span class="chip__cuenta">' + (cuenta[s.id] || 0) + "</span></button>";
      }).join("");
  }

  function pintarDesplegable(id, valores, todos, elegido) {
    if (elegido && valores.indexOf(elegido) === -1) valores.push(elegido);
    $(id).innerHTML = '<option value="">' + todos + "</option>" + valores.map(function (v) {
      return '<option value="' + esc(v) + '">' + esc(mayuscula(v)) + "</option>";
    }).join("");
    $(id).value = elegido;
  }

  function pintarControles() {
    var todos = EMPRESAS.concat(vista.verOsm ? OSM : []);
    var pueblos = F.agruparPorMunicipio([].concat.apply([], todos.map(F.sitios)))
      .map(function (m) { return m.municipio; })
      .sort(function (a, b) { return a.localeCompare(b, "es"); });
    var situaciones = Object.keys(D.resumen.por_estado).sort();
    pintarDesplegable("municipio", pueblos, "Todos", vista.municipio);
    pintarDesplegable("estado", situaciones, "Todas", vista.estado);
    if ($("busqueda").value !== vista.q) $("busqueda").value = vista.q;
    $("solo-empleo").checked = vista.soloConEmpleo;
    $("ver-osm").checked = vista.verOsm;
    $("orden").value = vista.orden;
    pintarSectores();
    var n = (vista.municipio ? 1 : 0) + (vista.estado ? 1 : 0) + (vista.soloConEmpleo ? 1 : 0) + (vista.verOsm ? 1 : 0);
    $("abrir-filtros").textContent = n ? "Filtros (" + n + ")" : "Filtros";
    Array.prototype.forEach.call(document.querySelectorAll(".producto"), function (a) {
      if (a.dataset.hace === vista.hace) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
  }

  /* ---------- mapa ---------- */
  function crearMapa() {
    if (!window.L) {
      $("mapa").innerHTML = '<p class="mapa-roto">El mapa no se ha podido cargar. El listado funciona igual.</p>';
      $("cerca-de-mi").hidden = true;
      return;
    }
    var quieto = sinMovimiento();
    mapa = L.map("mapa", {
      zoomAnimation: !quieto, fadeAnimation: !quieto, markerZoomAnimation: !quieto, maxZoom: 18
    }).setView(D.meta.centro, 11);
    // La caja del mapa cambia de alto cuando llega la tipografía; Leaflet solo mira la ventana.
    if (window.ResizeObserver) new ResizeObserver(function () { mapa.invalidateSize({ pan: false }); }).observe($("mapa"));
    mapa.attributionControl.setPosition("bottomleft").setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
    var plano = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, className: "plano",
      attribution: '© colaboradores de <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(mapa);
    var aerea = L.tileLayer("https://www.ign.es/wmts/pnoa-ma?service=WMTS&request=GetTile&version=1.0.0" +
      "&layer=OI.OrthoimageCoverage&style=default&format=image/jpeg&tilematrixset=GoogleMapsCompatible" +
      "&tilematrix={z}&tilerow={y}&tilecol={x}", {
      maxZoom: 18, attribution: 'PNOA, CC BY 4.0, <a href="https://www.ign.es">Instituto Geográfico Nacional</a>'
    });
    $("cambiar-capa").addEventListener("click", function () {
      var ver = !mapa.hasLayer(aerea);
      mapa.addLayer(ver ? aerea : plano).removeLayer(ver ? plano : aerea);
      this.textContent = ver ? "Plano" : "Foto aérea";
    });

    grupo = L.markerClusterGroup({
      maxClusterRadius: 34,
      showCoverageOnHover: false,
      animate: !quieto,
      spiderLegPolylineOptions: { weight: 1.5, color: "#17408b", opacity: 0.6 },
      iconCreateFunction: function (c) {
        var n = c.getChildCount();
        return L.divIcon({ className: "", iconSize: [40, 40], html: '<span class="racimo" title="' + n + ' fábricas juntas">' + n + "</span>" });
      }
    }).addTo(mapa);
    capaOsm = L.layerGroup();
    capaNaves = L.layerGroup().addTo(mapa);

    EMPRESAS.forEach(function (e) {
      var s = sectorDe(e.sector);
      var lado = e.empleo >= 250 ? 38 : e.empleo >= 50 ? 33 : 28;
      marcadores[e.id] = F.sitios(e).map(function (sitio, i) {
        var ancho = i ? 28 : lado;
        return L.marker([sitio.lat, sitio.lon], {
          alt: e.nombre + (i ? ", " + sitio.nombre : ""),
          icon: L.divIcon({
            className: "", iconSize: [ancho, ancho],
            html: '<span class="pin' + (e.estado === EN_MARCHA ? "" : " pin--futuro") + (i ? " pin--centro" : "") +
              '" style="--color:' + esc(s.color) + '">' + icono(s) + "</span>"
          })
        }).bindTooltip(esc(e.nombre) + (i ? "<br>" + esc(sitio.nombre) : ""), { direction: "top", offset: [0, -ancho / 2] })
          .on("click", function () { abrir(e, null, true); });
      });
      naves[e.id] = e.contornos.map(function (p) {
        return L.polygon(p, { color: s.color, weight: 2.5, fillColor: s.color, fillOpacity: 0.22, interactive: false });
      });
    });

    OSM.forEach(function (o) {
      var s = sectorDe(o.sector);
      var m = L.marker([o.lat, o.lon], {
        alt: o.nombre + " (sin contrastar)",
        icon: L.divIcon({
          className: "", iconSize: [22, 22],
          html: '<span class="pin pin--osm" style="--color:' + esc(s.color) + '">' + icono(s) + "</span>"
        })
      });
      m.bindPopup(
        "<strong>" + esc(o.nombre) + "</strong><br>" + esc(o.municipio || "") + ", " + esc(s.nombre.toLowerCase()) +
        (o.superficie_m2 ? "<br>" + F.formateaNumero(o.superficie_m2) + " m² de parcela" : "") +
        '<br><span class="popup-aviso">Sin contrastar: la actividad se deduce del nombre.</span><br>' +
        '<a href="' + esc(o.url) + '" target="_blank" rel="noopener">Ver en OpenStreetMap</a>'
      );
      marcadoresOsm[o.osm_id] = m;
    });
  }

  function pintarMarcadores(lista, listaOsm, encuadrar) {
    if (!mapa) return;
    grupo.clearLayers();
    capaNaves.clearLayers();
    lista.forEach(function (e) {
      grupo.addLayers(marcadores[e.id]);
      naves[e.id].forEach(function (n) { capaNaves.addLayer(n); });
    });
    capaOsm.clearLayers();
    listaOsm.forEach(function (o) { capaOsm.addLayer(marcadoresOsm[o.osm_id]); });
    if (!mapa.hasLayer(capaOsm)) capaOsm.addTo(mapa);
    var puntos = [].concat.apply([], lista.map(F.sitios)).concat(listaOsm).map(function (e) { return [e.lat, e.lon]; });
    if (encuadrar && puntos.length) mapa.fitBounds(L.latLngBounds(puntos), { padding: [36, 36], maxZoom: 14, animate: arrancado && !sinMovimiento() });
  }

  /* Centra la fábrica en el hueco que deja libre la ficha y la saca del racimo si está dentro. */
  function enfocar(e, cual) {
    if (!mapa) return;
    var sitio = F.sitios(e)[cual || 0], pin = marcadores[e.id][cual || 0];
    var zoom = Math.max(mapa.getZoom(), 16);
    var centro = mapa.project([sitio.lat, sitio.lon], zoom);
    if (!enMovil()) centro = centro.add([Math.min(200, mapa.getSize().x / 4), 0]);
    mapa.once("moveend", function () {
      setTimeout(function () {
        var padre = grupo.getVisibleParent(pin);
        if (padre && padre !== pin && padre.spiderfy) padre.spiderfy();
        marcarPin(e.id);
      }, sinMovimiento() ? 0 : 320);
    });
    mapa.setView(mapa.unproject(centro, zoom), zoom);
  }

  function marcarPin(id) {
    Array.prototype.forEach.call(document.querySelectorAll(".pin--activo"), function (p) { p.classList.remove("pin--activo"); });
    (id && mapa ? marcadores[id] : []).forEach(function (m) {
      var el = m.getElement();
      if (el && el.firstChild) el.firstChild.classList.add("pin--activo");
    });
  }

  /* ---------- listado ---------- */
  function textoEmpleo(e) {
    if (!e.empleo) return "";
    var que = e.empleo_alcance === "grupo" ? "en todo el grupo" : e.estado !== EN_MARCHA ? "previstos" : "empleos";
    return '<span class="tarjeta__empleo">' + F.formateaNumero(e.empleo) + "<small>" + que + "</small></span>";
  }

  function tarjeta(e, esOsm) {
    var s = sectorDe(e.sector);
    var pueblos = F.agruparPorMunicipio(F.sitios(e)).map(function (m) { return m.municipio; });
    var lugar = esc(pueblos.join(" y ")) + (posicion ? ", a " + F.formateaKm(F.kmHasta(posicion, e)) : "");
    var foto = !esOsm && e.fotos[0];
    return '<li><button type="button" class="tarjeta' + (esOsm ? " tarjeta--osm" : "") + '" ' +
      (esOsm ? 'data-osm="' + esc(e.osm_id) : 'data-id="' + esc(e.id)) + '" style="--color:' + esc(s.color) + '">' +
      '<span class="tarjeta__imagen">' +
      (foto ? '<img src="fotos/' + esc(foto.src) + '-p.jpg" alt="" width="84" height="84" loading="lazy">'
        : !esOsm && dibujo(e.en_breve) ? '<span class="azulejo">' + dibujo(e.en_breve) + "</span>" : "") +
      '<span class="simbolo">' + icono(s) + "</span></span>" +
      '<span class="tarjeta__cuerpo"><span class="tarjeta__nombre">' + esc(e.nombre) + "</span>" +
      '<span class="tarjeta__producto">' + esc(esOsm ? s.nombre + ", sin contrastar" : e.producto) + "</span>" +
      '<span class="tarjeta__lugar">' + lugar +
      (!esOsm && e.estado !== EN_MARCHA ? ' <span class="etiqueta">' + esc(mayuscula(e.estado)) + "</span>" : "") + "</span></span>" +
      (esOsm ? "" : textoEmpleo(e)) + "</button></li>";
  }

  function plural(n, uno, varios) { return F.formateaNumero(n) + " " + (n === 1 ? uno : varios); }

  function pintarLista(lista, listaOsm) {
    var html = lista.map(function (e) { return tarjeta(e, false); }).join("");
    if (listaOsm.length) {
      html += '<li class="separador">' + plural(listaOsm.length, "instalación", "instalaciones") +
        " de OpenStreetMap, sin contrastar</li>" + listaOsm.map(function (o) { return tarjeta(o, true); }).join("");
    }
    if (!lista.length && !listaOsm.length) html = '<li class="vacio">Ninguna ficha coincide con lo que buscas.</li>';
    var ocultas = vista.verOsm || !hayFiltros() ? 0 : F.filtrarOsm(OSM, opciones()).length;
    if (ocultas) {
      html += '<li class="vacio">' + (lista.length ? "Además, " : "") + "OpenStreetMap recoge " +
        plural(ocultas, "instalación que coincide", "instalaciones que coinciden") +
        ', sin contrastar. <button type="button" class="enlace" data-accion="ver-osm">' + (ocultas === 1 ? "Mostrarla" : "Mostrarlas") + "</button></li>";
    }
    $("lista").innerHTML = html;
  }

  function pintarResumen(lista) {
    var empleo = F.contarEmpleo(lista);
    var pueblos = F.agruparPorMunicipio(lista).length;
    var texto = plural(lista.length, "ficha", "fichas");
    if (vista.hace) texto += " de " + vista.hace;
    if (lista.length) texto += " en " + plural(pueblos, "municipio", "municipios");
    if (empleo) texto += ", con " + plural(empleo, "empleo publicado", "empleos publicados");
    $("resultado").textContent = texto;
    $("quitar-filtros").hidden = !hayFiltros();
  }

  /* El aviso sale donde se ha pulsado: sobre el mapa o encima de la lista. */
  function avisar(texto, enMapa) {
    [["aviso", !enMapa], ["aviso-mapa", enMapa]].forEach(function (par) {
      $(par[0]).textContent = par[1] && texto || "";
      $(par[0]).hidden = !(par[1] && texto);
    });
  }

  /* ---------- ficha ---------- */
  function ruta(s) { return "https://www.google.com/maps/dir/?api=1&destination=" + s.lat + "," + s.lon; }

  function galeria(e) {
    if (!e.fotos.length) return "";
    return '<div class="fotos">' + e.fotos.map(function (f) {
      return '<figure class="foto"><img src="fotos/' + esc(f.src) + '.jpg" width="960" height="540" alt="Foto aérea de ' + esc(e.nombre) +
        (f.de ? ", " + esc(f.de) : "") + '">' + (f.de ? "<figcaption>" + esc(f.de) + "</figcaption>" : "") + "</figure>";
    }).join("") + "</div>";
  }

  function pintarFicha(e) {
    var s = sectorDe(e.sector);
    var filas = "";
    function fila(k, v) {
      if (v) filas += "<div><dt>" + esc(k) + "</dt><dd>" + v + "</dd></div>";
    }
    var alcance = e.empleo_alcance === "grupo" ? " en todo el grupo" : e.estado !== EN_MARCHA ? " previstos" : "";
    var clara = e.precision === "exacta" || e.precision === "portal";
    fila("Dónde", esc(e.municipio) + (e.poligono ? "<br>" + esc(e.poligono) : ""));
    fila("Ubicación", '<strong class="' + (clara ? "si" : "casi") + '">' + (clara ? "Comprobada" : "Aproximada") + "</strong><br>" + esc(e.ubicacion_como));
    fila("Otros centros", e.centros.map(function (c, i) {
      return '<div class="centro"><strong>' + esc(c.nombre) + "</strong><br>" + (c.direccion ? esc(c.direccion) + "<br>" : "") +
        '<button type="button" class="enlace" data-accion="ver-mapa" data-centro="' + (i + 1) + '">Ver en el mapa</button> ' +
        '<a href="' + ruta(c) + '" target="_blank" rel="noopener">Cómo llegar</a></div>';
    }).join(""));
    fila("Empleo", e.empleo ? F.formateaNumero(e.empleo) + alcance + (e.empleo_anio ? " (" + esc(e.empleo_anio) + ")" : "") : "");
    fila("Superficie", e.superficie_m2 ? F.formateaNumero(e.superficie_m2) + " m²" : "");
    fila("Desde", esc(e.desde || ""));
    fila("Situación", e.estado === EN_MARCHA ? "" : esc(mayuscula(e.estado)));
    fila("Distancia", posicion ? F.formateaKm(F.kmHasta(posicion, e)) + " en línea recta" : "");
    fila("Confianza", { alta: "Alta: dato de la empresa o de un organismo público", media: "Media: prensa o directorio, sin confirmar con la empresa", baja: "Baja: dato de directorio" }[e.confianza]);

    var avisos = [];
    if (e.empleo_nota) avisos.push(esc(e.empleo_nota));
    var error = REPO + "/issues/new?title=" + encodeURIComponent("Corregir: " + e.nombre) +
      "&body=" + encodeURIComponent("Qué está mal:\nQué debería poner:\nEnlace que lo confirme:");

    $("ficha").style.setProperty("--color", s.color);
    $("ficha").innerHTML =
      '<button type="button" class="ficha__cerrar" data-accion="cerrar" aria-label="Cerrar la ficha">×</button>' +
      galeria(e) +
      '<div class="ficha__titulo">' + (dibujo(e.en_breve) ? '<span class="azulejo">' + dibujo(e.en_breve) + "</span>" : "") + "<div>" +
      '<p class="ficha__sector"><span class="simbolo">' + icono(s) + "</span>" + esc(s.nombre) + "</p>" +
      '<h2 id="ficha-nombre">' + esc(e.nombre) + "</h2></div></div>" +
      '<p class="ficha__producto">' + esc(e.producto) + "</p>" +
      '<div class="acciones">' +
      (clara || e.precision === "calle" ? '<a class="boton" href="' + ruta(e) + '" target="_blank" rel="noopener">Cómo llegar</a>' : "") +
      '<button type="button" class="boton" data-accion="compartir">Compartir</button>' +
      '<button type="button" class="boton solo-movil" data-accion="ver-mapa">Ver en el mapa</button></div>' +
      '<dl class="datos">' + filas + "</dl>" +
      (e.notas ? "<p>" + esc(e.notas) + "</p>" : "") +
      (avisos.length ? '<div class="matiz">' + avisos.map(function (a) { return "<p>" + a + "</p>"; }).join("") + "</div>" : "") +
      "<h3>Fuentes</h3><ul class=\"fuentes\">" + e.fuentes.map(function (f) {
        return '<li><a href="' + esc(f.url) + '" target="_blank" rel="noopener">' + esc(f.titulo) + "</a>" +
          (f.fecha ? ' <span class="fecha">' + esc(F.formateaFecha(f.fecha)) + "</span>" : "") + "</li>";
      }).join("") +
      (e.osm_url ? '<li><a href="' + esc(e.osm_url) + '" target="_blank" rel="noopener">La instalación en OpenStreetMap</a></li>' : "") +
      '</ul><p class="ficha__error"><a href="' + esc(error) + '" target="_blank" rel="noopener">Avisar de un error en esta ficha</a></p>';
  }

  function mostrarFicha(e) {
    var cambia = !e || $("ficha").hidden || $("ficha").dataset.id !== e.id;
    if (e && cambia) { pintarFicha(e); $("ficha").dataset.id = e.id; $("ficha").scrollTop = 0; }
    $("ficha").hidden = !e;
    $("velo").hidden = !e;
    document.documentElement.classList.toggle("con-ficha", !!e);
    marcarPin(e ? e.id : "");
    if (e && cambia) $("ficha").focus({ preventScroll: true });
    if (!e && volverFoco && document.contains(volverFoco)) volverFoco.focus({ preventScroll: true });
    if (!e) volverFoco = null;
  }

  /* Abrir una ficha añade un paso al historial: el botón Atrás del móvil la cierra. */
  function abrir(e, origen, desdeMapa) {
    var yaHabia = !!vista.ficha;
    volverFoco = origen || volverFoco;
    vista.ficha = e.id;
    var url = F.escribirVista(vista);
    if (yaHabia) history.replaceState({ ficha: true }, "", url);
    else history.pushState({ ficha: true }, "", url);
    mostrarFicha(e);
    if (desdeMapa) return;
    if (!enMovil()) enfocar(e);
  }

  function cerrar() {
    if (!vista.ficha) return;
    if (history.state && history.state.ficha) { history.back(); return; }
    vista.ficha = "";
    guardarVista();
    mostrarFicha(null);
  }

  function compartir(boton) {
    var e = empresaDe(vista.ficha);
    var url = location.href.split("#")[0] + F.escribirVista(Object.assign(F.leerVista(""), { ficha: vista.ficha }));
    if (navigator.share) {
      navigator.share({ title: e.nombre, text: e.nombre + ": " + e.producto, url: url }).catch(function () {});
      return;
    }
    function dicho(t) { boton.textContent = t; setTimeout(function () { boton.textContent = "Compartir"; }, 2500); }
    if (!navigator.clipboard) { dicho("Copia la dirección de la página"); return; }
    navigator.clipboard.writeText(url).then(function () { dicho("Enlace copiado"); }, function () { dicho("No se ha podido copiar"); });
  }

  /* ---------- cerca de mí ---------- */
  function buscarCerca(enMapa) {
    function falla(texto) {
      avisar(texto, enMapa);
      vista.orden = vista.orden === "cerca" ? "empleo" : vista.orden;
      $("orden").value = vista.orden;
      $("cerca-de-mi").disabled = false;
    }
    if (!navigator.geolocation) { falla("Este navegador no da la ubicación. Elige tu municipio en Filtros."); return; }
    $("cerca-de-mi").disabled = true;
    avisar("Buscando tu ubicación…", enMapa);
    navigator.geolocation.getCurrentPosition(function (p) {
      $("cerca-de-mi").disabled = false;
      posicion = { lat: p.coords.latitude, lon: p.coords.longitude };
      vista.orden = "cerca";
      aplicar(false);
      var cercanas = F.ordenar(F.filtrar(EMPRESAS, opciones()), "cerca", posicion);
      if (!cercanas.length) { avisar("Ninguna ficha coincide con los filtros. Quítalos para ver las más cercanas.", enMapa); return; }
      var km = F.kmHasta(posicion, cercanas[0]);
      if (mapa) {
        if (puntoYo) puntoYo.remove();
        puntoYo = L.marker([posicion.lat, posicion.lon], {
          alt: "Tu ubicación", zIndexOffset: 1000,
          icon: L.divIcon({ className: "", iconSize: [18, 18], html: '<span class="yo"></span>' })
        }).bindTooltip("Estás aquí").addTo(mapa);
        if (km <= 40) {
          mapa.fitBounds(L.latLngBounds(cercanas.slice(0, 5).map(function (e) { var s = F.masCerca(posicion, e); return [s.lat, s.lon]; })
            .concat([[posicion.lat, posicion.lon]])), { padding: [36, 36], maxZoom: 15 });
        }
      }
      avisar(km > 40
        ? "Estás fuera de la zona del mapa: la fábrica más cercana queda a " + F.formateaKm(km) + "."
        : "La más cercana es " + cercanas[0].nombre + ", a " + F.formateaKm(km) + " en línea recta.", enMapa);
    }, function (err) {
      falla(err.code === 1
        ? "Has bloqueado la ubicación. Actívala en el navegador o elige tu municipio en Filtros."
        : "No se ha podido obtener tu ubicación. Inténtalo otra vez o elige tu municipio en Filtros.");
    }, { timeout: 12000, maximumAge: 300000 });
  }

  /* ---------- ciclo ---------- */
  function guardarVista() {
    history.replaceState(history.state, "", F.escribirVista(vista) || location.pathname + location.search);
  }

  function aplicar(encuadrar) {
    var lista = F.ordenar(F.filtrar(EMPRESAS, opciones()), vista.orden, posicion);
    var listaOsm = vista.verOsm ? F.ordenar(F.filtrarOsm(OSM, opciones()), posicion && vista.orden === "cerca" ? "cerca" : "nombre", posicion) : [];
    pintarControles();
    pintarLista(lista, listaOsm);
    pintarResumen(lista);
    pintarMarcadores(lista, listaOsm, encuadrar);
    guardarVista();
  }

  function cambiar(cambios) {
    Object.assign(vista, cambios);
    // Una ficha abierta que ya no cumple los filtros se cierra.
    if (vista.ficha && !F.filtrar(EMPRESAS, opciones()).some(function (e) { return e.id === vista.ficha; })) {
      vista.ficha = "";
      history.replaceState(null, "", location.href);
      mostrarFicha(null);
    }
    aplicar(true);
  }

  function leerDireccion(alArrancar) {
    var antes = F.escribirVista(Object.assign({}, vista, { ficha: "" }));
    var orden = vista.orden;
    vista = F.leerVista(location.hash);
    if (orden === "cerca" && posicion) vista.orden = "cerca";
    if (vista.ficha && !empresaDe(vista.ficha)) vista.ficha = "";
    if (alArrancar || F.escribirVista(Object.assign({}, vista, { ficha: "" })) !== antes) aplicar(true);
    mostrarFicha(empresaDe(vista.ficha));
  }

  function escuchar() {
    var espera;
    $("busqueda").addEventListener("input", function (ev) {
      clearTimeout(espera);
      espera = setTimeout(function () { cambiar({ q: ev.target.value }); }, 180);
    });
    $("busqueda").addEventListener("keydown", function (ev) { if (ev.key === "Enter") ev.target.blur(); });
    $("sectores").addEventListener("click", function (ev) {
      var b = ev.target.closest(".chip");
      if (!b) return;
      var id = b.dataset.sector, i = vista.sectores.indexOf(id);
      var fila = $("sectores").scrollLeft;
      cambiar({ sectores: i === -1 ? vista.sectores.concat(id) : vista.sectores.filter(function (s) { return s !== id; }) });
      $("sectores").scrollLeft = fila;
      var nuevo = $("sectores").querySelector('[data-sector="' + id + '"]');
      if (nuevo) nuevo.focus({ preventScroll: true });
    });
    $("abrir-filtros").addEventListener("click", function () {
      var abierto = $("filtros").hidden;
      $("filtros").hidden = !abierto;
      this.setAttribute("aria-expanded", String(abierto));
      if (abierto && enMovil()) $("filtros").scrollIntoView({ block: "center", behavior: sinMovimiento() ? "auto" : "smooth" });
    });
    $("municipio").addEventListener("change", function (ev) { cambiar({ municipio: ev.target.value }); });
    $("estado").addEventListener("change", function (ev) { cambiar({ estado: ev.target.value }); });
    $("solo-empleo").addEventListener("change", function (ev) { cambiar({ soloConEmpleo: ev.target.checked }); });
    $("ver-osm").addEventListener("change", function (ev) { cambiar({ verOsm: ev.target.checked }); });
    $("quitar-filtros").addEventListener("click", function () {
      avisar("");
      cambiar(Object.assign(F.leerVista(""), { verOsm: vista.verOsm, orden: vista.orden, ficha: vista.ficha }));
    });
    $("orden").addEventListener("change", function (ev) {
      if (ev.target.value === "cerca" && !posicion) { buscarCerca(false); return; }
      vista.orden = ev.target.value;
      aplicar(false);
    });
    $("cerca-de-mi").addEventListener("click", function () { buscarCerca(true); });
    $("lista").addEventListener("click", function (ev) {
      var b = ev.target.closest("button");
      if (!b) return;
      if (b.dataset.accion === "ver-osm") { cambiar({ verOsm: true }); return; }
      if (b.dataset.id) { abrir(empresaDe(b.dataset.id), b); return; }
      var o = OSM.filter(function (x) { return String(x.osm_id) === b.dataset.osm; })[0];
      if (!o || !mapa) return;
      if (enMovil()) $("mapa-caja").scrollIntoView({ block: "center" });
      mapa.setView([o.lat, o.lon], Math.max(mapa.getZoom(), 15));
      marcadoresOsm[o.osm_id].openPopup();
    });
    $("ficha").addEventListener("click", function (ev) {
      var b = ev.target.closest("[data-accion]");
      if (!b) return;
      if (b.dataset.accion === "cerrar") cerrar();
      if (b.dataset.accion === "compartir") compartir(b);
      if (b.dataset.accion === "ver-mapa") {
        var e = empresaDe(vista.ficha), cual = Number(b.dataset.centro || 0);
        if (!enMovil()) { enfocar(e, cual); return; }
        volverFoco = null;
        cerrar();
        setTimeout(function () { $("mapa-caja").scrollIntoView({ block: "center" }); enfocar(e, cual); }, 60);
      }
    });
    $("velo").addEventListener("click", cerrar);
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") cerrar(); });
    window.addEventListener("popstate", function () { leerDireccion(false); });
  }

  function arrancar() {
    pintarPortada();
    crearMapa();
    escuchar();
    leerDireccion(true);
    if (vista.municipio || vista.estado || vista.soloConEmpleo || vista.verOsm) $("abrir-filtros").click();
    if (vista.ficha) enfocar(empresaDe(vista.ficha));
    arrancado = true;
  }

  arrancar();
})();
