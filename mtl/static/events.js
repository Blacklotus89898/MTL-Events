(function () {
  "use strict";
  var WINDOW_DAYS = 31;   // /api/events?days= max
  var LONG_DAYS = 7;      // events spanning more than this go in "Ongoing"
  var CHIPS = 3;
  var WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July",
                "August", "September", "October", "November", "December"];
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;

  var gridEl = document.getElementById("grid");
  var monthEl = document.getElementById("month");
  var prevBtn = document.getElementById("prev");
  var nextBtn = document.getElementById("next");
  var statusEl = document.getElementById("status");
  var dayTitle = document.getElementById("day-title");
  var dayList = document.getElementById("day-list");
  var ongoingEl = document.getElementById("ongoing");
  var ongoingSum = document.getElementById("ongoing-sum");
  var ongoingList = document.getElementById("ongoing-list");

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function pad(n) { return n < 10 ? "0" + n : "" + n; }
  function iso(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function parse(s) { var p = s.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function addDays(d, n) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() + n); return x; }
  function daysBetween(a, b) { return Math.round((parse(b) - parse(a)) / 86400000); }
  function nice(s) { var d = parse(s); return WD[(d.getDay() + 6) % 7] + " " + d.getDate() + " " + MONTHS[d.getMonth()].slice(0, 3); }

  var today = iso(new Date());
  var last = iso(addDays(parse(today), WINDOW_DAYS - 1));
  var byDay = {};      // iso -> [event]
  var ongoing = [];
  var view = parse(today); view.setDate(1);
  var selected = today;

  function index(events) {
    byDay = {}; ongoing = [];
    events.forEach(function (e) {
      if (!e || typeof e.title !== "string" || !DATE_RE.test(e.start || "")) return;
      var end = DATE_RE.test(e.end || "") && e.end >= e.start ? e.end : e.start;
      if (daysBetween(e.start, end) >= LONG_DAYS) { ongoing.push({ e: e, end: end }); return; }
      var d = e.start < today ? today : e.start;
      var stop = end > last ? last : end;
      while (d <= stop) { (byDay[d] = byDay[d] || []).push(e); d = iso(addDays(parse(d), 1)); }
    });
    ongoing.sort(function (a, b) { return a.end < b.end ? -1 : a.end > b.end ? 1 : 0; });
  }

  function meta(e, extra) {
    var bits = [];
    if (extra) bits.push(extra);
    if (e.place) bits.push(e.place);
    if (e.borough && e.borough !== e.place) bits.push(e.borough);
    if (e.type) bits.push(e.type);
    if (e.cost) bits.push(e.cost);
    return el("div", "meta", bits.join(" · "));
  }
  function item(e, extra) {
    var li = el("li");
    if (e.url) {
      var a = el("a", "", e.title);
      a.href = e.url; a.target = "_blank"; a.rel = "noopener noreferrer";
      li.appendChild(a);
    } else {
      li.appendChild(el("span", "", e.title));
    }
    li.appendChild(meta(e, extra));
    return li;
  }

  function renderOngoing() {
    ongoingList.textContent = "";
    ongoingEl.hidden = !ongoing.length;
    ongoingSum.textContent = "Ongoing · " + ongoing.length + " exhibitions and multi-week events";
    ongoing.forEach(function (o) { ongoingList.appendChild(item(o.e, "until " + nice(o.end))); });
  }

  function renderDay() {
    var evs = byDay[selected] || [];
    dayTitle.textContent = nice(selected) + " · " + evs.length + " event" + (evs.length === 1 ? "" : "s");
    dayList.textContent = "";
    if (!evs.length) dayList.appendChild(el("li", "empty", "Nothing starting or running that day (see Ongoing)."));
    evs.forEach(function (e) {
      var span = e.end && e.end !== e.start ? nice(e.start) + " → " + nice(e.end) : "";
      dayList.appendChild(item(e, span));
    });
  }

  function inWindow(s) { return s >= today && s <= last; }

  function renderGrid() {
    gridEl.textContent = "";
    monthEl.textContent = MONTHS[view.getMonth()] + " " + view.getFullYear();
    WD.forEach(function (w) { gridEl.appendChild(el("div", "wd", w)); });
    var lead = (view.getDay() + 6) % 7;
    for (var i = 0; i < lead; i++) gridEl.appendChild(el("div", "cell blank"));
    var d = new Date(view.getFullYear(), view.getMonth(), 1);
    while (d.getMonth() === view.getMonth()) {
      var s = iso(d);
      var evs = byDay[s] || [];
      var ok = inWindow(s);
      var cell = el("button", "cell" + (ok ? "" : " out") + (s === today ? " today" : "") + (s === selected ? " sel" : ""));
      cell.type = "button";
      cell.disabled = !ok;
      cell.setAttribute("aria-label", nice(s) + ", " + evs.length + " events");
      cell.appendChild(el("span", "num", String(d.getDate())));
      evs.slice(0, CHIPS).forEach(function (e) { cell.appendChild(el("span", "chip", e.title)); });
      if (evs.length > CHIPS) cell.appendChild(el("span", "more", "+" + (evs.length - CHIPS) + " more"));
      if (ok) {
        (function (day) {
          cell.addEventListener("click", function () { selected = day; renderGrid(); renderDay(); });
        })(s);
      }
      gridEl.appendChild(cell);
      d = addDays(d, 1);
    }
    var first = parse(today); first.setDate(1);
    var lastM = parse(last); lastM.setDate(1);
    prevBtn.disabled = view <= first;
    nextBtn.disabled = view >= lastM;
  }

  prevBtn.addEventListener("click", function () { view = new Date(view.getFullYear(), view.getMonth() - 1, 1); renderGrid(); });
  nextBtn.addEventListener("click", function () { view = new Date(view.getFullYear(), view.getMonth() + 1, 1); renderGrid(); });

  function load() {
    fetch("/api/events?days=" + WINDOW_DAYS, { cache: "no-store" })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!(j && j.available && Array.isArray(j.events))) { statusEl.textContent = "events feed unavailable"; index([]); }
        else { index(j.events); statusEl.textContent = j.events.length + " events · next " + WINDOW_DAYS + " days"; }
        renderOngoing(); renderGrid(); renderDay();
      })
      .catch(function () { statusEl.textContent = "events feed unavailable"; renderGrid(); renderDay(); });
  }
  renderGrid(); renderDay();
  load();
  setInterval(load, 3600000);
})();
