var PANCHANG = (function () {
  // labels for the page's language (engine/lang.py client_labels), Telugu when absent
  var L = window.PANCHANG_L || { code: "te", en: "Telugu", font: "Anek Telugu", masam: " మాసం", strip: "ం", adhika: "అధిక",
    pk: { Shukla: "శుక్ల పక్షం", Krishna: "కృష్ణ పక్షం" },
    labels: { tithi: "తిథి", nakshatra: "నక్షత్రం", sunrise: "సూర్యోదయం", sunset: "సూర్యాస్తమయం", rahu: "రాహుకాలం", yama: "యమగండం", gulika: "గుళిక" } };
  var PK = L.pk, T = L.labels, LC = L.code, ROOT = window.PANCHANG_ROOT || "";
  function todayIn(tz) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
  }
  function dt(iso) { return new Date(iso + "T12:00:00"); }
  // Choghadiya or Gowri Panchangam (engine/muhurta.py): 8 day and 8 night parts named by weekday
  var MU = L.mu;
  function dayIn(tz, t) {
    return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(t);
  }
  function hm(sec, tz, ref) {
    var t = new Date(Math.floor((sec + 30) / 60) * 60000);
    var s = new Intl.DateTimeFormat("en-US", { timeZone: tz, hour: "numeric", minute: "2-digit" }).format(t).replace(/\s/g, " ");
    return dayIn(tz, t) === ref ? s : s + " " + t.toLocaleDateString("en-US", { timeZone: tz, month: "short", day: "numeric" });
  }
  function muPeriods(d, tz) {
    var seq = MU.seq[d.weekday], out = [];
    for (var k = 0; k < 16; k++) {
      var a = d.sm[k < 8 ? 0 : 1], b = d.sm[k < 8 ? 1 : 2], part = (b - a) / 8, s = a + (k % 8) * part, n = seq[k];
      var vela = MU.kind !== "chog" ? "" : k < 8 && MU.vv[d.weekday] === k + 1 ? "Vaar Vela" : k < 8 && n === 4 ? "Kaal Vela" : k >= 8 && n === 2 ? "Kaal Ratri" : "";
      out.push({ n: n, s: s, e: s + part, start: hm(s, tz, d.date), end: hm(s + part, tz, d.date), night: k >= 8, vela: vela, q: MU.q[n] });
    }
    out.nextDay = new Date(d.sm[2] * 1000).toLocaleDateString("en-US", { timeZone: tz, month: "short", day: "numeric" });
    return out;
  }
  // English pages hold the same name in both slots: show the second only when it differs
  function oth(en, te) { return en === te ? "" : en; }
  function short(t) { return t.split(" ").slice(0, 2).join(" "); }
  function muTable(ps, cur) {
    return [false, true].map(function (night) {
      return '<h3 class="mu-h">' + (night ? "Night, sunset to sunrise on " + ps.nextDay : "Day, sunrise to sunset") + '</h3><ul class="mu-list">' +
        ps.filter(function (p) { return p.night === night; }).map(function (p) {
          return '<li class="mu-' + p.q + (p === cur ? " mu-current" : "") + '"><span class="mu-n"><b lang="' + LC + '">' + MU.te[p.n] + "</b><span>" + (oth(MU.en[p.n], MU.te[p.n]) ? MU.en[p.n] + " · " : "") + MU.meaning[p.n] +
            (p.vela ? " · " + p.vela : "") + (p === cur ? " · now" : "") + '</span></span><span class="mu-t num">' + short(p.start) + " to " + short(p.end) + "</span></li>";
        }).join("") + "</ul>";
    }).join("");
  }
  // the period running now, from the panchang day that holds this moment (before sunrise it is yesterday's night)
  function muNow(data, today, tz) {
    var now = Date.now() / 1000;
    for (var k = Math.max(0, today - 1); k <= today && k < data.length; k++) {
      if (!data[k].sm) continue;
      var ps = muPeriods(data[k], tz);
      for (var j = 0; j < 16; j++) if (now >= ps[j].s && now < ps[j].e) return { ps: ps, p: ps[j], next: ps[j + 1], k: k };
    }
    return null;
  }
  function muLine(m) {
    var p = m.p, good = p.q !== "bad";
    return (good ? "Right now: " : "Right now, avoid: ") + '<b lang="' + LC + '">' + MU.te[p.n] + "</b> (" + (oth(MU.en[p.n], MU.te[p.n]) ? MU.en[p.n] + ", " : "") + MU.meaning[p.n].toLowerCase() + ") till " + p.end +
      (m.next ? ". Then " + MU.en[m.next.n] + (m.next.q === "bad" ? " (avoid)" : "") + "." : ".");
  }
  function masam(te) { return (L.strip && te.slice(-L.strip.length) === L.strip ? te.slice(0, -L.strip.length) : te) + L.masam; }
  function band(d) {
    return [["rahu", T.rahu], ["yamagandam", T.yama], ["gulika", T.gulika]].map(function (p) {
      var r = d[p[0]].split(" to ");
      return '<div><span lang="' + LC + '">' + p[1] + '</span><b class="num">' + r[0] + '</b><i>to ' + r[1] + '</i></div>';
    }).join("");
  }
  function tn(label, x) {
    return '<div><span class="k" lang="' + LC + '">' + label + '</span><b lang="' + LC + '">' + x.te + '</b><span class="en">' + oth(x.en, x.te) + '</span><span class="till">till ' + x.end + '</span></div>';
  }
  // Amrita Kalam, Durmuhurtham and Varjyam, and the lagnam table (engine/daily.py). data.json saved by a browser
  // before these existed lacks them, so each part checks first.
  function named(k) { return L.daily_en[k] + (L.daily[k] === L.daily_en[k] ? "" : ' <span lang="' + LC + '">' + L.daily[k] + "</span>"); }
  function dailyRows(d) {
    return ["amrita", "durmuhurtam", "varjyam"].map(function (k) {
      return d[k] ? "<dt>" + named(k) + '</dt><dd class="num">' + (d[k].join("<br>") || "None this day") + "</dd>" : "";
    }).join("");
  }
  function lagnas(d) {
    var out = [], t = d.lg[1];
    for (var k = 2; k < d.lg.length; k++) { out.push({ n: (d.lg[0] + k - 2) % 12, s: t * 60, e: (t + d.lg[k]) * 60 }); t += d.lg[k]; }
    return out;
  }
  // the lagnam rising now, from today's table or, before sunrise, yesterday's
  function lagnaNow(data, today) {
    var now = Date.now() / 1000;
    for (var k = today; k >= 0 && k >= today - 1; k--) {
      if (!data[k].lg) continue;
      var hit = lagnas(data[k]).filter(function (r) { return now >= r.s && now < r.e; })[0];
      if (hit) return hit;
    }
    return null;
  }
  function lagnaBox(d, tz, now, open) {
    if (!d.lg) return "";
    return '<details class="leaf-lagna" data-ev="lagnam_open"' + (open ? " open" : "") + "><summary>" + named("lagnam") + " through the day" +
      (now ? '<small>Now <b lang="' + LC + '">' + L.rashi[now.n] + "</b> till " + hm(now.e, tz, d.date) + "</small>" : "") + "</summary>" + lagnaRows(d, tz, now) + "</details>";
  }
  // "9:26 AM to 10:06 AM" as minutes from midnight of the panchang day (engine/daily.py clock_span)
  function clockSpan(text) {
    function min(t) { var p = t.split(" "), h = p[0].split(":"); return h[0] % 12 * 60 + +h[1] + (p[1] === "PM" ? 720 : 0); }
    var ab = text.split(" to "), s = min(ab[0]), e = min(ab[1]);
    if (ab[1].split(" ").length > 2) { e += 1440; if (ab[0].split(" ").length > 2 || s < e - 1440) s += 1440; }
    return [s, e];
  }
  function dayPeriods(d) {
    var out = [];
    L.periods.forEach(function (p, n) {
      [].concat(d[p[0]] || []).forEach(function (t) { var x = clockSpan(t); out.push({ n: n, text: t, s: x[0], e: x[1], q: p[1], en: p[2], te: p[3] }); });
    });
    return out.sort(function (a, b) { return a.s - b.s || a.n - b.n; });
  }
  function solid(t) { return t.replace(/ (?=[AP]M|\d+$)/g, "\u00a0"); } // no line break inside "10:06 AM" or "Dec 23"
  function wallMinutes(tz) {
    var p = new Intl.DateTimeFormat("en-GB", { timeZone: tz, hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(new Date()).split(":");
    return +p[0] * 60 + +p[1];
  }
  function periodRows(d, min) {
    return '<ul class="mu-list">' + dayPeriods(d).map(function (p) {
      var cur = min !== null && min >= p.s && min < p.e;
      return '<li class="mu-' + p.q + (cur ? " mu-current" : "") + '"><span class="mu-n"><b lang="' + LC + '">' + p.te + "</b><span>" + [oth(p.en, p.te), cur ? "now" : ""].filter(Boolean).join(" · ") +
        '</span></span><span class="mu-t num">' + p.text + "</span></li>";
    }).join("") + "</ul>";
  }
  // what is running now (before sunrise, yesterday's late periods too), or the next time to avoid
  function periodNow(data, today, min) {
    var all = dayPeriods(data[today]);
    if (today > 0) all = all.concat(dayPeriods(data[today - 1]).map(function (p) { p.s -= 1440; p.e -= 1440; return p; }));
    function name(p) { return '<b lang="' + LC + '">' + p.te + "</b>" + (oth(p.en, p.te) ? " (" + p.en + ")" : ""); }
    function end(p) { return p.text.split(" to ")[1].split(" ").slice(0, 2).join(" "); }
    function line(q) { return all.filter(function (p) { return p.q === q && min >= p.s && min < p.e; }).map(function (p) { return name(p) + " till " + end(p); }).join(", "); }
    var bad = line("bad"), good = line("good");
    if (bad) return "Right now, avoid: " + bad + ".";
    var next = all.filter(function (p) { return p.q === "bad" && p.s > min; }).sort(function (a, b) { return a.s - b.s; })[0];
    return (good ? "Right now: " + good + "." : "Nothing to avoid right now.") + (next ? " Next to avoid: " + name(next) + " from " + short(next.text) + "." : "");
  }
  function lagnaRows(d, tz, now) {
    return '<ul class="mu-list">' + lagnas(d).map(function (r) {
      var cur = now && now.s === r.s;
      return "<li" + (cur ? ' class="mu-current"' : "") + '><span class="mu-n"><b lang="' + LC + '">' + L.rashi[r.n] + "</b><span>" +
        (oth(L.rashi_en[r.n], L.rashi[r.n]) ? L.rashi_en[r.n] + " · " : "") + L.rashi_west[r.n] + (cur ? " · now" : "") +
        '</span></span><span class="mu-t num">' + short(hm(r.s, tz, d.date)) + " to " + hm(r.e, tz, d.date) + "</span></li>";
    }).join("") + "</ul>";
  }
  function leaf(d, full, lagna) {
    var ev = d.events.length ? '<div class="leaf-events">' + d.events.map(function (e) {
      return '<span class="chip chip--' + e.kind + '">' + e.te + '</span>';
    }).join("") + '</div>' : "";
    var more = full ? '<dl class="leaf-more"><dt>Yoga</dt><dd>' + d.yoga.en + ', till ' + d.yoga.end + '</dd><dt>Karana</dt><dd>' + d.karana.en + ', till ' + d.karana.end + '</dd>' +
      (d.abhijit ? '<dt>Abhijit muhurtam</dt><dd class="num">' + d.abhijit + '</dd>' : '') +
      dailyRows(d) +
      (d.tithi.length > 1 ? '<dt>Next tithi</dt><dd>' + d.tithi[1].en + ', till ' + d.tithi[1].end + '</dd>' : '') + '</dl>' + (lagna || '') : '';
    return '<div class="leaf-top"><span>' + dt(d.date).toLocaleDateString("en-US", { month: "long", year: "numeric" }) + '</span><span lang="' + LC + '">' + masam(d.month.te) + (d.month.adhika ? ' (' + L.adhika + ')' : '') + '</span></div>' +
      '<div class="leaf-day num">' + dt(d.date).getDate() + '</div>' +
      '<div class="leaf-vara" lang="' + LC + '">' + d.vara.te + '<small>' + d.vara.en + ', ' + PK[d.paksha] + '</small></div>' + ev +
      '<div class="leaf-tn">' + tn(T.tithi, d.tithi[0]) + tn(T.nakshatra, d.nakshatra[0]) + '</div>' +
      '<div class="leaf-sun"><span><span lang="' + LC + '">' + T.sunrise + '</span> <b class="num">' + d.sunrise + '</b></span><span><span lang="' + LC + '">' + T.sunset + '</span> <b class="num">' + d.sunset + '</b></span></div>' +
      '<div class="leaf-band">' + band(d) + '</div>' + more;
  }

  var WA_ICON = '<svg class="wa-icon" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>';
  var WD = { month: "short", day: "numeric", weekday: "short" };
  function pretty(iso) { return dt(iso).toLocaleDateString("en-US", WD); }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  // the next festival and Ekadashi on or after day i
  function nextOf(data, i, kind) {
    for (var k = i; k < data.length; k++) for (var j = 0; j < data[k].events.length; j++) {
      var e = data[k].events[j];
      if (e.kind === kind) return { e: e, date: data[k].date, days: k - i };
    }
    return null;
  }
  function when(n) { return n === 0 ? "<b>Today</b>" : n === 1 ? "<b>1</b>day" : '<b class="num">' + n + "</b>days"; }
  function parana(pa) { return solid(pa[0]) + " to " + solid(pa[1]); } // the time to break an Ekadashi fast
  function inDays(n) { return n === 0 ? "today" : n === 1 ? "tomorrow" : "in " + n + " days"; }
  function shareText(c, d, fest) {
    var t = d.tithi[0], lines = [
      L.en + " panchangam for " + c.name + ", " + pretty(d.date),
      "Tithi: " + t.en + (oth(t.te, t.en) ? " (" + t.te + ")" : "") + " till " + t.end,
      "Nakshatra: " + d.nakshatra[0].en + " till " + d.nakshatra[0].end,
      "Rahu kalam: " + d.rahu,
      "Sunrise " + d.sunrise + ", sunset " + d.sunset];
    if (fest) lines.push("Next festival: " + fest.e.en + " " + inDays(fest.days));
    return lines.join("\n");
  }
  // c = { base, year, slug, name, url }; i = the day on the leaf; today = the visitor's today
  // c.home: the home page shows the festival above the leaf (nextFestival()), so it is left out here
  function extras(c, data, i, today) {
    var fest = nextOf(data, today, "festival"), ek = nextOf(data, today, "ekadashi"), html = '<div class="leaf-ahead">';
    // the day after an Ekadashi: when to break yesterday's fast comes before the next one
    var fast = today > 0 && data[today - 1].events.filter(function (e) { return e.pa; })[0];
    if (fast) ek = { e: fast, date: data[today].date, days: 0, over: true };
    [["festival", fest, "Next festival"], ["ekadashi", ek, "Next Ekadashi"]].forEach(function (p) {
      var x = p[1];
      if (!x || (c.home && p[0] === "festival")) return;
      var href = p[0] === "ekadashi" ? c.base + "/" + c.slug + "/ekadashi-" + c.year + ".html"
        : x.e.page ? c.base + "/festivals/" + x.e.page + ".html" : c.base + "/#festivals";
      html += '<a class="ahead ahead--' + p[0] + '" href="' + href + '" data-ev="countdown_click" data-kind="' + p[0] + '">' +
        '<span class="ahead-n">' + when(x.days) + '</span><span class="ahead-t"><small>' + (x.over ? "After " + x.e.en : p[2]) + '</small>' +
        (p[0] === "festival" ? '<b lang="' + LC + '">' + x.e.te + '</b><span>' + (oth(x.e.en, x.e.te) ? x.e.en + ", " : "") + pretty(x.date) + '</span>'
          : x.over ? "<b>Break the fast</b><span>" + parana(x.e.pa) + (x.e.pa[2] ? ". If you can’t wait, from " + solid(x.e.pa[2]) : x.e.pa[3] ? ". If you miss it, after " + solid(x.e.pa[3]) : "") + "</span>"
          : "<b>" + x.e.en + "</b><span>" + pretty(x.date) + (x.e.pa ? "<br>Break the fast next day, " + parana(x.e.pa) + (x.e.pa[3] ? ", or after " + solid(x.e.pa[3]) : "") : "") + "</span>") + "</span></a>";
    });
    html += "</div>";
    var t = data[i + 1];
    if (t) html += '<p class="leaf-tomorrow"><b>' + (i === today ? "Tomorrow, " : "Next day, ") + pretty(t.date) + ':</b> <span lang="' + LC + '">' +
      t.tithi[0].te + "</span>" + (oth(t.tithi[0].en, t.tithi[0].te) ? " (" + t.tithi[0].en + ")" : "") + " till " + t.tithi[0].end + ". Rahu kalam " + t.rahu + ".</p>";
    if (MU) {
      var m = i === today ? muNow(data, today, c.tz) : null;
      html += '<p class="leaf-mu">' + (m ? MU.name + " now: <b>" + MU.en[m.p.n] + "</b> (" + MU.meaning[m.p.n].toLowerCase() + (m.p.q === "bad" ? ", avoid" : "") + ") till " + m.p.end + ". " : "") +
        '<a href="' + c.base + "/" + c.slug + "/" + MU.page + '" data-ev="muhurta_click" data-kind="' + MU.kind + '">' + (m ? "Full table" : MU.name + " for today and tomorrow") + "</a></p>";
    }
    var text = shareText(c, data[i], fest);
    html += '<div class="leaf-share"><a class="btn btn--wa" href="https://wa.me/?text=' + encodeURIComponent(text + "\n" + c.url + "?utm_source=whatsapp&utm_medium=share") +
      '" target="_blank" rel="noopener" data-ev="share_whatsapp">' + WA_ICON + '<span>Share on WhatsApp</span></a>' +
      '<button type="button" class="btn btn--quiet share-more" data-share-url="' + esc(c.url) + '" data-share-text="' + esc(text) +
      '" data-ev="share_link" data-kind="leaf"><span class="share-sheet"><span class="sr-only">Share in </span>Other apps</span><span class="share-copy">Copy link</span></button>' +
      '<button type="button" class="btn btn--quiet" data-share-img data-ev="share_image">Save as picture</button>' +
      '<a class="btn btn--quiet leaf-remind" href="' + c.base + "/" + c.slug + '/#remind" data-ev="remind_click">Ekadashi reminders on your phone</a></div>';
    return html;
  }

  // A 1080 x 1350 picture of the day's leaf, for WhatsApp status or family groups.
  function picture(c, d, fest) {
    var W = 1080, H = 1350, cv = document.createElement("canvas"), g = cv.getContext("2d");
    cv.width = W; cv.height = H;
    var css = getComputedStyle(document.documentElement);
    function v(n) { return css.getPropertyValue(n).trim(); }
    var TE = '"' + L.font + '", sans-serif', NUM = 'Fraunces, Georgia, serif';
    g.fillStyle = v("--turmeric"); g.fillRect(0, 0, W, H);
    var x0 = 60, y0 = 60, w = W - 120, h = H - 170;
    g.fillStyle = v("--leaf"); g.fillRect(x0, y0, w, h);
    for (var sx = x0; sx < x0 + w; sx += 12) { g.fillStyle = v("--red"); g.fillRect(sx, y0, 10, 22); g.fillStyle = v("--red-2"); g.fillRect(sx + 10, y0, 2, 22); }
    g.textBaseline = "alphabetic"; g.fillStyle = v("--red");
    g.font = "700 34px " + TE; g.textAlign = "left";
    g.fillText(dt(d.date).toLocaleDateString("en-US", { month: "long", year: "numeric" }), x0 + 40, y0 + 80);
    g.textAlign = "right"; g.fillText(masam(d.month.te), x0 + w - 40, y0 + 80);
    g.textAlign = "center"; g.font = "800 280px " + NUM; g.fillText(String(dt(d.date).getDate()), W / 2, y0 + 360);
    g.fillStyle = v("--ink"); g.font = "700 64px " + TE; g.fillText(d.vara.te, W / 2, y0 + 445);
    g.fillStyle = v("--muted"); g.font = "500 32px " + TE; g.fillText(d.vara.en + ", " + PK[d.paksha], W / 2, y0 + 492);
    g.strokeStyle = v("--rule"); g.lineWidth = 3; g.setLineDash([12, 10]);
    g.beginPath(); g.moveTo(x0 + 40, y0 + 535); g.lineTo(x0 + w - 40, y0 + 535); g.stroke(); g.setLineDash([]);
    [[T.tithi, d.tithi[0]], [T.nakshatra, d.nakshatra[0]]].forEach(function (p, k) {
      var cx = x0 + w / 4 + k * w / 2;
      g.fillStyle = v("--muted"); g.font = "500 30px " + TE; g.fillText(p[0], cx, y0 + 590);
      g.fillStyle = v("--ink"); g.font = "700 54px " + TE; g.fillText(p[1].te, cx, y0 + 652);
      g.fillStyle = v("--muted"); g.font = "500 30px " + TE; g.fillText(oth(p[1].en, p[1].te), cx, y0 + 697); g.fillText("till " + p[1].end, cx, y0 + 737);
    });
    g.fillStyle = v("--ink"); g.font = "600 34px " + TE;
    g.fillText(T.sunrise + " " + d.sunrise + "     " + T.sunset + " " + d.sunset, W / 2, y0 + 805);
    var by = y0 + 840, bh = 170;
    g.fillStyle = v("--ink"); g.fillRect(x0, by, w, bh);
    [[T.rahu, d.rahu], [T.yama, d.yamagandam], [T.gulika, d.gulika]].forEach(function (p, k) {
      var cx = x0 + w / 6 + k * w / 3, r = p[1].split(" to ");
      g.fillStyle = v("--on-ink-muted"); g.font = "500 30px " + TE; g.fillText(p[0], cx, by + 50);
      g.fillStyle = v("--leaf"); g.font = "700 40px " + TE; g.fillText(r[0], cx, by + 102);
      g.fillStyle = v("--on-ink-muted"); g.font = "500 28px " + TE; g.fillText("to " + r[1], cx, by + 145);
    });
    if (fest) {
      g.fillStyle = v("--red"); g.font = "700 40px " + TE;
      g.fillText(fest.e.te + "  " + inDays(fest.days), W / 2, by + bh + 80);
      g.fillStyle = v("--muted"); g.font = "500 30px " + TE; g.fillText((oth(fest.e.en, fest.e.te) ? fest.e.en + ", " : "") + pretty(fest.date), W / 2, by + bh + 125);
    }
    g.fillStyle = v("--ink"); g.font = "700 36px " + TE; g.fillText(c.name + "   ·   " + c.url.replace(/^https?:\/\//, "").replace(/\/$/, ""), W / 2, H - 48);
    return cv;
  }
  function savePicture(c, d, fest) {
    var fonts = document.fonts ? Promise.all([document.fonts.load('800 100px Fraunces', "0123456789"), document.fonts.load('700 40px "' + L.font + '"', T.tithi)]) : Promise.resolve();
    return fonts.catch(function () {}).then(function () {
      picture(c, d, fest).toBlob(function (blob) {
        var name = "panchangam-" + c.slug + "-" + d.date + ".png";
        var file = window.File ? new File([blob], name, { type: "image/png" }) : null;
        if (file && navigator.canShare && navigator.canShare({ files: [file] })) {
          navigator.share({ files: [file], text: L.en + " panchangam for " + c.name + ", " + pretty(d.date) }).catch(function () {});
        } else {
          var a = document.createElement("a");
          a.href = URL.createObjectURL(blob); a.download = name;
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
        }
      }, "image/png");
    });
  }
  // wires the extras block for the leaf's current day
  function renderExtras(c, data, i, today) {
    var box = document.getElementById("extra");
    if (!box) return;
    box.innerHTML = extras(c, data, i, today);
    var b = box.querySelector("[data-share-img]");
    if (b) b.onclick = function () { savePicture(c, data[i], nextOf(data, today, "festival")); };
  }
  // The same festival's date in India. Same rule as india_line() in build.py.
  function indiaLine(e, iso, india) {
    var near = (india[e.en] || []).filter(function (x) { return Math.abs(dt(x) - dt(iso)) < 3.5 * 864e5; });
    return !near.length ? "" : near.indexOf(iso) >= 0 ? "Same date in India" : pretty(near[0]) + " in India";
  }
  // the card at the top of the home page (templates/home.html has the same markup)
  function nextFestival(c, data, today) {
    var x = nextOf(data, today, "festival");
    if (!x) return "";
    var d = dt(x.date), abroad = indiaLine(x.e, x.date, c.india);
    return '<a class="next-fest" href="' + (x.e.page ? c.base + "/festivals/" + x.e.page + ".html" : c.base + "/#festivals") +
      '" data-ev="countdown_click" data-kind="festival_top"><span class="d">' + d.toLocaleDateString("en-US", { month: "short" }) + '<b class="num">' + d.getDate() + '</b></span><span class="t"><small>' +
      (x.days === 0 ? "Festival today" : "Next festival, " + inDays(x.days)) + '</small><b lang="' + LC + '">' + x.e.te + "</b>" + (oth(x.e.en, x.e.te) ? "<span>" + x.e.en + "</span>" : "") +
      "<span><strong>" + pretty(x.date) + "</strong> in " + shortCity(c.name) + "." + (abroad ? " " + abroad + "." : "") + "</span></span></a>";
  }
  function shortCity(name) { return name.split(" (")[0]; }
  function card(e, iso, sub, href) {
    var d = dt(iso), inner = '<span class="d">' + d.toLocaleDateString("en-US", { month: "short" }) + '<b class="num">' + d.getDate() + '</b><small>' +
      d.toLocaleDateString("en-US", { weekday: "short" }) + "</small></span>" +
      (e.kind === "ekadashi" ? "<p><b>" + e.en + '</b><span><span lang="' + LC + '">' + e.te + "</span></span></p>" : '<p><b lang="' + LC + '">' + e.te + "</b>" + (sub ? "<span>" + sub + "</span>" : "") + "</p>");
    return href ? '<a href="' + href + '" class="card card--' + e.kind + '">' + inner + "</a>" : '<div class="card card--' + e.kind + '">' + inner + "</div>";
  }
  function cards(c, data, today) {
    var out = [];
    for (var k = today; k < data.length && out.length < 4; k++) data[k].events.forEach(function (e) {
      if (e.kind === "vrat" || out.length >= 4) return;
      var href = e.page ? c.base + "/festivals/" + e.page + ".html" : e.kind === "ekadashi" && data[k].date.slice(0, 4) == c.year ? c.base + "/" + c.slug + "/ekadashi-" + c.year + ".html" : "";
      out.push(card(e, data[k].date, [oth(e.en, e.te), e.kind === "festival" ? indiaLine(e, data[k].date, c.india) : ""].filter(Boolean).join(". "), href));
    });
    return out.join("");
  }
  // the year's festivals that have a page, on this city's dates
  function yearCards(c, data) {
    var seen = {}, out = "";
    data.forEach(function (d) {
      d.events.forEach(function (e) {
        if (!e.page || seen[e.page]) return;
        seen[e.page] = true;
        var abroad = indiaLine(e, d.date, c.india);
        out += card(e, d.date, [oth(e.en, e.te), /^Same/.test(abroad) ? "" : abroad].filter(Boolean).join(". "), c.base + "/festivals/" + e.page + ".html");
      });
    });
    return out;
  }
  // coming events at the city's temples, or the temples themselves (engine/temples.py home_data)
  function temples(t, today) {
    function link(url, text, ev) {
      return /^https?:/.test(url) ? '<a href="' + esc(url) + '" rel="nofollow noopener" target="_blank" data-ev="' + ev + '">' + esc(text) + "</a>" : "<b>" + esc(text) + "</b>";
    }
    var ev = t.ev.filter(function (e) { return e[1] >= today; }).slice(0, 4);
    return '<ul class="tev-list">' + (ev.length ? ev.map(function (e) {
      return '<li class="tev"><span class="tev-time">' + pretty(e[0] > today ? e[0] : today) + (e[2] ? "<small>" + e[2] + "</small>" : "") + '</span><span class="tev-what">' +
        link(e[4], e[3], "temple_event") + "<small>" + esc(e[5]) + "</small></span></li>";
    }) : t.t.map(function (p) {
      return '<li class="tev tev--place"><span class="tev-what">' + link(p[2], p[0], "temple_site") + "<small>" + esc(p[1]) + "</small></span></li>";
    })).join("") + "</ul>";
  }
  // Without a saved city: the time zone's main Telugu city, then the nearest one if the visitor shares their location.
  var TZ_CITY = { "America/Chicago": "dallas-tx", "America/Los_Angeles": "san-jose-ca", "America/New_York": "edison-nj",
    "America/Detroit": "detroit-mi", "America/Phoenix": "phoenix-az", "America/Toronto": "toronto-on", "America/Vancouver": "vancouver-bc",
    "America/Indiana/Indianapolis": "columbus-oh", "America/Kentucky/Louisville": "columbus-oh", "America/Denver": "phoenix-az",
    "America/Edmonton": "calgary-ab", "America/Winnipeg": "winnipeg-mb", "America/Montreal": "montreal-qc", "America/Halifax": "boston-ma",
    "America/Regina": "winnipeg-mb", "Europe/London": "london-uk", "Europe/Dublin": "dublin-ie",
    "Europe/Berlin": "frankfurt-de", "Europe/Amsterdam": "amsterdam-nl", "Europe/Paris": "paris-fr", "Europe/Brussels": "brussels-be",
    "Europe/Stockholm": "stockholm-se", "Europe/Copenhagen": "copenhagen-dk", "Europe/Helsinki": "helsinki-fi", "Europe/Rome": "milan-it",
    "Europe/Madrid": "madrid-es", "Europe/Lisbon": "lisbon-pt", "Europe/Warsaw": "warsaw-pl", "Europe/Zurich": "zurich-ch",
    "Europe/Luxembourg": "brussels-be", "Europe/Vienna": "munich-de", "Europe/Prague": "berlin-de", "Europe/Oslo": "stockholm-se",
    "Australia/Sydney": "sydney-au", "Australia/Melbourne": "melbourne-au", "Australia/Brisbane": "brisbane-au",
    "Australia/Perth": "perth-au", "Australia/Adelaide": "adelaide-au", "Australia/Hobart": "melbourne-au",
    "Australia/Canberra": "sydney-au", "Australia/Darwin": "adelaide-au", "Asia/Dubai": "dubai-uae", "Asia/Qatar": "doha-qatar",
    "Asia/Muscat": "muscat-oman", "Asia/Kuwait": "kuwait-city", "Asia/Riyadh": "riyadh-saudi", "Asia/Bahrain": "manama-bahrain",
    "Asia/Singapore": "singapore", "Asia/Kuala_Lumpur": "kuala-lumpur-my", "Asia/Kuching": "johor-bahru-my" };
  function km(a, b, c, d) {
    var r = Math.PI / 180, x = Math.sin((c - a) * r / 2), y = Math.sin((d - b) * r / 2);
    return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * r) * Math.cos(c * r) * y * y));
  }
  function load(base, slug, cb, failed) {
    fetch(base + "/" + slug + "/data.json").then(function (r) { return r.json(); }).then(cb).catch(failed || function () {});
  }
  function indexOf(data, iso) {
    for (var k = 0; k < data.length; k++) if (data[k].date === iso) return k;
    return 0;
  }
  // Add to home screen (Chrome's install prompt, iPhone steps) or bookmark (computers). Hidden once installed or dismissed.
  // Browsers inside other apps (Instagram, Facebook) can't add to the home screen: there the card leads to a real browser,
  // whose address has open=keep so the card is the first thing seen on arrival.
  var IN_APP = /Instagram|FBAN|FBAV|FB_IAB|; wv\)|Snapchat|Pinterest|LinkedInApp|musical_ly|BytedanceWebview|Line\//;
  var installEvt = null, installed = false, waiting = false, scrolled = false; // waiting: Add was tapped before Chrome allowed it
  window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); installEvt = e; keep(); });
  function keep() {
    var box = document.getElementById("keep");
    if (!box) return;
    var standalone = (window.matchMedia && matchMedia("(display-mode: standalone)").matches) || navigator.standalone;
    var until = 0, arrived = /[?&]open=keep(&|$)/.test(location.search);
    try { until = +localStorage.getItem("panchang-keep") || 0; } catch (e) {}
    if (standalone || (until > Date.now() && !arrived)) { box.hidden = true; return; }
    var ua = navigator.userAgent, how = document.getElementById("keep-how"), btn = document.getElementById("keep-install"), open = document.getElementById("keep-open");
    var ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
    var mac = /Mac/.test(navigator.platform || ua) && !ios, phone = /Android|Mobi/.test(ua) || ios, kind;
    if (installEvt) { kind = "install"; btn.hidden = false; how.textContent = waiting ? "Chrome is ready now. Tap the button to add it." : "It opens straight to today’s times for your city, like an app."; }
    else if (installed) { kind = "installed"; btn.hidden = true; how.textContent = "It is already on this phone. Look for the NRI Panchang icon on your home screen or in your apps."; }
    else if (phone && IN_APP.test(ua)) {
      kind = ios ? "inapp_ios" : "inapp_android";
      if (ios) how.innerHTML = "Tap the menu <b>⋯</b> at the top and choose to open this page in your browser. There, tap <b>Share</b>, then <b>Add to Home Screen</b>.";
      else {
        how.textContent = "This app’s browser can’t add it to your home screen. Chrome can.";
        open.hidden = false;
        open.onclick = function () {
          open.href = chromeLink(); // at the tap, so it carries the city picked by then
          setTimeout(function () {
            if (document.visibilityState === "visible") how.innerHTML = "If Chrome did not open, tap the menu <b>⋮</b> at the top and choose to open this page in your browser.";
          }, 2000);
        };
      }
    }
    else if (ios) { kind = "ios"; how.innerHTML = "In Safari, tap <b>Share</b> <svg class=\"ios-share\" viewBox=\"0 0 24 24\" width=\"18\" height=\"18\" aria-hidden=\"true\"><path d=\"M12 3v12M7.5 7.5 12 3l4.5 4.5M8 10H6v11h12V10h-2\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"2\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg> at the bottom, then <b>Add to Home Screen</b>."; }
    else if (phone) { kind = "android"; btn.hidden = waiting; if (!waiting) how.textContent = "It opens straight to today’s times for your city, like an app."; }
    else { kind = "bookmark"; how.innerHTML = "Press <kbd>" + (mac ? "⌘" : "Ctrl") + "</kbd> + <kbd>D</kbd> to bookmark this page."; }
    if (box.hidden && window.gtag) gtag("event", "keep_shown", { kind: kind });
    box.hidden = false;
    if (arrived && !scrolled) { scrolled = true; box.scrollIntoView({ block: "center" }); }
    btn.onclick = function () {
      if (!installEvt) { // Chrome allows its install window only after a tap and about 30 seconds on the site
        waiting = true;
        btn.hidden = true;
        how.innerHTML = "One more step: tap the menu <b>⋮</b> at the top of your browser, then <b>Add to Home screen</b>.";
        if (window.gtag) gtag("event", "keep_menu_steps");
        return;
      }
      installEvt.prompt();
      installEvt.userChoice.then(function (r) {
        if (window.gtag) gtag("event", "keep_install_result", { outcome: r.outcome });
        if (r.outcome === "accepted") box.hidden = true;
      });
      installEvt = null;
    };
    document.getElementById("keep-no").onclick = function () {
      try { localStorage.setItem("panchang-keep", String(Date.now() + 14 * 864e5)); } catch (e) {}
      box.hidden = true;
    };
  }
  // Android: this page in Chrome. The other browser does not share this one's saved city, so the home page is told it.
  function chromeLink() {
    var q = "?utm_source=in_app_browser&utm_medium=open_in_chrome&open=keep", saved = null;
    try { saved = JSON.parse(localStorage.getItem("panchang-city")); } catch (e) {}
    if (document.getElementById("leaf-city-2") && saved && saved.slug) q += "&city=" + encodeURIComponent(saved.slug);
    return "intent://" + location.host + location.pathname + q + "#Intent;scheme=" + location.protocol.slice(0, -1) + ";package=com.android.chrome;end";
  }
  // Chrome on Android can say whether this site is installed already (related_applications in the manifest)
  if (navigator.getInstalledRelatedApps) navigator.getInstalledRelatedApps().then(function (apps) {
    if (apps.length) { installed = true; keep(); }
  }).catch(function () {});
  window.addEventListener("appinstalled", function () {
    if (window.gtag) gtag("event", "keep_installed");
    var box = document.getElementById("keep");
    if (box) box.hidden = true;
  });

  // Notifications from the service worker (static/sw.js): no server, the phone checks the city's dates itself.
  var swBase = null;
  function sw(base) {
    if (!("serviceWorker" in navigator) || swBase !== null) return;
    swBase = base;
    navigator.serviceWorker.register(ROOT + "/sw.js", { scope: ROOT + "/" }).catch(function () {});
  }
  function swSend(msg) {
    if (!("serviceWorker" in navigator) || !window.Notification || Notification.permission !== "granted") return;
    navigator.serviceWorker.ready.then(function (reg) { if (reg.active) reg.active.postMessage(msg); });
  }
  function notifySetup(c) {
    var box = document.getElementById("notify");
    if (!box || !("serviceWorker" in navigator) || !window.Notification) return;
    var btn = document.getElementById("notify-on"), msg = document.getElementById("notify-msg");
    var city = { type: "city", base: c.base, slug: c.slug, tz: c.tz, name: c.name };
    var on = false;
    try { on = localStorage.getItem("panchang-notify") === c.slug && Notification.permission === "granted"; } catch (e) {}
    box.hidden = false;
    function done(periodic) {
      btn.disabled = true; btn.textContent = "Notifications are on for " + c.name;
      msg.textContent = periodic ? "You’ll get a notification the day before each Ekadashi and festival."
        : "You’ll get a notification when you open this site or app near an Ekadashi or festival. For a reminder that never misses, also add the calendar below.";
    }
    if (on) { done(true); return; }
    if (Notification.permission === "denied") { msg.textContent = "Notifications are blocked for this site in your browser settings. The calendar below works instead."; btn.hidden = true; return; }
    btn.onclick = function () {
      Notification.requestPermission().then(function (p) {
        if (window.gtag) gtag("event", "notify_permission", { result: p });
        if (p !== "granted") { msg.textContent = "No problem. The calendar below gives you the same reminders."; return; }
        navigator.serviceWorker.ready.then(function (reg) {
          var ps = reg.periodicSync ? reg.periodicSync.register("panchang-reminders", { minInterval: 12 * 3600 * 1000 }).then(function () { return true; }, function () { return false; }) : Promise.resolve(false);
          return ps.then(function (periodic) {
            try { localStorage.setItem("panchang-notify", c.slug); } catch (e) {}
            city.on = true;
            if (reg.active) reg.active.postMessage(city);
            reg.showNotification("Reminders on for " + c.name, { body: "We’ll remind you of Ekadashi and festival days.", icon: ROOT + "/icons/nri-192.png", tag: "panchang-welcome" });
            done(periodic);
          });
        });
      });
    };
  }

  function remember(slug, tz, name) {
    try { localStorage.setItem("panchang-city", JSON.stringify({ slug: slug, tz: tz, name: name })); } catch (e) {}
  }
  // pages that hold every city's row: show the saved city's, else the time zone's, and answer a new pick in place
  // instead of leaving for that city's daily page. tzAt: where the time zone sits in a row, whose first item is the name.
  function follow(cities, tzAt, show) {
    var saved = null, zone = "", pick = document.getElementById("citypick");
    try { saved = JSON.parse(localStorage.getItem("panchang-city")); } catch (e) {}
    try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
    function use(slug) { pick.value = slug; show(cities[slug]); PANCHANG_LINKS(slug); }
    var slug = saved && cities[saved.slug] ? saved.slug : TZ_CITY[zone];
    if (cities[slug]) use(slug);
    pick.onchange = function () { var r = cities[pick.value]; remember(pick.value, r[tzAt], r[0]); use(pick.value); };
  }
  return {
    follow: follow,
    city: function (base, slug, tz, name, year, origin, offset) {
      remember(slug, tz, name);
      keep(); sw(base);
      notifySetup({ base: base, slug: slug, tz: tz, name: name });
      swSend({ type: "city", base: base, slug: slug, tz: tz, name: name });
      var c = { base: base, year: year, slug: slug, name: name, tz: tz, url: origin + base + "/" + slug + "/" };
      load(base, slug, function (data) {
        var today = indexOf(data, todayIn(tz)), i = Math.min(today + (offset || 0), data.length - 1);
        var box = document.getElementById("today");
        var prev = document.getElementById("prev"), next = document.getElementById("next"), now = document.getElementById("now");
        function show() {
          var was = box.querySelector(".leaf-lagna");
          box.innerHTML = leaf(data[i], true, lagnaBox(data[i], tz, i === today ? lagnaNow(data, today) : null, was && was.open));
          renderExtras(c, data, i, today);
          prev.disabled = i === 0; next.disabled = i === data.length - 1; if (now) now.disabled = i === today;
        }
        show();
        prev.onclick = function () { if (i > 0) { i--; show(); } };
        next.onclick = function () { if (i < data.length - 1) { i++; show(); } };
        if (now) now.onclick = function () { i = today; show(); };
      });
    },
    // templates/timings.html: kind "periods" (Varjyam, Durmuhurtham and the rest) or "lagnam"
    timings: function (base, slug, tz, name, kind) {
      remember(slug, tz, name);
      keep(); sw(base);
      load(base, slug, function (data) {
        var today = indexOf(data, todayIn(tz)), sel = 0, nowBox = document.getElementById("mu-now"), week = document.getElementById("t-week");
        if (!data[today].lg) return; // an older saved copy of data.json: keep the page as built
        var tabs = [document.getElementById("mu-0"), document.getElementById("mu-1")];
        function show() {
          var d = data[Math.min(today + sel, data.length - 1)], lag = kind === "lagnam", now = lag && !sel ? lagnaNow(data, today) : null, min = sel ? null : wallMinutes(tz);
          document.getElementById("mu-day-0").innerHTML = lag ? lagnaRows(d, tz, now) : periodRows(d, min);
          document.getElementById("mu-day-0").hidden = false; document.getElementById("mu-day-1").hidden = true;
          document.getElementById("mu-date").textContent = dt(d.date).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
          document.getElementById("mu-sr").textContent = d.sunrise;
          document.getElementById("mu-ss").textContent = d.sunset;
          var line = sel ? "" : lag ? (now ? 'Rising now: <b lang="' + LC + '">' + L.rashi[now.n] + "</b> till " + hm(now.e, tz, d.date) + "." : "") : periodNow(data, today, min);
          nowBox.hidden = !line; nowBox.innerHTML = line;
          tabs.forEach(function (b, k) { b.setAttribute("aria-pressed", String(k === sel)); });
        }
        tabs.forEach(function (b, k) { b.onclick = function () { sel = k; show(); if (window.gtag) gtag("event", "muhurta_day", { kind: kind, day: k ? "tomorrow" : "today" }); }; });
        show();
        if (week) week.innerHTML = data.slice(today, today + 7).map(function (d) {
          return "<tr><td>" + pretty(d.date) + "</td><td>" + (d.varjyam.map(solid).join("<br>") || "None") + "</td><td>" + d.durmuhurtam.map(solid).join("<br>") + "</td></tr>";
        }).join("");
      });
    },
    // templates/festival.html: the date on the leaf and in the links to the festivals before and after, for the
    // saved city, else the time zone's. cities: { slug: [name, date, previous festival's date, next festival's date, time zone] }
    festival: function (cities) {
      function set(id, text) { var el = document.getElementById(id); if (el && text) el.textContent = text; }
      follow(cities, 4, function (r) {
        var split = Object.keys(cities).some(function (s) { return cities[s][1] !== r[1]; });
        set("fest-month", dt(r[1]).toLocaleDateString("en-US", { month: "long", year: "numeric" }));
        set("fest-day", String(dt(r[1]).getDate()));
        set("fest-date", pretty(r[1]) + (split ? " in " + r[0] : ""));
        set("fest-prev", r[2] && pretty(r[2]));
        set("fest-next", r[3] && pretty(r[3]));
      });
    },
    // a guide's "your city" table: a cell with data-cell="3" shows item 3 of the city's row. cities: { slug: [name, time zone, ...] }
    cityCells: function (cities) {
      follow(cities, 1, function (r) {
        [].forEach.call(document.querySelectorAll("[data-cell]"), function (el) { el.textContent = r[el.getAttribute("data-cell")]; });
      });
    },
    muhurta: function (base, slug, tz, name) {
      remember(slug, tz, name);
      keep(); sw(base);
      load(base, slug, function (data) {
        var today = indexOf(data, todayIn(tz)), sel = 0, nowBox = document.getElementById("mu-now");
        var tabs = [document.getElementById("mu-0"), document.getElementById("mu-1")];
        function show() {
          var d = data[Math.min(today + sel, data.length - 1)], m = sel === 0 ? muNow(data, today, tz) : null;
          var box = document.getElementById("mu-day-0");
          box.innerHTML = muTable(muPeriods(d, tz), m && m.k === today ? m.p : null);
          document.getElementById("mu-day-1").hidden = true; box.hidden = false;
          document.getElementById("mu-date").textContent = dt(d.date).toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
          document.getElementById("mu-rahu").textContent = d.rahu;
          document.getElementById("mu-sr").textContent = d.sunrise;
          document.getElementById("mu-ss").textContent = d.sunset;
          nowBox.hidden = !m; if (m) nowBox.innerHTML = muLine(m);
          tabs.forEach(function (b, k) { b.setAttribute("aria-pressed", String(k === sel)); });
        }
        tabs.forEach(function (b, k) { b.onclick = function () { sel = k; show(); if (window.gtag) gtag("event", "muhurta_day", { kind: MU.kind, day: k ? "tomorrow" : "today" }); }; });
        show();
      });
    },
    home: function (base, year, cities, india, withTemples) {
      keep(); sw(base);
      var bySlug = {};
      cities.forEach(function (r) { bySlug[r[0]] = r; });
      var saved = null, how = "saved", zone = "";
      try { saved = JSON.parse(localStorage.getItem("panchang-city")); } catch (e) {}
      try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) {}
      var sent = bySlug[new URLSearchParams(location.search).get("city")]; // from chromeLink()
      if (sent) { saved = { slug: sent[0], name: sent[1], tz: sent[2] }; remember(saved.slug, saved.tz, saved.name); }
      if (!saved || !bySlug[saved.slug]) {
        var r = bySlug[TZ_CITY[zone]] || cities[0];
        saved = { slug: r[0], name: r[1], tz: r[2] };
        how = TZ_CITY[zone] ? "timezone" : "default";
      }
      var locate = document.getElementById("locate-btn"), pick = document.getElementById("citypick"), request = 0;
      var shown = { slug: cities[0][0], name: cities[0][1], tz: cities[0][2] }; // the city whose dates are on the page
      // keep the (invisible) city list exactly over the city name in the headline
      function place() {
        var a = document.getElementById("pick").getBoundingClientRect(), b = pick.parentNode.getBoundingClientRect();
        pick.style.left = a.left - b.left + "px"; pick.style.top = a.top - b.top + "px";
        pick.style.width = a.width + "px"; pick.style.height = a.height + "px";
      }
      place();
      if (window.ResizeObserver) { var ro = new ResizeObserver(place); ro.observe(document.getElementById("pick")); ro.observe(pick.parentNode); }
      else window.addEventListener("resize", place);
      pick.onchange = function () {
        var r = bySlug[pick.value], city = { slug: r[0], name: r[1], tz: r[2] };
        remember(city.slug, city.tz, city.name);
        locate.textContent = "Use my location";
        show(city, "picked");
      };
      function show(city, how) {
        var c = { base: base, year: year, slug: city.slug, name: city.name, tz: city.tz, url: location.origin + base + "/" + city.slug + "/", home: true, india: india };
        var latest = ++request, root = document.documentElement, had = shown;
        name(city);
        root.classList.remove("city-unset");
        root.classList.add("city-loading"); // hides the last city's dates (style.css) until this city's are in
        load(base, city.slug, function (data) {
          if (latest !== request) return; // another city was picked meanwhile
          var today = indexOf(data, todayIn(city.tz));
          document.getElementById("next-fest").innerHTML = nextFestival(c, data, today);
          document.getElementById("today").innerHTML = leaf(data[today], false);
          renderExtras(c, data, today, today);
          document.getElementById("up").innerHTML = cards(c, data, today);
          document.getElementById("year").innerHTML = yearCards(c, data);
          [].forEach.call(document.querySelectorAll("[data-new-year]"), function (el) {
            var slug = el.getAttribute("data-new-year"), d = data.filter(function (r) { return r.events.some(function (e) { return e.page === slug; }); })[0];
            if (d) el.textContent = pretty(d.date);
          });
          root.classList.remove("city-loading");
          shown = city;
          if (window.gtag) gtag("event", "home_city", { city: city.slug, how: how });
          swSend({ type: "city", base: base, slug: city.slug, tz: city.tz, name: city.name });
        }, function () { // offline: go back to the city whose dates are on the page
          if (latest !== request) return;
          name(had);
          templesNear(had, latest);
          root.classList.remove("city-loading");
        });
        templesNear(city, latest);
      }
      // the city's name and links, everywhere on the page
      function name(city) {
        pick.value = city.slug;
        document.getElementById("leaf-city-2").textContent = shortCity(city.name);
        [].forEach.call(document.querySelectorAll("[data-city-name]"), function (el) { el.textContent = shortCity(city.name); });
        window.PANCHANG_LINKS(city.slug);
      }
      function templesNear(city, latest) {
        var box = document.getElementById("temples-box"), has = withTemples.indexOf(city.slug) >= 0;
        [].forEach.call(document.querySelectorAll("[data-has-temples]"), function (el) { el.hidden = !has; });
        function none() {
          box.innerHTML = '<p class="sub">' + (has ? "The temple list did not load. Open all temples and events above." :
            "We have no temples listed near " + shortCity(city.name) + ' yet. <a href="' + ROOT + '/contact.html">Tell us about one</a>.') + "</p>";
        }
        if (!has) return none();
        box.innerHTML = "";
        fetch(ROOT + "/" + city.slug + "/temples.json").then(function (r) { return r.json(); }).then(function (t) {
          if (latest === request) box.innerHTML = temples(t, todayIn(city.tz));
        }).catch(function () { if (latest === request) none(); });
      }
      show(saved, how);
      if (locate) {
        if (!navigator.geolocation) locate.parentNode.hidden = true;
        locate.onclick = function () {
          locate.textContent = "Finding you…";
          navigator.geolocation.getCurrentPosition(function (p) {
            var best = cities[0], bd = Infinity;
            cities.forEach(function (r) {
              var d = km(p.coords.latitude, p.coords.longitude, r[3], r[4]);
              if (d < bd) { bd = d; best = r; }
            });
            var city = { slug: best[0], name: best[1], tz: best[2] };
            remember(city.slug, city.tz, city.name);
            locate.textContent = bd > 250 ? "Nearest city we cover, " + Math.round(bd / 1.609) + " miles away" : "Using your location";
            show(city, "location");
          }, function () { locate.textContent = "Location not shared"; }, { timeout: 10000, maximumAge: 3600000 });
        };
      }
    }
  };
})();
