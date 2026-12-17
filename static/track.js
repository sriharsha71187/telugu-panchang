/* Analytics: GA4 events and the cookie notice. Loaded only when GA_ID is set at build time.
 * Consent: analytics and ad cookies are off by default in the EEA, UK and Switzerland and on elsewhere,
 * and the visitor's choice in the notice overrides that everywhere. */
(function () {
  var KEY = "panchang-consent";
  function gtag() { window.dataLayer.push(arguments); }
  function choice() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function apply(v) {
    var s = v === "granted" ? "granted" : "denied";
    gtag("consent", "update", { analytics_storage: s, ad_storage: s, ad_user_data: s, ad_personalization: s });
  }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} apply(v); }

  function notice() {
    if (document.getElementById("consent")) return;
    var box = document.createElement("div");
    box.id = "consent";
    box.className = "consent";
    box.setAttribute("role", "region");
    box.setAttribute("aria-label", "Cookie notice");
    box.innerHTML = '<p>We use cookies to count visits and see which pages help people, and later to show ads. ' +
      '<a href="' + (window.PANCHANG_BASE || "") + '/privacy.html">Privacy policy</a></p>' +
      '<div class="consent-actions"><button type="button" class="btn btn--primary" data-v="granted">OK</button>' +
      '<button type="button" class="btn" data-v="denied">No thanks</button></div>';
    box.addEventListener("click", function (e) {
      var v = e.target.getAttribute && e.target.getAttribute("data-v");
      if (!v) return;
      save(v);
      gtag("event", "consent_choice", { choice: v });
      box.remove();
    });
    document.body.appendChild(box);
  }
  window.PANCHANG_CONSENT = notice;

  var c = choice();
  if (c) apply(c);
  else document.addEventListener("DOMContentLoaded", notice);

  function ev(name, params) { gtag("event", name, params || {}); }
  var path = location.pathname;

  document.addEventListener("DOMContentLoaded", function () {
    var pick = document.getElementById("citypick");
    if (pick) pick.addEventListener("change", function () {
      ev("city_select", { city: pick.value, from_page: path });
    });
    ["prev", "now", "next"].forEach(function (id) {
      var b = document.getElementById(id);
      if (b) b.addEventListener("click", function () { ev("day_nav", { direction: id }); });
    });
    // engagement hooks on the date leaf (rendered by app.js, so listen on the document)
    document.addEventListener("click", function (e) {
      var el = e.target.closest && e.target.closest("[data-ev]");
      if (!el) return;
      var city = (location.pathname.match(/\/([a-z]+(?:-[a-z]+)*-[a-z]{2})\//) || [])[1] || "home";
      ev(el.getAttribute("data-ev"), { city: city, kind: el.getAttribute("data-kind") || undefined, from_page: path });
    });
    var leafLink = document.getElementById("leaf-link");
    if (leafLink) leafLink.addEventListener("click", function () { ev("open_city_from_home"); });
  });

  // Scroll depth at 25/50/75/100 percent, and a guide counts as read at 75 percent or 60 seconds on the page.
  var marks = [25, 50, 75, 100], sent = {}, guide = /\/guides\/[^/]+/.test(path) && !/\/guides\/(index\.html)?$/.test(path);
  var guideSent = false;
  function guideRead(how) {
    if (!guide || guideSent) return;
    guideSent = true;
    ev("guide_read", { guide: path.replace(/^.*\/guides\//, "").replace(/\.html$/, ""), trigger: how });
  }
  function onScroll() {
    var h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    var pct = max <= 0 ? 100 : Math.round((h.scrollTop || document.body.scrollTop) / max * 100);
    marks.forEach(function (m) {
      if (pct >= m && !sent[m]) { sent[m] = true; ev("scroll_depth", { percent: m }); }
    });
    if (pct >= 75) guideRead("scroll");
  }
  var t;
  window.addEventListener("scroll", function () { clearTimeout(t); t = setTimeout(onScroll, 200); }, { passive: true });
  if (guide) setTimeout(function () { if (document.visibilityState === "visible") guideRead("time"); }, 60000);
})();
