/* Festival greeting cards: draws a 1080 x 1350 picture in the browser. What the visitor types never leaves the page.
 * Data: engine/greetings.py, through window.CARDS. */
(function () {
  var D = window.CARDS, W = 1080, H = 1350, AH = 860, TAU = Math.PI * 2;
  var $ = function (id) { return document.getElementById(id); };
  var cv = $("gc-canvas"), g = cv.getContext("2d");
  cv.width = W; cv.height = H;
  var S = { card: D.cards[0], lang: "", art: "pot" };

  function rnd(seed) { return function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }; }
  function grad(y0, y1, stops) { var k = g.createLinearGradient(0, y0, 0, y1); stops.forEach(function (s) { k.addColorStop(s[0], s[1]); }); return k; }
  function glow(x, y, r0, r1, a, b) { var k = g.createRadialGradient(x, y, r0, x, y, r1); k.addColorStop(0, a); k.addColorStop(1, b); g.fillStyle = k; g.fillRect(x - r1, y - r1, 2 * r1, 2 * r1); }
  function dot(x, y, r, c) { g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill(); }
  function oval(x, y, rx, ry, c, rot) { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, rx, ry, rot || 0, 0, TAU); g.fill(); }
  function shape(c, d) { g.fillStyle = c; g.fill(new Path2D(d)); }
  function line(c, w, d) { g.strokeStyle = c; g.lineWidth = w; g.lineCap = g.lineJoin = "round"; g.stroke(new Path2D(d)); }
  function at(x, y, s, rot, fn) { g.save(); g.translate(x, y); g.rotate(rot || 0); g.scale(s, s); fn(); g.restore(); }

  function leaf(len, wid, c, vein) {
    shape(c, "M0 0C" + wid + " " + (-len * 0.3) + " " + wid * 0.7 + " " + (-len * 0.75) + " 0 " + -len + "C" + -wid * 0.7 + " " + (-len * 0.75) + " " + -wid + " " + (-len * 0.3) + " 0 0Z");
    if (vein) line(vein, 2.5, "M0 -4L0 " + -len * 0.9);
  }
  function cane(x, y, h, lean) {
    at(x, y, 1, lean, function () {
      for (var i = 0, n = 9, s = h / n; i < n; i++) {
        g.fillStyle = i % 2 ? "#7a2f4b" : "#8d3a57"; g.fillRect(-13, -s * (i + 1), 26, s);
        g.fillStyle = "rgb(255 255 255 / .16)"; g.fillRect(-8, -s * (i + 1), 6, s);
        g.fillStyle = "#e6c98a"; g.fillRect(-14, -s * (i + 1), 28, 5);
      }
      [-1.25, -0.75, -0.3, 0.2, 0.65, 1.15].forEach(function (a, k) { at(0, -h + 6, 1, a, function () { leaf(230 - 22 * Math.abs(k - 2.5), 17, k % 2 ? "#3f7d3a" : "#5c9a3f", "#2f6130"); }); });
    });
  }
  function diya(x, y, s) {
    glow(x, y - 30 * s, 2, 110 * s, "rgb(255 214 120 / .75)", "rgb(255 190 80 / 0)");
    at(x, y, s, 0, function () {
      shape("#ffb02e", "M0 -62C20 -38 18 -14 0 -10C-18 -14 -20 -38 0 -62Z"); shape("#fff1b8", "M0 -42C9 -28 8 -14 0 -12C-8 -14 -9 -28 0 -42Z");
      shape("#a8481f", "M-48 -14C-30 -4 30 -4 48 -14C44 22 22 30 0 30C-22 30 -44 22 -48 -14Z"); line("#ffd98a", 4, "M-36 6C-18 16 18 16 36 6");
    });
  }

  var ART = {
    pot: function () {
      g.fillStyle = grad(0, AH, [[0, "#f6a93b"], [0.45, "#ffd277"], [0.75, "#ffe9b5"]]); g.fillRect(0, 0, W, AH);
      // the rising sun, its rays and the hills
      g.save(); g.translate(540, 430);
      for (var i = 0; i < 32; i++) { g.rotate(TAU / 32); g.fillStyle = i % 2 ? "rgb(255 250 225 / .34)" : "rgb(255 250 225 / .14)"; g.beginPath(); g.moveTo(-16, -250); g.lineTo(16, -250); g.lineTo(62, -900); g.lineTo(-62, -900); g.fill(); }
      g.restore();
      dot(540, 430, 262, "#ffe08c"); dot(540, 430, 236, "#f7832c"); dot(540, 430, 205, "#fb9a35");
      shape("#c9a24a", "M0 640C160 560 300 600 430 625C620 560 860 560 1080 640V860H0Z"); shape("#8fa53f", "M0 690C240 630 420 690 560 682C760 640 940 650 1080 700V860H0Z");
      g.fillStyle = grad(715, AH, [[0, "#b5652f"], [1, "#8f4a20"]]); g.fillRect(0, 745, W, AH - 745); shape("#b5652f", "M0 752C260 728 800 728 1080 752V790H0Z");
      cane(150, 800, 590, -0.06); cane(235, 812, 500, 0.09); cane(930, 800, 590, 0.06); cane(845, 812, 500, -0.09);
      // kolam dots and loops on the ground
      for (i = 0; i < 17; i++) { var kx = 60 + i * 60; line("#fff6e0", 4, "M" + (kx - 30) + " 828C" + (kx - 12) + " 806 " + (kx + 12) + " 806 " + (kx + 30) + " 828C" + (kx + 12) + " 850 " + (kx - 12) + " 850 " + (kx - 30) + " 828"); dot(kx, 828, 4.5, "#fff6e0"); }
      oval(540, 796, 215, 24, "rgb(60 25 5 / .35)");
      at(540, 790, 1, 0, function () {
        // turmeric leaves behind the neck
        [-1.15, -0.8, 0.8, 1.15].forEach(function (a, k) { at(a < 0 ? -118 : 118, -272, 1, a, function () { leaf(170, 30, k % 3 ? "#4f8f3c" : "#3f7d3a", "#cfe09a"); }); });
        var pot = g.createLinearGradient(-200, 0, 200, 0); pot.addColorStop(0, "#9c4a1c"); pot.addColorStop(0.35, "#d9793a"); pot.addColorStop(1, "#8b3f17");
        shape(pot, "M-120 -290H120L112 -246C232 -206 236 -40 110 0H-110C-236 -40 -232 -206 -112 -246Z");
        line("#fff3d6", 9, "M-196 -150C-100 -122 100 -122 196 -150"); line("#fff3d6", 9, "M-186 -84C-100 -56 100 -56 186 -84");
        for (var k = -4; k <= 4; k++) { var yy = -104 + 0 * k - Math.abs(k) * 4.2; shape("#fff3d6", "M" + (k * 41) + " " + (yy - 15) + "l12 15l-12 15l-12 -15Z"); }
        line("#e8b530", 15, "M-112 -248C-50 -234 50 -234 112 -248"); oval(0, -236, 25, 15, "#f0c02f"); oval(28, -230, 17, 10, "#dba21d", 0.5);
        oval(0, -292, 128, 20, "#7c3713");
        // the milk boiling over
        shape("#fffdf5", "M-134 -288C-160 -330 -112 -352 -84 -342C-70 -392 -4 -398 16 -366C50 -396 104 -370 100 -336C142 -336 152 -300 130 -284C126 -250 132 -226 112 -214C96 -222 100 -252 92 -270C40 -258 -40 -258 -74 -270C-84 -246 -76 -196 -98 -182C-120 -192 -108 -250 -134 -288Z");
        [[-60, -318, 20], [10, -338, 26], [66, -312, 18], [-16, -300, 14]].forEach(function (b) { g.strokeStyle = "#eadfc4"; g.lineWidth = 4; g.beginPath(); g.arc(b[0], b[1], b[2], Math.PI * 1.05, TAU * 0.98); g.stroke(); });
        // steam
        line("rgb(255 255 255 / .55)", 13, "M-50 -412C-82 -448 -18 -474 -48 -520"); line("rgb(255 255 255 / .55)", 13, "M34 -414C4 -456 70 -484 38 -538");
      });
    },

    kites: function () {
      g.fillStyle = grad(0, AH, [[0, "#1f78b4"], [0.5, "#7cc0dd"], [0.82, "#ffdf9e"], [1, "#ffc46b"]]); g.fillRect(0, 0, W, AH);
      glow(820, 640, 20, 420, "rgb(255 244 200 / .95)", "rgb(255 220 140 / 0)"); dot(820, 640, 74, "#fff3c4");
      [[170, 520, 1], [610, 300, 0.8], [960, 430, 0.7]].forEach(function (c) { at(c[0], c[1], c[2], 0, function () { ["-70 0 60", "0 -26 78", "78 2 56"].forEach(function (s) { s = s.split(" "); oval(+s[0], +s[1], +s[2] * 1.35, +s[2] * 0.55, "rgb(255 255 255 / .5)"); }); }); });
      function kite(x, y, s, r, a, b, c, hx, hy) {
        line("rgb(255 255 255 / .8)", 2.5, "M" + x + " " + y + "Q" + (x + hx) / 2 + " " + ((y + hy) / 2 + 90) + " " + hx + " " + hy);
        at(x, y, s, r, function () {
          shape(a, "M0 -120L98 0L0 110L-98 0Z"); shape(b, "M0 -120L98 0L0 0Z"); shape(b, "M0 110L-98 0L0 0Z"); dot(0, -4, 30, c);
          line("rgb(60 30 10 / .55)", 4, "M0 -120V110M-98 0Q0 -70 98 0"); shape(c, "M0 104L34 156H-34Z");
        });
      }
      kite(300, 250, 1.35, -0.28, "#d7263d", "#ffc531", "#fffdf5", 205, 745); kite(735, 190, 1.05, 0.3, "#16734a", "#f6e27a", "#d7263d", 640, 760);
      kite(560, 470, 0.72, -0.1, "#6b2d8f", "#ff8fab", "#ffe08c", 470, 750); kite(935, 360, 0.66, 0.42, "#f4791f", "#fffdf5", "#1f4e8c", 900, 742);
      kite(105, 560, 0.5, 0.2, "#1f4e8c", "#ffc531", "#d7263d", 60, 750); kite(480, 110, 0.42, 0.15, "#fffdf5", "#d7263d", "#16734a", 420, 750);
      // rooftops of the old city, with people flying
      shape("#8a4a5c", "M0 700H90V660H230V715H330V670H470V705H600V650H700V700H830V665H960V710H1080V860H0Z");
      shape("#4d2440", "M0 765H120V735H290V780H420V748H560V785H740V740H880V772H1080V860H0Z");
      g.fillStyle = "#ffd277"; [[40, 795], [165, 768], [225, 768], [465, 785], [610, 812], [790, 775], [930, 800], [1010, 800]].forEach(function (p) { g.beginPath(); g.moveTo(p[0], p[1] + 44); g.lineTo(p[0], p[1] + 14); g.arc(p[0] + 14, p[1] + 14, 14, Math.PI, 0); g.lineTo(p[0] + 28, p[1] + 44); g.fill(); });
      [[200, 735, -1], [470, 748, 1], [650, 785, -1], [890, 772, 1]].forEach(function (p) { at(p[0], p[1], 1, 0, function () { var d = p[2]; dot(0, -76, 13, "#2a1226"); shape("#2a1226", "M-15 0L-12 -60H12L15 0H4L0 -26L-4 0Z"); line("#2a1226", 8, "M0 -54L" + d * 18 + " -72L" + d * 8 + " -94M0 -50L" + d * 24 + " -58"); }); });
    },

    fire: function () {
      var r = rnd(77), i;
      g.fillStyle = grad(0, AH, [[0, "#14163a"], [0.55, "#3c1f4f"], [1, "#7a2f33"]]); g.fillRect(0, 0, W, AH);
      for (i = 0; i < 90; i++) dot(r() * W, r() * 480, 1 + r() * 2.4, "rgb(255 246 214 / " + (0.35 + r() * 0.6) + ")");
      dot(885, 150, 62, "#fff0c2"); dot(912, 134, 56, "#1b1a40");
      shape("#1c1030", "M0 640L90 590L180 640V610H300V655L390 600L480 655H620V615L720 565L820 615V650H930L1005 600L1080 645V860H0Z");
      g.fillStyle = "#ffcf70"; [[78, 628], [222, 640], [375, 640], [700, 612], [752, 612], [990, 640]].forEach(function (p) { g.fillRect(p[0], p[1], 22, 28); });
      g.fillStyle = grad(700, AH, [[0, "#57261f"], [1, "#2b1216"]]); g.fillRect(0, 715, W, AH - 715);
      glow(540, 600, 30, 520, "rgb(255 150 50 / .75)", "rgb(255 110 30 / 0)");
      oval(540, 800, 330, 40, "rgb(255 170 70 / .45)");
      function flame(s, c, k) { at(540, 790, s, 0, function () { shape(c, k ? "M0 0C-150 0 -190 -110 -130 -210C-112 -160 -90 -150 -76 -170C-96 -290 -20 -350 10 -460C30 -380 90 -330 84 -240C104 -260 116 -290 112 -320C190 -220 190 0 0 0Z" : "M0 0C-120 0 -150 -100 -96 -180C-84 -140 -60 -140 -52 -170C-50 -250 0 -290 20 -350C34 -280 76 -230 66 -170C84 -180 92 -200 92 -220C150 -130 130 0 0 0Z"); }); }
      flame(1.32, "#d6401f", 1); flame(1.1, "#f4791f", 1); flame(0.98, "#ffb02e", 0); flame(0.62, "#fff1a8", 0);
      [[-0.32, 380], [0.32, 380], [-0.1, 340], [0.12, 330]].forEach(function (l, k) { at(540, 800 + (k > 1 ? 16 : 0), 1, l[0], function () { g.fillStyle = k % 2 ? "#6b3a1e" : "#7d4725"; g.beginPath(); g.roundRect(-l[1] / 2, -17, l[1], 34, 17); g.fill(); dot(l[1] / 2 - 17, 0, 14, "#d9a066"); dot(l[1] / 2 - 17, 0, 7, "#9c6232"); }); });
      for (i = 0; i < 70; i++) { var a = (r() - 0.5) * 1.5, d = 260 + r() * 420; dot(540 + Math.sin(a) * d, 760 - Math.cos(a) * d, 1.5 + r() * 4.5, r() > 0.5 ? "#ffd166" : "#ff8f3a"); }
      // a plate of popcorn, peanuts and sesame sweets on each side
      [210, 870].forEach(function (x) { oval(x, 812, 120, 26, "#c9a227"); oval(x, 806, 104, 19, "#8a6a14"); var q = rnd(x); for (var j = 0; j < 46; j++) { var px = x + (q() - 0.5) * 165, py = 800 - q() * 42 * (1 - Math.abs(px - x) / 95); oval(px, py, 11, 9, ["#fff6dc", "#ffe6ae", "#c9803f", "#fffdf5"][j % 4], q() * 3); } });
    },

    rangoli: function () {
      var cx = 540, cy = 430, i;
      g.fillStyle = "#7c1622"; g.fillRect(0, 0, W, AH); glow(cx, cy, 60, 700, "rgb(190 50 40 / .9)", "rgb(124 22 34 / 0)");
      function ring(n, R, off, fn) { for (var k = 0; k < n; k++) { g.save(); g.translate(cx, cy); g.rotate(off + k * TAU / n); g.translate(0, -R); fn(k); g.restore(); } }
      function petal(len, wid, c, edge) { shape(c, "M0 0C" + wid + " " + -len * 0.35 + " " + wid * 0.8 + " " + -len * 0.7 + " 0 " + -len + "C" + -wid * 0.8 + " " + -len * 0.7 + " " + -wid + " " + -len * 0.35 + " 0 0Z"); line(edge || "#fff6e0", 5, "M0 0C" + wid + " " + -len * 0.35 + " " + wid * 0.8 + " " + -len * 0.7 + " 0 " + -len + "C" + -wid * 0.8 + " " + -len * 0.7 + " " + -wid + " " + -len * 0.35 + " 0 0Z"); }
      ring(16, 232, TAU / 32, function () { petal(140, 60, "#16734a"); petal(84, 30, "#8cc152"); });
      ring(16, 222, 0, function () { petal(126, 54, "#f4791f"); petal(76, 27, "#ffc531"); });
      dot(cx, cy, 248, "#fff6e0"); dot(cx, cy, 240, "#a31545");
      ring(24, 212, 0, function () { dot(0, 0, 11, "#ffc531"); }); ring(24, 212, TAU / 48, function () { dot(0, 0, 6, "#fff6e0"); });
      ring(12, 98, 0, function () { petal(100, 42, "#ff8fab"); petal(58, 20, "#fff6e0", "#ff8fab"); });
      dot(cx, cy, 110, "#fff6e0"); dot(cx, cy, 103, "#f4791f"); ring(8, 28, 0, function () { petal(66, 26, "#ffc531", "#fff6e0"); }); dot(cx, cy, 32, "#fff6e0"); dot(cx, cy, 24, "#a31545");
      ring(32, 392, 0, function (k) { dot(0, 0, k % 2 ? 5 : 9, "#fff6e0"); });
      // marigold strings in the corners, and lamps along the edge
      [[0, 1], [W, -1]].forEach(function (c) { for (var k = 0; k < 4; k++) for (var j = 0; j < 8 - k * 2; j++) { var x = c[0] + c[1] * (30 + k * 62), y = 30 + j * 46 + k * 8; flower(x, y, 25, (j + k) % 2 ? "#f4791f" : "#ffc531"); } });
      function flower(x, y, s, c) { for (var p = 0; p < 9; p++) dot(x + Math.cos(p * TAU / 9) * s * 0.62, y + Math.sin(p * TAU / 9) * s * 0.62, s * 0.42, c); dot(x, y, s * 0.55, c === "#ffc531" ? "#f4a01f" : "#d9540f"); }
      for (i = 0; i < 6; i++) diya(90 + i * 180, 826 - (i === 2 || i === 3 ? 0 : i === 1 || i === 4 ? 12 : 30), 0.95);
    }
  };

  // the largest size at which the text fits, in one line or two
  function fit(text, font, weight, max, min, width, lines) {
    for (var s = max; s >= min; s -= 2) {
      g.font = weight + " " + s + "px " + font;
      var out = [], cur = "";
      text.split(/\s+/).forEach(function (w) { var t = cur ? cur + " " + w : w; if (g.measureText(t).width <= width || !cur) cur = t; else { out.push(cur); cur = w; } });
      out.push(cur);
      if (out.length <= lines && out.every(function (l) { return g.measureText(l).width <= width; })) return { s: s, l: out };
    }
    return { s: min, l: out.slice(0, lines) };
  }
  // what a visitor types can be in any of the scripts
  var ANY = '"Anek Latin","Anek Telugu","Anek Tamil","Anek Kannada","Anek Malayalam","Anek Devanagari","Anek Gujarati","Anek Gurmukhi",system-ui,sans-serif';

  function draw() {
    g.textAlign = "center"; g.textBaseline = "alphabetic";
    g.save(); g.beginPath(); g.rect(0, 0, W, AH); g.clip(); ART[S.art](); g.restore();
    g.fillStyle = "#fffcf3"; g.fillRect(0, AH, W, H - AH);
    for (var x = 0; x < W; x += 12) { g.fillStyle = "#b8261a"; g.fillRect(x, AH, 10, 20); g.fillStyle = "#93190f"; g.fillRect(x + 10, AH, 2, 20); }
    var line = $("gc-line").value.trim(), from = $("gc-from").value.trim(), none = { s: 0, l: [] };
    var small = line ? fit(line, ANY, 500, 42, 34, 940, 1) : none, who = from ? fit("From " + from, ANY, 700, 46, 28, 900, 1) : none;
    if (line && g.measureText(line).width > 940) small = fit(line, ANY, 500, 36, 28, 920, 2);
    var big, lh, hh, room = H - AH - 20 - 70, top = S.lang === "en" ? 128 : 98;
    do { // two-line wishes, a long message and a name still have to fit under the picture
      big = fit(S.card.text[S.lang], '"' + D.fonts[S.lang] + '",' + ANY, 800, top, 56, 960, 2);
      lh = big.s * 1.18; hh = big.l.length * lh + (line ? 18 + small.l.length * small.s * 1.35 : 0) + (from ? 20 + who.s * 1.2 : 0); top -= 4;
    } while (hh > room - 20 && top > 56);
    var y = AH + 20 + (room - hh) / 2;
    g.fillStyle = "#b8261a"; g.font = "800 " + big.s + 'px "' + D.fonts[S.lang] + '",' + ANY;
    big.l.forEach(function (t) { y += lh; g.fillText(t, W / 2, y - lh * 0.24); });
    if (line) { y += 18; g.fillStyle = "#4a3220"; g.font = "500 " + small.s + "px " + ANY; small.l.forEach(function (t) { y += small.s * 1.35; g.fillText(t, W / 2, y - small.s * 0.3); }); }
    if (from) { y += 20 + who.s * 1.2; g.fillStyle = "#2a1608"; g.font = "700 " + who.s + "px " + ANY; g.fillText(who.l[0], W / 2, y - who.s * 0.25); }
    g.fillStyle = "#6b5640"; g.font = "600 27px " + ANY; g.fillText("nripanchang.com", W / 2, H - 30);
    cv.setAttribute("aria-label", "Card: " + S.card.text[S.lang] + ". " + line + (from ? " From " + from : ""));
  }
  var turn = 0;
  function redraw() {
    var me = ++turn, t = S.card.text[S.lang], typed = $("gc-line").value + "From nripanchang.com" + $("gc-from").value;
    draw();
    if (!document.fonts) return;
    Promise.all([document.fonts.load('800 80px "' + D.fonts[S.lang] + '"', t)].concat(ANY.split(",").slice(0, 8).reduce(function (all, f) {
      return all.concat([500, 600, 700].map(function (w) { return document.fonts.load(w + " 40px " + f, typed); }));
    }, []))).then(function () { if (me === turn) draw(); }, function () {});
  }

  function choose(box, items, on, pick) {
    box.innerHTML = "";
    items.forEach(function (it) {
      var b = document.createElement("button");
      b.type = "button"; b.textContent = it[1]; b.setAttribute("aria-pressed", it[0] === on);
      if (it[2]) b.lang = it[2];
      b.onclick = function () { pick(it[0]); };
      box.appendChild(b);
    });
  }
  var PICS = [["pot", "Pongal pot"], ["rangoli", "Rangoli"], ["kites", "Kites"], ["fire", "Bonfire"]], own = false;
  function ui() {
    choose($("gc-cards"), D.cards.map(function (c) { return [c.id, c.name]; }), S.card.id, function (id) { setCard(id); });
    choose($("gc-langs"), Object.keys(S.card.text).map(function (l) { return [l, D.names[l], l]; }), S.lang, function (l) { S.lang = l; ui(); });
    choose($("gc-art"), PICS, S.art, function (a) { S.art = a; ui(); });
    redraw();
  }
  function setCard(id, lang) {
    S.card = D.cards.filter(function (c) { return c.id === id; })[0] || D.cards[0];
    S.art = S.card.art;
    var had = lang || S.lang;
    S.lang = S.card.text[had] ? had : Object.keys(S.card.text)[0];
    if (!own) $("gc-line").value = S.card.line;
    ui();
  }
  $("gc-line").oninput = function () { own = true; redraw(); };
  $("gc-from").oninput = redraw;

  function file(then) {
    cv.toBlob(function (blob) { then(blob, window.File ? new File([blob], "happy-" + S.card.id + ".png", { type: "image/png" }) : null); }, "image/png");
  }
  // browsers inside Instagram and Facebook often ignore downloads, so show a plain image there to press and hold
  var inApp = /Instagram|FBAN|FBAV/.test(navigator.userAgent);
  function save(blob) {
    if (inApp) {
      var im = $("gc-img") || document.createElement("img");
      im.id = "gc-img"; im.alt = cv.getAttribute("aria-label"); im.src = cv.toDataURL("image/png");
      $("gc-msg").textContent = "Press and hold the picture below to save it.";
      $("gc-msg").after(im);
      return;
    }
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = "happy-" + S.card.id + ".png";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
    $("gc-msg").textContent = "Picture saved. Open WhatsApp and attach it.";
  }
  var can = false;
  try { can = !!(navigator.canShare && navigator.canShare({ files: [new File(["x"], "x.png", { type: "image/png" })] })); } catch (e) {}
  if (can) $("gc-send").hidden = false; else $("gc-save").className = "btn btn--primary";
  $("gc-send").onclick = function () {
    file(function (blob, f) { navigator.share({ files: [f], text: S.card.text[S.lang] }).catch(function (e) { if (e.name !== "AbortError") save(blob); }); });
  };
  $("gc-save").onclick = function () { file(save); };

  // #pongal-ta opens that card in that language
  var h = location.hash.slice(1).split("-");
  setCard(h[0], h[1]);
})();
