/* NRI Panchang widget: today's panchang for one city, for temple and community websites.

   Embed:
   <div class="nri-panchang" data-city="dallas-tx" data-lang="te"><a href="https://nripanchang.com/telugu/dallas-tx/">Telugu Panchangam for Dallas</a></div>
   <script src="https://nripanchang.com/widget.js" async></script>

   data-lang: te, kn, ta, ml, hi, gu or en. The link inside the div stays visible below the card (and is what
   shows if scripts are off). Data comes from small month files at /widget/{lang}/{city}/{YYYY-MM}.json. */
(function () {
  var me = document.currentScript;
  var root = me ? me.src.replace(/\/widget\.js.*$/, "") : "https://nripanchang.com";
  var CSS =
    ":host{all:initial;display:block;max-width:360px;font:15px/1.4 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;color:#2a1608}" +
    ".card{background:#fffcf3;border:1px solid #e3d3b2;border-radius:10px;overflow:hidden;box-shadow:0 1px 3px rgb(42 22 8/.12)}" +
    ".top{background:#f4c247;padding:10px 14px;display:flex;justify-content:space-between;align-items:baseline;gap:8px}" +
    ".city{font-weight:700;font-size:15px}.date{font-size:13px;color:#4a3220;white-space:nowrap}" +
    ".body{padding:10px 14px 12px}" +
    ".fest{background:#b8261a;color:#fff;border-radius:6px;padding:6px 10px;margin:0 0 10px;font-weight:600}" +
    "dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:6px 12px}" +
    "dt{color:#6b5640;font-size:13px;padding-top:1px}dd{margin:0;font-weight:600}" +
    ".n{font-weight:600}.en{font-weight:400;color:#4a3220;font-size:13px}.until{font-weight:400;color:#6b5640;font-size:12px;display:block}" +
    ".rahu{color:#93190f}" +
    ".next{margin:10px 0 0;padding-top:8px;border-top:1px dashed #e3d3b2;font-size:13px;color:#4a3220}" +
    ".more{display:inline-block;margin-top:10px;color:#1d5a39;font-weight:600;font-size:13px;text-decoration:none}" +
    ".more:hover{text-decoration:underline}" +
    ".credit{display:block;padding:6px 2px 0;font-size:12px;color:#6b5640}" +
    "::slotted(a){color:#6b5640}";

  function ymd(tz, offset) {
    var d = new Date(Date.now() + (offset || 0) * 864e5);
    try {
      return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(d);
    } catch (e) {
      return d.toISOString().slice(0, 10);
    }
  }
  function pretty(iso) {
    var p = iso.split("-");
    return new Date(Date.UTC(+p[0], p[1] - 1, +p[2])).toLocaleDateString("en-US",
      { weekday: "short", month: "short", day: "numeric", timeZone: "UTC" });
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function name(native, en) {
    var s = el("span");
    s.appendChild(el("span", "n", native));
    if (en && en !== native) s.appendChild(el("span", "en", " " + en));
    return s;
  }
  function get(url) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
  }

  function render(host, data, today) {
    var day = null;
    for (var i = 0; i < data.d.length; i++) if (data.d[i][0] === today) day = data.d[i];
    if (!day) return;
    var sh = host.shadowRoot || host.attachShadow({ mode: "open" });
    sh.textContent = "";
    var st = el("style"); st.textContent = CSS; sh.appendChild(st);
    var card = el("div", "card");
    var top = el("div", "top");
    top.appendChild(el("span", "city", data.c));
    top.appendChild(el("span", "date", pretty(today)));
    card.appendChild(top);
    var body = el("div", "body");
    day[10].forEach(function (f) { body.appendChild(el("p", "fest", "Today: " + f[0] + (f[1] !== f[0] ? " · " + f[1] : ""))); });
    var dl = el("dl");
    function row(label, node, cls) {
      dl.appendChild(el("dt", null, label));
      var dd = el("dd", cls);
      if (typeof node === "string") dd.textContent = node; else dd.appendChild(node);
      dl.appendChild(dd);
      return dd;
    }
    var t = name(day[1], day[2]); t.appendChild(el("span", "until", "until " + day[3]));
    row("Tithi", t);
    var n = name(day[4], day[5]); n.appendChild(el("span", "until", "until " + day[6]));
    row("Nakshatra", n);
    row("Sunrise", day[7] + " · Sunset " + day[8]);
    row("Rahu Kalam", day[9], "rahu");
    body.appendChild(dl);
    var ahead = [];
    data.d.forEach(function (x) { if (x[0] > today) x[10].forEach(function (g) { ahead.push([x[0], g[0], g[1]]); }); });
    ahead = ahead.concat(data.n || []);
    if (ahead.length) {
      var f = ahead[0];
      body.appendChild(el("p", "next", "Next: " + f[1] + (f[2] !== f[1] ? " (" + f[2] + ")" : "") + " on " + pretty(f[0])));
    }
    var more = el("a", "more", "Full panchang for " + data.c + " →");
    more.href = data.u + "?utm_source=widget&utm_medium=embed&utm_campaign=" + encodeURIComponent(location.hostname);
    more.target = "_blank"; more.rel = "noopener";
    body.appendChild(more);
    card.appendChild(body);
    sh.appendChild(card);
    var credit = el("span", "credit");
    credit.appendChild(el("slot"));
    sh.appendChild(credit);
  }

  function load(host) {
    var city = (host.getAttribute("data-city") || "dallas-tx").replace(/[^a-z0-9-]/g, "");
    var lang = (host.getAttribute("data-lang") || "te").replace(/[^a-z]/g, "");
    var base = root + "/widget/" + lang + "/" + city + "/";
    // the visitor's month first; if the city's date is in another month, fetch that one
    var guess = ymd(Intl.DateTimeFormat().resolvedOptions().timeZone);
    get(base + guess.slice(0, 7) + ".json").then(function (data) {
      var today = ymd(data.z);
      if (today.slice(0, 7) === guess.slice(0, 7)) return render(host, data, today);
      return get(base + today.slice(0, 7) + ".json").then(function (d2) { render(host, d2, today); });
    }).catch(function () { /* keep the plain link */ });
  }

  function init() {
    var hosts = document.querySelectorAll(".nri-panchang:not([data-ready])");
    for (var i = 0; i < hosts.length; i++) {
      hosts[i].setAttribute("data-ready", "");
      load(hosts[i]);
    }
  }
  window.NRI_PANCHANG_INIT = init;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
