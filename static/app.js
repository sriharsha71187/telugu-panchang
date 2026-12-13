var PANCHANG = (function () {
  var PK = { Shukla: "శుక్ల పక్షం", Krishna: "కృష్ణ పక్షం" };
  function todayIn(tz) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
  }
  function dt(iso) { return new Date(iso + "T12:00:00"); }
  function masam(te) { return (te.slice(-1) === "ం" ? te.slice(0, -1) : te) + " మాసం"; }
  function band(d) {
    return [["rahu", "రాహుకాలం"], ["yamagandam", "యమగండం"], ["gulika", "గుళిక"]].map(function (p) {
      var r = d[p[0]].split(" to ");
      return '<div><span lang="te">' + p[1] + '</span><b class="num">' + r[0] + '</b><i>to ' + r[1] + '</i></div>';
    }).join("");
  }
  function tn(label, x) {
    return '<div><span class="k" lang="te">' + label + '</span><b lang="te">' + x.te + '</b><span class="en">' + x.en + '</span><span class="till">till ' + x.end + '</span></div>';
  }
  function leaf(d, full) {
    var ev = d.events.length ? '<div class="leaf-events">' + d.events.map(function (e) {
      return '<span class="chip chip--' + e.kind + '">' + e.te + '</span>';
    }).join("") + '</div>' : "";
    var more = full ? '<dl class="leaf-more"><dt>Yoga</dt><dd>' + d.yoga.en + ', till ' + d.yoga.end + '</dd><dt>Karana</dt><dd>' + d.karana.en + ', till ' + d.karana.end + '</dd>' +
      (d.abhijit ? '<dt>Abhijit muhurtam</dt><dd class="num">' + d.abhijit + '</dd>' : '') +
      (d.tithi.length > 1 ? '<dt>Next tithi</dt><dd>' + d.tithi[1].en + ', till ' + d.tithi[1].end + '</dd>' : '') + '</dl>' : '';
    return '<div class="leaf-top"><span>' + dt(d.date).toLocaleDateString("en-US", { month: "long", year: "numeric" }) + '</span><span lang="te">' + masam(d.month.te) + (d.month.adhika ? ' (అధిక)' : '') + '</span></div>' +
      '<div class="leaf-day num">' + dt(d.date).getDate() + '</div>' +
      '<div class="leaf-vara" lang="te">' + d.vara.te + '<small>' + d.vara.en + ', ' + PK[d.paksha] + '</small></div>' + ev +
      '<div class="leaf-tn">' + tn("తిథి", d.tithi[0]) + tn("నక్షత్రం", d.nakshatra[0]) + '</div>' +
      '<div class="leaf-sun"><span><span lang="te">సూర్యోదయం</span> <b class="num">' + d.sunrise + '</b></span><span><span lang="te">సూర్యాస్తమయం</span> <b class="num">' + d.sunset + '</b></span></div>' +
      '<div class="leaf-band">' + band(d) + '</div>' + more;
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
        var prev = document.getElementById("prev"), next = document.getElementById("next"), now = document.getElementById("now");
        function show() {
          box.innerHTML = leaf(data[i], true);
          prev.disabled = i === 0; next.disabled = i === data.length - 1; now.disabled = i === today;
        }
        show();
        prev.onclick = function () { if (i > 0) { i--; show(); } };
        next.onclick = function () { if (i < data.length - 1) { i++; show(); } };
        now.onclick = function () { i = today; show(); };
      });
    },
    home: function (base) {
      var saved = null;
      try { saved = JSON.parse(localStorage.getItem("panchang-city")); } catch (e) {}
      if (!saved) return;
      load(base, saved.slug, function (data) {
        var d = data[indexOf(data, todayIn(saved.tz))];
        var box = document.getElementById("today"), nav = box.querySelector(".leaf-nav");
        box.innerHTML = leaf(d, false);
        box.appendChild(nav);
        document.getElementById("leaf-city").textContent = saved.name;
        document.getElementById("leaf-city-2").textContent = saved.name;
        document.getElementById("leaf-link").href = base + "/" + saved.slug + "/";
      });
    }
  };
})();
