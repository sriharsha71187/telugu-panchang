var PANCHANG = (function () {
  function todayIn(tz) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
  }
  function longDate(iso) {
    return new Date(iso + "T12:00:00").toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  }
  function shortDate(iso) {
    return new Date(iso + "T12:00:00").toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
  }
  function until(items) {
    return items.map(function (x) {
      return '<div>' + x.en + ' <span class="te" lang="te">' + (x.te || "") + '</span><span class="until">until <span class="num">' + x.end + '</span></span></div>';
    }).join("");
  }
  function row(label, te, value, isNum) {
    return '<tr><th>' + label + (te ? ' <span class="te" lang="te">' + te + '</span>' : '') + '</th><td' + (isNum ? ' class="num"' : '') + '>' + value + '</td></tr>';
  }
  function sheet(d) {
    var ev = d.events.length ? '<div class="events">' + d.events.map(function (e) {
      return '<span class="event' + (e.kind === "ekadashi" ? ' event--ekadashi' : '') + '">' + e.en + '</span>';
    }).join("") + '</div>' : "";
    return '<div class="sheet-head"><h2>' + longDate(d.date) + '</h2><span class="place"><span class="te" lang="te">' + d.vara.te + '</span></span></div>' +
      '<p class="meta gap-xs">' + d.month.en + ' masam <span class="te" lang="te">' + d.month.te + '</span>' + (d.month.adhika ? ' (Adhika)' : '') + ', ' + d.paksha + ' paksha</p>' + ev +
      '<table class="day-table"><tbody>' +
      row("Tithi", "తిథి", until(d.tithi)) +
      row("Nakshatra", "నక్షత్రం", until(d.nakshatra)) +
      row("Yoga", "యోగం", until([d.yoga])) +
      row("Karana", "కరణం", until([d.karana])) +
      row("Sunrise", "సూర్యోదయం", d.sunrise, true) +
      row("Sunset", "సూర్యాస్తమయం", d.sunset, true) +
      row("Rahu kalam", "రాహుకాలం", d.rahu, true) +
      row("Yamagandam", "యమగండం", d.yamagandam, true) +
      row("Gulika", "గుళిక", d.gulika, true) +
      (d.abhijit ? row("Abhijit muhurtam", "అభిజిత్", d.abhijit, true) : "") +
      '</tbody></table>';
  }
  function load(base, slug, cb) {
    fetch(base + "/" + slug + "/data.json").then(function (r) { return r.json(); }).then(cb);
  }
  function indexOf(data, iso) {
    for (var k = 0; k < data.length; k++) if (data[k].date === iso) return k;
    return 0;
  }
  return {
    city: function (base, slug, tz, name) {
      try { localStorage.setItem("panchang-city", JSON.stringify({ slug: slug, tz: tz, name: name })); } catch (e) {}
      load(base, slug, function (data) {
        var today = indexOf(data, todayIn(tz)), i = today;
        var box = document.getElementById("today");
        function show() { box.innerHTML = sheet(data[i]); }
        show();
        document.getElementById("prev").onclick = function () { if (i > 0) { i--; show(); } };
        document.getElementById("next").onclick = function () { if (i < data.length - 1) { i++; show(); } };
        document.getElementById("now").onclick = function () { i = today; show(); };
      });
    },
    home: function (base) {
      var saved = null;
      try { saved = JSON.parse(localStorage.getItem("panchang-city")); } catch (e) {}
      saved = saved || { slug: "dallas-tx", tz: "America/Chicago", name: "Dallas" };
      load(base, saved.slug, function (data) {
        var i = indexOf(data, todayIn(saved.tz));
        var rows = data.slice(i, i + 7).map(function (d, k) {
          return '<tr' + (k === 0 ? ' class="is-today"' : '') + '><td>' + shortDate(d.date) + '</td><td>' + d.tithi[0].en + '<span class="sub">' + d.paksha + '</span></td><td class="hide-s">' + d.nakshatra[0].en + '</td><td class="num">' + d.sunrise + '</td><td class="num">' + d.rahu.split(" to ")[0] + '</td></tr>';
        }).join("");
        document.getElementById("week-body").innerHTML = rows;
        document.getElementById("week-place").textContent = saved.name;
        var link = document.getElementById("week-link");
        link.href = base + "/" + saved.slug + "/";
        link.textContent = "Full panchang for " + saved.name;
      });
    }
  };
})();
