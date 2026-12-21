/* Service worker: Ekadashi and festival notifications worked out on the phone itself, with no server and no sign-up.
 * The page sends the visitor's city; a periodic background sync (Chrome on Android, for an installed site) and each
 * visit check the city's data.json and notify once for tomorrow's or today's Ekadashi or festival.
 * It does not cache pages, so every deploy is seen at once. */
var STORE = "panchang-settings", KEY = "/__panchang/settings";

self.addEventListener("install", function () { self.skipWaiting(); });
self.addEventListener("activate", function (e) { e.waitUntil(migrate().then(function () { return self.clients.claim(); })); });

function load() {
  return caches.open(STORE).then(function (c) { return c.match(KEY); })
    .then(function (r) { return r ? r.json() : null; });
}
function save(s) {
  return caches.open(STORE).then(function (c) {
    return c.put(KEY, new Response(JSON.stringify(s), { headers: { "content-type": "application/json" } }));
  });
}
// Until December 2026 Telugu lived at the root and English under /english: move a saved city to its language's new address once.
function migrate() {
  return load().then(function (s) {
    if (!s || s.moved || typeof s.base !== "string") return;
    if (/\/english$/.test(s.base)) s.base = s.base.replace(/\/english$/, "");
    else if (!/\/(telugu|kannada|tamil|malayalam|hindi|gujarati)$/.test(s.base)) s.base += "/telugu";
    s.moved = true;
    return save(s);
  }).catch(function () {});
}
function todayIn(tz) {
  return new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
}
function check() {
  return load().then(function (s) {
    if (!s || !s.on || self.Notification && Notification.permission !== "granted") return;
    return fetch(s.base + "/" + s.slug + "/data.json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (data) {
      var t = todayIn(s.tz), i = -1;
      for (var k = 0; k < data.length; k++) if (data[k].date === t) { i = k; break; }
      if (i < 0) return;
      var jobs = [];
      [[i, "Today"], [i + 1, "Tomorrow"]].forEach(function (p) {
        var d = data[p[0]];
        if (!d) return;
        d.events.forEach(function (e) {
          if (e.kind === "vrat") return;
          var id = d.date + ":" + e.en;
          s.sent = s.sent || [];
          if (s.sent.indexOf(id) >= 0) return;
          s.sent.push(id);
          var body = (e.kind === "ekadashi" ? e.en : e.te + " · " + e.en) + ", " + new Date(d.date + "T12:00:00").toLocaleDateString("en-US", { weekday: "long", month: "short", day: "numeric" }) +
            ", in " + s.name + ". Tap for the day’s times.";
          jobs.push(self.registration.showNotification(p[1] + ": " + (e.kind === "ekadashi" ? "Ekadashi" : e.en), {
            body: body, tag: id, icon: self.registration.scope + "icons/icon-192.png", badge: self.registration.scope + "icons/icon-192.png",
            data: { url: s.base + "/" + s.slug + "/?utm_source=notification" }
          }));
        });
      });
      s.sent = s.sent.slice(-40);
      return save(s).then(function () { return Promise.all(jobs); });
    });
  }).catch(function () {});
}

self.addEventListener("message", function (e) {
  var m = e.data || {};
  if (m.type === "city") e.waitUntil(load().then(function (s) {
    s = s || {};
    s.base = m.base; s.slug = m.slug; s.tz = m.tz; s.name = m.name; s.moved = true;
    if (typeof m.on === "boolean") s.on = m.on;
    return save(s);
  }).then(check));
});
self.addEventListener("periodicsync", function (e) { if (e.tag === "panchang-reminders") e.waitUntil(check()); });
self.addEventListener("notificationclick", function (e) {
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || "/";
  e.waitUntil(self.clients.matchAll({ type: "window" }).then(function (list) {
    for (var k = 0; k < list.length; k++) if ("focus" in list[k]) { list[k].navigate(url); return list[k].focus(); }
    return self.clients.openWindow(url);
  }));
});
