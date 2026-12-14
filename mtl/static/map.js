(function () {
  "use strict";
  var METRO = { "1": "Green", "2": "Orange", "4": "Yellow", "5": "Blue" };
  var COLORS = { disrupted: "#e5484d", unknown: "#6b7394" };
  var EMPTY = { type: "FeatureCollection", features: [] };
  var ROUTE_RE = /^[0-9A-Za-z]{1,5}$/;
  var MAX_ROUTES = 50;
  var DEFAULT_BUS = "#f5f5f5";
  var ALL_ROUTES = "#7a86b8"; // unselected routes when "All routes" is on
  // 12 categorical colours for the dark basemap; avoids metro green/orange/yellow/blue and disruption red.
  var PALETTE = ["#ff4fa3", "#00d4d4", "#a8e000", "#9d7bff", "#ff8a65", "#4dd0a8",
                 "#e040fb", "#8ab4ff", "#ffb3c7", "#c7a6ff", "#7be0ff", "#d4d97a"];
  var BIXI_COLORS = { none: "#e5484d", low: "#f5a524", ok: "#3fb950", off: "#6b7394" };

  var routesBtn = document.getElementById("routes-btn");
  var allBtn = document.getElementById("all-btn");
  var picker = document.getElementById("picker");
  var searchEl = document.getElementById("route-search");
  var clearBtn = document.getElementById("route-clear");
  var listEl = document.getElementById("route-list");
  var legendEl = document.getElementById("legend");
  var metroEl = document.getElementById("metro");
  var updatedEl = document.getElementById("updated");

  var shapes = [];            // all shape features
  var metroLines = {};        // line id -> {name,color,status,message}
  var routeInfo = {};         // route -> long_name
  var selected = [];          // routes in selection order
  var colorOf = {};           // selected route -> colour
  var bixiOn = false;
  var allOn = false;
  var legendOpen = true;
  var fetchedAt = null, baseAge = 0;
  var busSeq = 0;
  var rowByRoute = {};        // route -> {label, box}

  function getJSON(url, cacheMode) {
    return fetch(url, { cache: cacheMode || "no-store" }).then(function (r) { return r.json(); });
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function routeLabel(r) {
    return routeInfo[r] ? r + " · " + routeInfo[r] : r;
  }

  // ---- selection ----
  function pickColor() {
    var used = {};
    selected.forEach(function (r) { used[colorOf[r]] = true; });
    for (var i = 0; i < PALETTE.length; i++) if (!used[PALETTE[i]]) return PALETTE[i];
    return PALETTE[selected.length % PALETTE.length];
  }
  function addRoute(r) {
    if (selected.indexOf(r) >= 0 || selected.length >= MAX_ROUTES) return false;
    colorOf[r] = pickColor();
    selected.push(r);
    return true;
  }
  function removeRoute(r) {
    var i = selected.indexOf(r);
    if (i < 0) return;
    selected.splice(i, 1);
    delete colorOf[r];
  }
  function syncUrl() {
    var p = [];
    if (selected.length) p.push("routes=" + encodeURIComponent(selected.join(",")));
    if (allOn) p.push("all=1");
    if (bixiOn) p.push("bixi=1");
    history.replaceState(null, "", location.pathname + (p.length ? "?" + p.join("&") : ""));
  }
  function selectionChanged() {
    routesBtn.textContent = "Routes (" + selected.length + ")";
    Object.keys(rowByRoute).forEach(function (r) { rowByRoute[r].box.checked = selected.indexOf(r) >= 0; });
    syncUrl();
    renderLegend();
    setSrc("busline", busLineData());
    loadBuses();
  }

  var q = new URLSearchParams(location.search);
  String(q.get("routes") || "").split(/[\s,]+/).forEach(function (r) {
    if (ROUTE_RE.test(r)) addRoute(r);
  });
  bixiOn = q.get("bixi") === "1";
  allOn = q.get("all") === "1";
  allBtn.setAttribute("aria-pressed", allOn ? "true" : "false");
  allBtn.addEventListener("click", function () {
    allOn = !allOn;
    allBtn.setAttribute("aria-pressed", allOn ? "true" : "false");
    selectionChanged();
  });
  routesBtn.textContent = "Routes (" + selected.length + ")";

  // ---- picker ----
  function setPicker(open) {
    picker.hidden = !open;
    routesBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) searchEl.focus();
  }
  routesBtn.addEventListener("click", function () { setPicker(picker.hidden); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !picker.hidden) { setPicker(false); routesBtn.focus(); }
  });
  document.addEventListener("mousedown", function (e) {
    if (!picker.hidden && !picker.contains(e.target) && e.target !== routesBtn) setPicker(false);
  });
  clearBtn.addEventListener("click", function () {
    selected = [];
    colorOf = {};
    selectionChanged();
  });
  function filterList() {
    var t = searchEl.value.trim().toLowerCase();
    Object.keys(rowByRoute).forEach(function (r) {
      var txt = (r + " " + (routeInfo[r] || "")).toLowerCase();
      rowByRoute[r].label.hidden = t !== "" && txt.indexOf(t) < 0;
    });
  }
  searchEl.addEventListener("input", filterList);
  function sortRoutes(a, b) {
    var na = /^[0-9]+$/.test(a), nb = /^[0-9]+$/.test(b);
    if (na && nb) return parseInt(a, 10) - parseInt(b, 10);
    if (na !== nb) return na ? -1 : 1;
    return a < b ? -1 : a > b ? 1 : 0;
  }
  function buildList() {
    listEl.textContent = "";
    rowByRoute = {};
    Object.keys(routeInfo).sort(sortRoutes).forEach(function (r) {
      var label = el("label");
      var box = el("input");
      box.type = "checkbox";
      box.checked = selected.indexOf(r) >= 0;
      box.addEventListener("change", function () {
        if (box.checked) {
          if (!addRoute(r)) { box.checked = false; return; }
        } else {
          removeRoute(r);
        }
        selectionChanged();
      });
      label.appendChild(box);
      label.appendChild(el("span", "", routeLabel(r)));
      listEl.appendChild(label);
      rowByRoute[r] = { label: label, box: box };
    });
    filterList();
  }

  // ---- legend ----
  function row(swatch, text, extra) {
    var r = el("div", "lg-row");
    r.appendChild(swatch);
    r.appendChild(el("span", "lg-text", text));
    if (extra) r.appendChild(extra);
    return r;
  }
  function lineSwatch(color, dashed) {
    var s = el("span", "line" + (dashed ? " dashed" : ""));
    s.style.borderTopColor = color;
    return s;
  }
  function pointSwatch(color) {
    var s = el("span", "pt");
    s.style.background = color;
    return s;
  }
  function renderLegend() {
    legendEl.textContent = "";
    var head = el("div", "lg-head");
    head.appendChild(el("span", "", "Legend"));
    var tg = el("button", "lg-toggle", legendOpen ? "−" : "+");
    tg.type = "button";
    tg.title = legendOpen ? "Collapse legend" : "Expand legend";
    tg.setAttribute("aria-expanded", legendOpen ? "true" : "false");
    tg.addEventListener("click", function () { legendOpen = !legendOpen; renderLegend(); });
    head.appendChild(tg);
    legendEl.appendChild(head);
    if (!legendOpen) return;

    legendEl.appendChild(el("div", "lg-sec", "Metro"));
    Object.keys(METRO).forEach(function (id) {
      var l = metroLines[id];
      var status = l && l.status ? l.status : "unknown";
      var dis = status === "disrupted";
      var color = dis ? COLORS.disrupted : (l && l.status !== "unknown" && l.color ? l.color : COLORS.unknown);
      legendEl.appendChild(row(lineSwatch(color, dis), METRO[id] + " — " + status));
    });

    legendEl.appendChild(el("div", "lg-sec", "Buses"));
    if (allOn) legendEl.appendChild(row(lineSwatch(ALL_ROUTES, false), "All routes (" + Object.keys(routeInfo).length + ")"));
    if (!selected.length) {
      legendEl.appendChild(row(pointSwatch(DEFAULT_BUS), allOn ? "Buses · click a line to highlight" : "All buses"));
    } else {
      selected.forEach(function (r) {
        var rm = el("button", "rm", "×");
        rm.type = "button";
        rm.title = "Remove route " + r;
        rm.addEventListener("click", function () { removeRoute(r); selectionChanged(); });
        legendEl.appendChild(row(lineSwatch(colorOf[r], false), routeLabel(r), rm));
      });
    }

    legendEl.appendChild(el("div", "lg-sec", "BIXI"));
    var lab = el("label", "lg-row");
    var box = el("input");
    box.type = "checkbox";
    box.checked = bixiOn;
    box.addEventListener("change", function () { setBixi(box.checked); });
    lab.appendChild(box);
    lab.appendChild(el("span", "lg-text", "BIXI stations"));
    var key = el("span", "key");
    [["none", "0", "0 bikes"], ["low", "1\u20132", "1\u20132 bikes"], ["ok", "3+", "3+ bikes"],
     ["off", "off", "not renting"]].forEach(function (k) {
      var item = el("span", "key-item");
      item.title = k[2];
      item.appendChild(pointSwatch(BIXI_COLORS[k[0]]));
      item.appendChild(el("span", "", k[1]));
      key.appendChild(item);
    });
    legendEl.appendChild(lab);
    var keyRow = el("div", "lg-row");
    keyRow.appendChild(key);
    legendEl.appendChild(keyRow);
  }

  // ---- map ----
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
    var feats = [];
    shapes.forEach(function (f) {
      var r = String(f.properties.route);
      if (f.properties.kind !== "bus" || !(colorOf[r] || allOn)) return;
      var hl = colorOf[r] ? 1 : 0;
      feats.push({ type: "Feature", geometry: f.geometry,
        properties: { route: r, label: routeLabel(r), hl: hl, color: hl ? colorOf[r] : ALL_ROUTES } });
    });
    return { type: "FeatureCollection", features: feats };
  }
  function renderHeader() {
    metroEl.textContent = "";
    Object.keys(METRO).forEach(function (id) {
      var l = metroLines[id];
      var d = el("span", "dot " + (l ? l.status : "unknown"));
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
    renderLegend();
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
  var shapesRetry = null;
  function retryShapes() {
    if (shapesRetry === null) shapesRetry = setTimeout(function () { shapesRetry = null; loadShapes(); }, 30000);
  }
  function loadShapes() {
    // "no-cache" (not "no-store") so the browser revalidates with the ETag
    return getJSON("/api/shapes", "no-cache").then(function (j) {
      if (!(j && j.features)) retryShapes();
      if (j && j.features) {
        shapes = j.features;
        routeInfo = {};
        shapes.forEach(function (f) {
          var p = f.properties;
          if (p.kind !== "bus") return;
          var r = String(p.route);
          if (!ROUTE_RE.test(r)) return;
          if (!routeInfo[r]) routeInfo[r] = String(p.long_name || "");
        });
        buildList();
        refreshStatic();
      }
    }).catch(retryShapes);
  }
  function loadBuses() {
    var mine = ++busSeq;
    var qs = selected.length && !allOn ? "?routes=" + encodeURIComponent(selected.join(",")) : "";
    return getJSON("/api/buses" + qs).then(function (j) {
      if (mine !== busSeq) return;
      var feats = [];
      if (j && Array.isArray(j.vehicles)) {
        j.vehicles.forEach(function (v) {
          if (typeof v.lat !== "number" || typeof v.lon !== "number") return;
          var r = String(v.route);
          feats.push({ type: "Feature", geometry: { type: "Point", coordinates: [v.lon, v.lat] },
            properties: { route: r, color: colorOf[r] || DEFAULT_BUS } });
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
  function bixiColor(s) {
    if (!s.renting) return BIXI_COLORS.off;
    return s.bikes <= 0 ? BIXI_COLORS.none : s.bikes <= 2 ? BIXI_COLORS.low : BIXI_COLORS.ok;
  }
  function loadBixi() {
    if (!bixiOn) return Promise.resolve();
    return getJSON("/api/bixi").then(function (j) {
      if (!bixiOn) return;
      var feats = [];
      if (j && Array.isArray(j.stations)) {
        j.stations.forEach(function (s) {
          if (typeof s.lat !== "number" || typeof s.lon !== "number") return;
          feats.push({ type: "Feature", geometry: { type: "Point", coordinates: [s.lon, s.lat] },
            properties: { name: String(s.name), bikes: s.bikes, ebikes: s.ebikes, docks: s.docks, color: bixiColor(s) } });
        });
      }
      setSrc("bixi", { type: "FeatureCollection", features: feats });
    }).catch(function () {});
  }
  function setBixi(on) {
    bixiOn = on;
    if (map.getLayer("bixi")) map.setLayoutProperty("bixi", "visibility", on ? "visible" : "none");
    if (!on) setSrc("bixi", EMPTY);
    syncUrl();
    if (on) loadBixi();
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
  function plural(n, w) { return n + " " + w + (n === 1 ? "" : "s"); }

  function setupLayers() {
    map.addSource("metro", { type: "geojson", data: EMPTY });
    map.addSource("busline", { type: "geojson", data: EMPTY });
    map.addSource("buses", { type: "geojson", data: EMPTY });
    map.addSource("bixi", { type: "geojson", data: EMPTY });
    map.addLayer({ id: "busline", type: "line", source: "busline", layout: { "line-sort-key": ["get", "hl"] },
      paint: { "line-color": ["coalesce", ["get", "color"], DEFAULT_BUS],
        "line-width": ["case", ["==", ["get", "hl"], 1], 2.5, 1.2],
        "line-opacity": ["case", ["==", ["get", "hl"], 1], 0.85, 0.45] } });
    map.addLayer({ id: "metro", type: "line", source: "metro", layout: { "line-cap": "round" },
      paint: { "line-color": ["get", "color"], "line-width": 4,
        "line-dasharray": ["case", ["==", ["get", "status"], "disrupted"], ["literal", [2, 2]], ["literal", [1, 0]]] } });
    map.addLayer({ id: "bixi", type: "circle", source: "bixi",
      layout: { visibility: bixiOn ? "visible" : "none" },
      paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 11, 5, 15, 8],
        "circle-color": ["get", "color"], "circle-stroke-width": 1, "circle-stroke-color": "#14161f" } });
    map.addLayer({ id: "buses", type: "circle", source: "buses",
      paint: { "circle-radius": 4, "circle-color": ["get", "color"], "circle-stroke-width": 1, "circle-stroke-color": "#14161f" } });
    map.addLayer({ id: "buslabels", type: "symbol", source: "buses", minzoom: 13,
      layout: { "text-field": ["get", "route"], "text-size": 11, "text-offset": [0, -1.1], "text-font": ["Noto Sans Regular"], "text-allow-overlap": false },
      paint: { "text-color": "#e6e8f2", "text-halo-color": "#14161f", "text-halo-width": 1.2 } });
    wire("metro", function (p) { return p.title + ": " + p.message; });
    wire("busline", function (p) { return p.label + (p.hl ? "" : " · click to highlight"); });
    map.on("click", "busline", function (e) {
      var p = e.features[0].properties;
      if (!p.hl && addRoute(String(p.route))) selectionChanged();
    });
    wire("buses", function (p) { return "Route " + p.route; });
    wire("bixi", function (p) {
      return p.name + " — " + plural(p.bikes, "bike") + " (" + plural(p.ebikes, "e-bike") + "), " + plural(p.docks, "dock");
    });
  }

  renderLegend();
  renderHeader();
  map.on("load", function () {
    try { setupLayers(); } catch (e) { if (window.console) console.error("layer setup failed", e); }
    loadShapes();
    loadMetro();
    loadBuses();
    loadBixi();
    setInterval(loadBuses, 30000);
    setInterval(loadMetro, 60000);
    setInterval(loadShapes, 600000);
    setInterval(loadBixi, 60000);
    setInterval(tick, 1000);
  });
})();
