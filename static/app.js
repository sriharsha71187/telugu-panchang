var PANCHANG = (function () {
  function todayIn(tz) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
  }
  function row(label, te, value) {
    return '<tr><th>' + label + ' <span lang="te">' + te + '</span></th><td>' + value + '</td></tr>';
  }
  function list(items) {
    return items.map(function (x) { return x.en + ' <span lang="te">' + (x.te || '') + '</span> <small>until ' + x.end + '</small>'; }).join('<br>');
  }
  function card(d, cityName) {
    var dt = new Date(d.date + "T12:00:00");
    var title = dt.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
    var ev = d.events.length ? '<p class="evline">' + d.events.map(function (e) { return '<span class="ev ev-' + e.kind + '">' + e.en + '</span>'; }).join(' ') + '</p>' : '';
    return '<h2>' + title + (cityName ? ' · ' + cityName : '') + '</h2>' + ev +
      '<p class="meta">' + d.month.en + ' masam <span lang="te">' + d.month.te + '</span>' + (d.month.adhika ? ' (Adhika)' : '') +
      ', ' + d.paksha + ' paksha · ' + d.vara.en + ' <span lang="te">' + d.vara.te + '</span></p>' +
      '<table class="pt">' +
      row('Tithi', 'తిథి', list(d.tithi)) +
      row('Nakshatra', 'నక్షత్రం', list(d.nakshatra)) +
      row('Yoga', 'యోగం', d.yoga.en + ' <small>until ' + d.yoga.end + '</small>') +
      row('Karana', 'కరణం', d.karana.en + ' <small>until ' + d.karana.end + '</small>') +
      row('Sunrise', 'సూర్యోదయం', d.sunrise) + row('Sunset', 'సూర్యాస్తమయం', d.sunset) +
      row('Rahu kalam', 'రాహుకాలం', d.rahu) + row('Yamagandam', 'యమగండం', d.yamagandam) +
      row('Gulika', 'గుళిక', d.gulika) +
      (d.abhijit ? row('Abhijit muhurtam', 'అభిజిత్', d.abhijit) : '') +
      '</table>';
  }
  function load(base, slug, cb) {
    fetch(base + "/" + slug + "/data.json").then(function (r) { return r.json(); }).then(cb);
  }
  return {
    city: function (base, slug, tz, name) {
      try { localStorage.setItem("panchang-city", JSON.stringify({ slug: slug, tz: tz, name: name })); } catch (e) {}
      load(base, slug, function (data) {
        var t = todayIn(tz), i = 0;
        for (var k = 0; k < data.length; k++) if (data[k].date === t) { i = k; break; }
        var box = document.getElementById("today");
        function show() { box.innerHTML = card(data[i]); }
        show();
        document.getElementById("prev").onclick = function () { if (i > 0) { i--; show(); } };
        document.getElementById("next").onclick = function () { if (i < data.length - 1) { i++; show(); } };
      });
    },
    home: function (base) {
      var saved = null;
      try { saved = JSON.parse(localStorage.getItem("panchang-city")); } catch (e) {}
      if (!saved) return;
      load(base, saved.slug, function (data) {
        var t = todayIn(saved.tz);
        var d = data.filter(function (x) { return x.date === t; })[0];
        if (!d) return;
        var box = document.getElementById("today-home");
        box.innerHTML = card(d, saved.name) + '<p><a href="' + base + '/' + saved.slug + '/">More for ' + saved.name + ' ›</a></p>';
        box.hidden = false;
      });
    }
  };
})();
