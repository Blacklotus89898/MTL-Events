// List and calendar for /tech and /jobs. <body data-feed> picks the feed.
(function () {
  "use strict";
  var CHIPS = 3, PAGE = 100, MAX_SPAN = 10;
  var WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  var MONTHS = ["January", "February", "March", "April", "May", "June", "July",
                "August", "September", "October", "November", "December"];
  var DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
  var REGIONS = [["", "All"], ["montreal", "Montréal"], ["remote", "Remote"], ["elsewhere", "Elsewhere"]];
  var NAMES = { montreal: "Montréal", remote: "Remote", elsewhere: "Elsewhere" };

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function link(text, url) {
    if (!url || url.slice(0, 8) !== "https://") return el("span", "", text);
    var a = el("a", "", text);
    a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer";
    return a;
  }
  function pad(n) { return n < 10 ? "0" + n : "" + n; }
  function iso(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function parse(s) { var p = s.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function addDay(s) { var d = parse(s); d.setDate(d.getDate() + 1); return iso(d); }
  function monthOf(s) { var d = parse(s); d.setDate(1); return d; }
  function nice(s) {
    var d = parse(s), y = d.getFullYear();
    return WD[(d.getDay() + 6) % 7] + " " + d.getDate() + " " + MONTHS[d.getMonth()].slice(0, 3) +
      (y === new Date().getFullYear() ? "" : " " + y);
  }

  var today = iso(new Date());

  var FEEDS = {
    tech: {
      url: function () { return "/api/tech"; },
      key: "events", noun: "event", empty: "No upcoming events match.",
      date: function (e) { return e.start; },
      head: function (d) { return d < today ? "Running now" : d === today ? "Today" : nice(d); },
      chip: function (e) { return e.title; },
      days: function (e) {
        var out = [], d = e.start;
        while (d <= e.end && out.length < MAX_SPAN) { out.push({ day: d }); d = addDay(d); }
        if (e.cfp_end && e.cfp_end >= today) out.push({ day: e.cfp_end, due: true });
        return out;
      },
      title: function (e) { return e.title; },
      meta: function (e) {
        var bits = [];
        if (e.end !== e.start) bits.push(nice(e.start) + " → " + nice(e.end));
        if (e.time) bits.push(e.time);
        if (e.approx) bits.push("date can be off by one day, check the link");
        if (e.place) bits.push(e.place);
        bits.push(e.source);
        return bits;
      }
    },
    jobs: {
      url: function () { return "/api/jobs" + ($("all") && $("all").checked ? "?all=1" : ""); },
      key: "jobs", noun: "open job", empty: "No open jobs match.",
      date: function (j) { return j.posted; },
      head: function (d) { return "Posted " + (d === today ? "today" : nice(d)); },
      chip: function (j) { return j.company + " · " + j.title; },
      days: function (j) { return [{ day: j.posted }]; },
      title: function (j) { return j.company + " · " + j.title; },
      meta: function (j) { return [j.locations.slice(0, 4).join("; ") + (j.locations.length > 4 ? " +" + (j.locations.length - 4) : ""), j.source]; }
    }
  };
  var feed = FEEDS[document.body.getAttribute("data-feed")];

  var params = new URLSearchParams(location.search);
  var region = NAMES[params.get("region")] ? params.get("region") : "";
  var mode = params.get("view") === "calendar" ? "calendar" : "list";
  var items = [], shown = [], byDay = {}, limit = PAGE, selected = today, month = monthOf(today);

  function li(e, due) {
    var row = el("li");
    row.appendChild(link(due ? "Proposals due: " + e.title : feed.title(e), due ? e.cfp_url : e.url));
    var m = el("div", "meta");
    e.regions.forEach(function (r) { m.appendChild(el("span", "tag", NAMES[r] || r)); });
    m.appendChild(document.createTextNode(feed.meta(e).filter(Boolean).join(" · ")));
    row.appendChild(m);
    if (!due && e.cfp_end && e.cfp_end >= today) {
      var c = el("div", "meta due-note");
      c.appendChild(link("Talk proposals due " + nice(e.cfp_end), e.cfp_url));
      row.appendChild(c);
    }
    return row;
  }

  function renderList() {
    var ul = $("list"), prev = null;
    ul.textContent = "";
    if (!shown.length) { ul.appendChild(el("li", "empty", feed.empty)); return; }
    shown.slice(0, limit).forEach(function (e) {
      var h = feed.head(feed.date(e));
      if (h !== prev) { ul.appendChild(el("li", "head", h)); prev = h; }
      ul.appendChild(li(e));
    });
    if (shown.length > limit) {
      var more = el("li", "more-btn"), b = el("button", "", "Show more (" + (shown.length - limit) + " left)");
      b.type = "button";
      b.addEventListener("click", function () { limit += PAGE; renderList(); });
      more.appendChild(b); ul.appendChild(more);
    }
  }

  function renderDay() {
    var evs = byDay[selected] || [], n = evs.length;
    $("day-title").textContent = nice(selected) + " · " + n;
    $("day-list").textContent = "";
    if (!n) $("day-list").appendChild(el("li", "empty", "Nothing on this day."));
    evs.forEach(function (x) { $("day-list").appendChild(li(x.e, x.due)); });
  }

  function renderGrid() {
    var grid = $("grid"), keys = Object.keys(byDay).concat(today).sort();
    var lo = monthOf(keys[0]), hi = monthOf(keys[keys.length - 1]);
    if (month < lo) month = lo;
    if (month > hi) month = hi;
    $("month").textContent = MONTHS[month.getMonth()] + " " + month.getFullYear();
    $("prev").disabled = month <= lo;
    $("next").disabled = month >= hi;
    grid.textContent = "";
    WD.forEach(function (w) { grid.appendChild(el("div", "wd", w)); });
    var blanks = (month.getDay() + 6) % 7, d = iso(month);
    for (var i = 0; i < blanks; i++) grid.appendChild(el("div", "cell blank"));
    while (parse(d).getMonth() === month.getMonth()) {
      (function (day) {
        var evs = byDay[day] || [];
        var cell = el("button", "cell" + (day === today ? " today" : "") + (day === selected ? " sel" : ""));
        cell.type = "button";
        cell.setAttribute("aria-label", nice(day) + ", " + evs.length + " " + feed.noun + (evs.length === 1 ? "" : "s"));
        cell.setAttribute("aria-pressed", day === selected ? "true" : "false");
        cell.appendChild(el("span", "num", "" + parse(day).getDate()));
        evs.slice(0, CHIPS).forEach(function (x) { cell.appendChild(el("span", "chip" + (x.due ? " due" : ""), feed.chip(x.e))); });
        if (evs.length > CHIPS) cell.appendChild(el("span", "more", "+" + (evs.length - CHIPS)));
        cell.addEventListener("click", function () {
          selected = day; renderGrid(); renderDay();
          var s = $("grid").querySelector(".sel"); if (s) s.focus();
        });
        grid.appendChild(cell);
      })(d);
      d = addDay(d);
    }
  }

  function seg(host, options, current, pick) {
    host.textContent = "";
    options.forEach(function (o) {
      var b = el("button", "", o[1]);
      b.type = "button";
      b.setAttribute("aria-pressed", o[0] === current ? "true" : "false");
      if (o[2] !== undefined) b.appendChild(el("span", "n", "" + o[2]));
      b.addEventListener("click", function () {
        pick(o[0]); update();
        var s = host.querySelector('[aria-pressed="true"]'); if (s) s.focus();
      });
      host.appendChild(b);
    });
  }

  function update() {
    var q = $("q").value.trim().toLowerCase();
    var hits = !q ? items : items.filter(function (e) {
      return [e.title, e.company, e.place, e.source, (e.locations || []).join(" ")].join(" ").toLowerCase().indexOf(q) >= 0;
    });
    function within(r) { return !r ? hits : hits.filter(function (e) { return e.regions.indexOf(r) >= 0; }); }
    shown = within(region);
    limit = PAGE;
    byDay = {};
    shown.forEach(function (e) {
      feed.days(e).forEach(function (x) { (byDay[x.day] = byDay[x.day] || []).push({ e: e, due: x.due }); });
    });
    seg($("regions"), REGIONS.map(function (r) { return [r[0], r[1], within(r[0]).length]; }), region, function (r) { region = r; });
    seg($("views"), [["list", "List"], ["calendar", "Calendar"]], mode, function (v) { mode = v; });
    $("list").hidden = mode !== "list";
    $("calendar").hidden = mode !== "calendar";
    if (mode === "list") renderList(); else { renderGrid(); renderDay(); }
  }

  var loads = 0;
  function load() {
    var mine = ++loads;
    fetch(feed.url(), { cache: "no-store" })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (mine !== loads) return;  // a newer request is running
        if (!j || !j.available || !Array.isArray(j[feed.key])) throw new Error("unavailable");
        items = j[feed.key].filter(function (e) { return e && DATE_RE.test(feed.date(e) || ""); });
        var down = (j.sources || []).filter(function (s) { return !s.ok; }).map(function (s) { return s.name; });
        $("down").hidden = !down.length;
        $("down").textContent = "Not updated: " + down.join(", ") + ". Showing the last good data.";
        $("status").textContent = "Updated " + new Date(j.updated).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
        update();
      })
      .catch(function () {
        if (mine !== loads) return;
        $("status").textContent = "Feed unavailable, retrying in 1 minute";
        setTimeout(load, 60000);
        if (!items.length) update();
      });
  }

  $("q").addEventListener("input", update);
  if ($("all")) $("all").addEventListener("change", load);
  $("prev").addEventListener("click", function () { month = new Date(month.getFullYear(), month.getMonth() - 1, 1); renderGrid(); });
  $("next").addEventListener("click", function () { month = new Date(month.getFullYear(), month.getMonth() + 1, 1); renderGrid(); });
  load();
  setInterval(load, 3600000);
})();
