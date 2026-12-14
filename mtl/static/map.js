(function () {
  "use strict";
  var METRO = { "1": "Green", "2": "Orange", "4": "Yellow", "5": "Blue" };
  var COLORS = { disrupted: "#e5484d", unknown: "#6b7394" };
  var EMPTY = { type: "FeatureCollection", features: [] };
  var ROUTE_RE = /^[0-9A-Za-z]{1,5}$/;
  var input = document.getElementById("routes");
  var metroEl = document.getElementById("metro");
  var updatedEl = document.getElementById("updated");

  var shapes = [];            // all shape features
  var metroLines = {};        // line id -> {name,color,status,message}
  var routes = [];
  var fetchedAt = null, baseAge = 0;
  var busRoutes = {};         // route -> color

  function parseRoutes(text) {
    var out = [];
    String(text).split(/[\s,]+/).forEach(function (r) {
      if (ROUTE_RE.test(r) && out.indexOf(r) < 0 && out.length < 50) out.push(r);
    });
    return out;
  }
  function getJSON(url) {
    return fetch(url, { cache: "no-store" }).then(function (r) { return r.json(); });
  }

  routes = parseRoutes(new URLSearchParams(location.search).get("routes") || "");
  input.value = routes.join(", ");

  var map = new maplibregl.Map({
    container: "map",
    style: "https://tiles.openfreemap.org/styles/dark",
    center: [-73.62, 45.52],
    zoom: 11
  });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "bottom-right");
  var popup = new maplibregl.Popup({ closeButton: false, closeOnClick: true, maxWidth: "260px" });

  function metroColor(l) {
    return l && COLORS[l.status] ? COLORS[l.status] : (l ? l.color : COLORS.unknown);
  }
  function metroData() {
    var feats = [];
    shapes.forEach(function (f) {
      var p = f.properties;
      if (p.kind !== "metro") return;
      var id = METRO[p.route] ? p.route : null;
      var l = id ? metroLines[id] : null;
      feats.push({ type: "Feature", geometry: f.geometry, properties: {
        title: (l ? l.name : (p.name || p.route)) + " line",
        status: l ? l.status : "unknown",
        color: metroColor(l) || p.color,
        message: (l && l.message) || (l ? l.status : "unknown")
      } });
    });
    return { type: "FeatureCollection", features: feats };
  }
  function busLineData() {
    return { type: "FeatureCollection", features: shapes.filter(function (f) {
      return f.properties.kind === "bus" && routes.indexOf(String(f.properties.route)) >= 0;
    }) };
  }
  function renderHeader() {
    metroEl.textContent = "";
    Object.keys(METRO).forEach(function (id) {
      var l = metroLines[id];
      var d = document.createElement("span");
      d.className = "dot " + (l ? l.status : "unknown");
      d.style.background = l ? l.color : "";
      d.title = METRO[id] + (l ? ": " + l.status : "");
      metroEl.appendChild(d);
    });
  }
  function setSrc(id, data) {
    var s = map.getSource(id);
    if (s) s.setData(data);
  }
  function refreshStatic() {
    setSrc("metro", metroData());
    setSrc("busline", busLineData());
    renderHeader();
  }

  function loadMetro() {
    return getJSON("/api/metro").then(function (j) {
      metroLines = {};
      if (j && j.available && Array.isArray(j.lines)) {
        j.lines.forEach(function (l) { metroLines[String(l.id)] = l; });
      }
      refreshStatic();
    }).catch(function () {});
  }
  function loadShapes() {
    return getJSON("/api/shapes").then(function (j) {
      if (j && j.features) {
        shapes = j.features;
        busRoutes = {};
        shapes.forEach(function (f) {
          if (f.properties.kind === "bus") busRoutes[String(f.properties.route)] = f.properties.color;
        });
        refreshStatic();
      }
    }).catch(function () {});
  }
  function loadBuses() {
    var q = routes.length ? "?routes=" + encodeURIComponent(routes.join(",")) : "";
    return getJSON("/api/buses" + q).then(function (j) {
      var feats = [];
      if (j && Array.isArray(j.vehicles)) {
        j.vehicles.forEach(function (v) {
          if (typeof v.lat !== "number" || typeof v.lon !== "number") return;
          feats.push({ type: "Feature", geometry: { type: "Point", coordinates: [v.lon, v.lat] },
            properties: { route: String(v.route), color: busRoutes[String(v.route)] || "#f5f5f5" } });
        });
        fetchedAt = Date.now();
        baseAge = typeof j.age_s === "number" ? j.age_s : 0;
      } else {
        fetchedAt = null;
      }
      setSrc("buses", { type: "FeatureCollection", features: feats });
      tick();
    }).catch(function () {});
  }
  function tick() {
    updatedEl.textContent = fetchedAt === null ? "updated —" :
      "updated " + Math.round(baseAge + (Date.now() - fetchedAt) / 1000) + " s ago";
  }

  function showPopup(e, text) {
    popup.setLngLat(e.lngLat).setText(text).addTo(map);
  }
  function wire(layer, textFn) {
    map.on("mousemove", layer, function (e) {
      map.getCanvas().style.cursor = "pointer";
      showPopup(e, textFn(e.features[0].properties));
    });
    map.on("click", layer, function (e) { showPopup(e, textFn(e.features[0].properties)); });
    map.on("mouseleave", layer, function () { map.getCanvas().style.cursor = ""; popup.remove(); });
  }

  map.on("load", function () {
    map.addSource("metro", { type: "geojson", data: EMPTY });
    map.addSource("busline", { type: "geojson", data: EMPTY });
    map.addSource("buses", { type: "geojson", data: EMPTY });
    map.addLayer({ id: "busline", type: "line", source: "busline",
      paint: { "line-color": ["coalesce", ["get", "color"], "#f5f5f5"], "line-width": 2, "line-opacity": 0.7 } });
    map.addLayer({ id: "metro", type: "line", source: "metro", layout: { "line-cap": "round" },
      paint: { "line-color": ["get", "color"], "line-width": 4,
        "line-dasharray": ["case", ["==", ["get", "status"], "disrupted"], ["literal", [2, 2]], ["literal", [1, 0]]] } });
    map.addLayer({ id: "buses", type: "circle", source: "buses",
      paint: { "circle-radius": 4, "circle-color": ["get", "color"], "circle-stroke-width": 1, "circle-stroke-color": "#14161f" } });
    map.addLayer({ id: "buslabels", type: "symbol", source: "buses", minzoom: 13,
      layout: { "text-field": ["get", "route"], "text-size": 11, "text-offset": [0, -1.1], "text-font": ["Noto Sans Regular"], "text-allow-overlap": false },
      paint: { "text-color": "#e6e8f2", "text-halo-color": "#14161f", "text-halo-width": 1.2 } });
    wire("metro", function (p) { return p.title + ": " + p.message; });
    wire("buses", function (p) { return "Route " + p.route; });
    loadShapes();
    loadMetro();
    loadBuses();
    setInterval(loadBuses, 30000);
    setInterval(loadMetro, 60000);
    setInterval(loadShapes, 600000);
    setInterval(tick, 1000);
  });

  input.addEventListener("change", function () {
    routes = parseRoutes(input.value);
    input.value = routes.join(", ");
    var url = location.pathname + (routes.length ? "?routes=" + encodeURIComponent(routes.join(",")) : "");
    history.replaceState(null, "", url);
    if (map.getSource("busline")) { setSrc("busline", busLineData()); loadBuses(); }
  });
})();
