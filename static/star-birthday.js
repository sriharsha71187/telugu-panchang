/* The star birthday page (templates/star_birthday.html). Dates: {city}/star-days.json, from engine/stardays.py.
 * The star and month stay in this page: nothing here sends or stores them. */
window.STAR_BIRTHDAY = function (cities, conf) {
  var $ = function (id) { return document.getElementById(id); };
  var star = $("sb-star"), month = $("sb-month"), box = $("sb-result"), help = $("sb-help"), file = {}, slug = "", asked = 0, counted = false;
  var NAMES = { ml: "Kerala calendar", ta: "Tamil calendar" };

  function day(start, n) { var d = new Date(start + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d; }
  function iso(d) { return d.toISOString().slice(0, 10); }
  function say(d, long) { return d.toLocaleDateString("en-US", { timeZone: "UTC", weekday: long ? "long" : "short", month: long ? "long" : "short", day: "numeric", year: long ? "numeric" : undefined }); }
  function today(tz) { return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }

  // the next birthday by one calendar: { on, other, india }
  function next(data, cal, now) {
    var k, row, s = +star.value;
    for (k = 0; k < data[cal].length; k++) {
      row = data[cal][k];
      if (row[0] !== +month.value || iso(day(data.start, row[1][s])) < now) continue;
      var home = data.india[cal].filter(function (r) { return r[0] === row[0] && Math.abs(r[1][s] - row[1][s]) < 35; })[0];
      return { on: day(data.start, row[1][s]), other: s in row[2] ? day(data.start, row[2][s]) : null, india: home ? day(data.start, home[1][s]) : null };
    }
    return null;
  }
  function detail(x, cal) {
    var out = [];
    if (x.other) out.push("The star comes twice that month, also on " + say(x.other) + ". " + (x.other < x.on ? "The second one counts." : "The first one counts, because the month changes during the second."));
    if (x.india) out.push(iso(x.india) === iso(x.on) ? "Same date in India." : say(x.india) + " in India" + (Math.abs(x.india - x.on) > 5 * 864e5 ? ", where a different return of the star counts." : "."));
    return out.join(" ");
  }
  function show() {
    var ready = star.value !== "" && month.value !== "";
    box.hidden = !ready || !slug;
    help.hidden = !ready || !!slug;
    if (!ready || !slug) return;
    var turn = ++asked, city = cities[slug];
    (file[slug] = file[slug] || fetch(conf.root + "/" + slug + "/star-days.json").then(function (r) { if (!r.ok) throw r.status; return r.json(); })).then(function (data) {
      if (turn !== asked) return;
      var now = today(city[1]), found = conf.cals.map(function (c) { return [c, next(data, c, now)]; }).filter(function (f) { return f[1]; });
      var place = city[0].split(" (")[0], name = star.options[star.selectedIndex].text;
      box.innerHTML = "";
      box.appendChild(el("h2", "", "Next star birthday in " + place));
      if (!found.length) { box.appendChild(el("p", "", "We don’t have that date yet. Dates run to mid-January " + (conf.year + 1) + ".")); return; }
      var same = found.length < 2 || iso(found[0][1].on) === iso(found[1][1].on) && detail(found[0][1]) === detail(found[1][1]);
      (same ? found.slice(0, 1) : found).forEach(function (f) {
        if (!same) box.appendChild(el("h3", "", NAMES[f[0]]));
        box.appendChild(el("p", "sb-date", say(f[1].on, true)));
        var more = detail(f[1], f[0]);
        if (more) box.appendChild(el("p", "", more));
      });
      var dates = same ? say(found[0][1].on, true) : found.map(function (f) { return say(f[1].on, true) + " (" + NAMES[f[0]] + ")"; }).join(", ");
      var wa = el("a", "btn btn--wa", "Send on WhatsApp");
      wa.href = "https://wa.me/?text=" + encodeURIComponent("Star birthday for " + name + " in " + place + ": " + dates + ".\n\nFind yours: " + conf.url + "?utm_source=whatsapp&utm_medium=share");
      wa.target = "_blank"; wa.rel = "noopener";
      var share = el("p", "share"); share.appendChild(wa); box.appendChild(share);
      if (!counted && window.gtag) { counted = true; gtag("event", "star_birthday", { city: slug }); } // never the star or the month
    }, function () { delete file[slug]; if (turn === asked) { box.innerHTML = ""; box.appendChild(el("p", "", "The dates did not load. Check your connection and choose again.")); } });
  }

  // from the birth chart page, which leaves the star and the Sun's sign in this tab only
  try {
    var from = JSON.parse(sessionStorage.getItem("panchang-star"));
    sessionStorage.removeItem("panchang-star");
    if (from) { star.value = from.star; month.value = from.month; }
  } catch (e) {}
  star.onchange = month.onchange = show;
  PANCHANG.follow(cities, 1, function (r) {
    slug = $("citypick").value;
    [].forEach.call(document.querySelectorAll("[data-city-name]"), function (e) { e.textContent = r[0].split(" (")[0]; });
    $("sb-temples").hidden = conf.temples.indexOf(slug) < 0;
    show();
  });
  show();
};
