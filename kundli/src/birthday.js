/* The Hindu birthday page (templates/hindu_birthday.html): the birth tithi, and the next day it is kept in the visitor's city.
 * Birth details stay in this page: nothing here sends or stores them. Dates: {city}/tithi-days.json (engine/tithidays.py)
 * and {city}/star-days.json (engine/stardays.py). Build with `npm run build:birthday`. */
import { fromWall, moonAt, signOf, star, sunAt } from "./astro.js";
import { elongation, lunarDay } from "./lunar.js";
import { moonFace, moonRing } from "./moonring.js";
import { placeBox } from "./places.js";

const $ = (id) => document.getElementById(id);
const K = JSON.parse($("bd-data").textContent);
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const CAL = { ml: "Kerala calendar", ta: "Tamil calendar" };
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
const files = {};
const file = (path) => (files[path] ||= fetch(`${K.root}/${path}`).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).catch((e) => { delete files[path]; throw e; }));
let slug = null, born = null, turn = 0;

/* ---------------------------------------------------------------- names and dates */
/* A purnimanta calendar names the dark half one month ahead, but an extra month has one name throughout. So for a birth in its
 * dark half, the regular month of that name has the dark half one lunar month earlier than in an amanta calendar. */
const dark = (t) => K.purnimanta && t.tithi >= 15;
const monthOf = (t) => (t.month + (dark(t) && !t.adhika ? 1 : 0)) % 12;
const keptIn = (t) => (t.month + (dark(t) && t.adhika ? 11 : 0)) % 12;
function tithiEn(t) {
  const m = (t.adhika ? "Adhika " : "") + K.monthsEn[monthOf(t)];
  return t.tithi === 14 ? `${m} Purnima` : t.tithi === 29 ? `${m} Amavasya` : `${m} ${t.tithi < 15 ? "Shukla" : "Krishna"} ${K.tithiEn[t.tithi % 15]}`;
}
function tithiOwn(t) {
  if (!K.months) return "";
  const m = (t.adhika ? K.adhika + " " : "") + K.months[monthOf(t)];
  return t.tithi === 14 ? `${m} ${K.purnima}` : t.tithi === 29 ? `${m} ${K.amavasya}` : `${m} ${t.tithi < 15 ? K.pk.Shukla : K.pk.Krishna} ${K.tithi[t.tithi % 15]}`;
}
const at = (start, n) => new Date(Date.parse(start + "T12:00:00Z") + n * 864e5);
const iso = (d) => d.toISOString().slice(0, 10);
const say = (d, long) => d.toLocaleDateString("en-US", { timeZone: "UTC", weekday: long ? "long" : "short", month: long ? "long" : "short", day: "numeric", year: long ? "numeric" : undefined });
const today = (tz) => new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());

function byTithi(data, t, now) {
  const near = (rows, day) => rows.filter((r) => r[0] === keptIn(t) && r[1][t.tithi] != null).map((r) => [at(data.start, r[1][t.tithi]), t.tithi in r[2] ? at(data.start, r[2][t.tithi]) : null]).find(([d]) => (day ? Math.abs(d - day) < 5 * 864e5 : iso(d) >= now));
  const hit = near(data.days);
  if (!hit) return null;
  const home = near(K.indiaDays, hit[0]), notes = [];
  if (hit[1]) notes.push(`The tithi is still there at the next sunrise, so some families keep ${say(hit[1])}.`);
  if (home) notes.push(iso(home[0]) === iso(hit[0]) ? "Same date in India." : `${say(home[0])} in India.`);
  return { on: hit[0], notes };
}
function byStar(data, cal, nak, sign, now) {
  const row = data[cal].find((r) => r[0] === sign && iso(at(data.start, r[1][nak])) >= now);
  if (!row) return null;
  return { on: at(data.start, row[1][nak]), notes: nak in row[2] ? [`The star also comes on ${say(at(data.start, row[2][nak]))} that month.`] : [] };
}

/* ---------------------------------------------------------------- the results */
function answer(box, title, hit) {
  if (title) box.append(el("h3", "", title));
  if (!hit) { box.append(el("p", "", `We don’t have that date yet. Our dates run to January ${K.year + 1}.`)); return; }
  box.append(el("p", "sb-date", say(hit.on, true)));
  if (hit.notes.length) box.append(el("p", "", hit.notes.join(" ")));
}
function heading(t) {
  const h = el("p", "bd-tithi"), own = tithiOwn(t);
  if (own) { const s = el("span", "", own); s.lang = K.code; h.append(s, el("small", "", tithiEn(t))); } else h.textContent = tithiEn(t);
  return h;
}
async function show() {
  const box = $("bd-result");
  if (!born) return;
  box.hidden = false;
  const mine = ++turn, place = slug && K.cities[slug][0].split(" (")[0], lines = [];
  let data = null, stars = null;
  if (slug) {
    try { [data, stars] = await Promise.all([file(`${slug}/tithi-days.json`), K.starCals.length ? file(`${slug}/star-days.json`) : null]); } catch (e) { /* said below */ }
    if (mine !== turn) return;
  }
  const now = slug && today(K.cities[slug][1]), one = born.tithis.length === 1, sheet = document.createDocumentFragment();
  const t1 = el("section", "sheet sb-result");
  t1.append(el("h2", "", one ? "Your birth tithi" : "Your birth tithi is one of these"));
  if (!one) t1.append(el("p", "", "The tithi changed on the day you were born, so the time decides. Even “morning” or “evening” can settle it."));
  for (const t of born.tithis) {
    t1.append(heading(t));
    if (!K.purnimanta && t.tithi >= 15 && !t.adhika) t1.append(el("p", "sub", `North Indian calendars call this month ${K.monthsEn[(t.month + 1) % 12]}.`));
    if (t.adhika) t1.append(el("p", "", `You were born in an extra month (Adhika Masa), which comes about every third year. The birthday is usually kept in the regular ${K.monthsEn[monthOf(t)]}, as shown here. Some families also mark it when the extra month returns.`));
    if (data) {
      const hit = byTithi(data, t, now);
      answer(t1, `Next birthday by tithi in ${place}`, hit);
      if (hit && one) lines.push(`By tithi (${tithiEn(t)}): ${say(hit.on, true)}`);
    }
  }
  if (born.near) t1.append(el("p", "", "The tithi changes within 5 minutes of this time, so check the birth time."));
  if (!slug) t1.append(el("p", "bd-next", "Now choose the city you live in at the top of the page to see the date."));
  else if (!data) t1.append(el("p", "bd-next", "The dates did not load. Check your connection and press the button again."));
  sheet.append(t1);
  if (K.starCals.length) {
    const s = el("section", "sheet sb-result");
    s.append(el("h2", "", "Your birth star"));
    s.append(el("p", "bd-tithi", born.stars.map((n) => K.stars[n]).join(" or ")));
    if (born.stars.length > 1) s.append(el("p", "", "The Moon changed star that day, so the birth time decides."));
    else if (stars) {
      const hits = K.starCals.map((c) => [c, byStar(stars, c, born.stars[0], born.sign, now)]), same = hits.every(([, h]) => h && hits[0][1] && iso(h.on) === iso(hits[0][1].on));
      if (same) answer(s, `Next star birthday in ${place}`, hits[0][1]);
      else { s.append(el("h3", "", `Next star birthday in ${place}`)); hits.forEach(([c, h]) => answer(s, CAL[c], h)); }
      if (hits[0][1]) lines.push(`By birth star (${K.stars[born.stars[0]]}): ${[...new Set(hits.filter(([, h]) => h).map(([, h]) => say(h.on, true)))].join(" or ")}`);
      const p = el("p", "sub", "Malayali and Tamil families usually keep this one. "), a = el("a", "", "How star birthdays work");
      a.href = K.url.replace("hindu-birthday", "star-birthday"); p.append(a); s.append(p);
    }
    if (K.code === "en") sheet.append(s); else sheet.prepend(s);
  }
  if (lines.length) {
    const p = el("p", "share"), a = el("a", "btn btn--wa", "Send on WhatsApp");
    a.href = "https://wa.me/?text=" + encodeURIComponent(`Next Hindu birthday in ${place}\n${lines.join("\n")}\n\nFind yours: ${K.url}?utm_source=whatsapp&utm_medium=share`);
    a.target = "_blank"; a.rel = "noopener"; p.append(a); sheet.append(p);
  }
  box.replaceChildren(sheet);
}

/* ---------------------------------------------------------------- the Moon ring */
const TH = (n) => n + (n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th");
function phase(n) {
  const en = n === 14 ? "Purnima" : n === 29 ? "Amavasya" : `${n < 15 ? "Shukla" : "Krishna"} ${K.tithiEn[n % 15]}`;
  const own = !K.months ? "" : n === 14 ? K.purnima : n === 29 ? K.amavasya : `${n < 15 ? K.pk.Shukla : K.pk.Krishna} ${K.tithi[n % 15]}`;
  return [en, own];
}
function drawMoon(lead, angle, tithis) { // tithis: only for a birth, which may have two when the time is unknown
  const now = Math.floor(angle / 12), name = $("bd-moon-name");
  $("bd-moon").replaceChildren(moonRing(angle, tithis || [now]));
  $("bd-moon-face").replaceChildren(moonFace(angle, !!(born && born.south)));
  $("bd-moon-lead").textContent = lead;
  name.replaceChildren();
  (tithis || [now]).forEach((n, i) => {
    const [en, own] = phase(n);
    name.append(i ? " or " : "", en);
    if (own) { const s = el("span", "", own); s.lang = K.code; name.append(" ", s); }
  });
  $("bd-moon-text").textContent = `${tithis && tithis.length > 1 ? "At midday the" : "The"} Moon ${tithis ? "was" : "is"} ${Math.round(angle)}° ahead of the Sun, in the ${TH(now + 1)} of 30 steps. ${Math.round((1 - Math.cos((angle * Math.PI) / 180)) * 50)}% of its face ${tithis ? "was" : "is"} lit.`;
  $("bd-moon-step").value = now + 1;
  $("bd-moon-step").setAttribute("aria-valuetext", phase(now)[0]);
}
function moon() {
  $("bd-moon-back").hidden = true;
  if (born) drawMoon(born.tithis.length > 1 ? "The day you were born" : "When you were born", born.angle, born.tithis.map((t) => t.tithi));
  else drawMoon("The sky right now", elongation(Date.now()));
}
$("bd-moon-step").addEventListener("input", (e) => {
  drawMoon(`Tithi ${e.target.value} of 30`, e.target.value * 12 - 6);
  $("bd-moon-back").textContent = born ? "Back to your birth" : "Back to the sky now";
  $("bd-moon-back").hidden = false;
});
$("bd-moon-back").addEventListener("click", () => { moon(); $("bd-moon-step").focus(); });

/* ---------------------------------------------------------------- the form */
const FIELD = { date: "kc-y", time: "kc-t", place: "kc-place" };
function fail(field, msg) {
  $("kc-e-" + field).textContent = msg;
  if (msg) $(FIELD[field]).setAttribute("aria-invalid", "true"); else $(FIELD[field]).removeAttribute("aria-invalid");
}
const birthplace = placeBox($("kc-place"), $("kc-options"), K.places, (msg) => fail("place", msg));
$("kc-unknown").addEventListener("change", (e) => { $("kc-t").disabled = e.target.checked; fail("time", ""); });
$("kc-form").addEventListener("submit", (e) => {
  e.preventDefault();
  const d = +$("kc-d").value, mo = +$("kc-m").value, y = +$("kc-y").value, known = !$("kc-unknown").checked, time = $("kc-t").value, p = birthplace();
  const real = new Date(Date.UTC(y, mo - 1, d));
  const wrong = {
    date: !d || !mo || !y ? "Enter the day, month and year of birth." : y < 1900 ? "This works for births from 1900 on." : real > new Date() ? "This date is in the future."
      : real.getUTCDate() !== d ? `${MONTHS[mo - 1]} ${y} has no day ${d}.` : "",
    time: known && !time ? "Enter the birth time, or tick the box below if you don’t know it." : "",
    place: p ? "" : $("kc-place").value.trim() ? "Pick the birthplace from the list." : "Enter the city or town of birth.",
  };
  Object.keys(wrong).forEach((f) => fail(f, wrong[f]));
  const first = Object.keys(wrong).find((f) => wrong[f]);
  if (first) { $(first === "date" ? (!d ? "kc-d" : !mo ? "kc-m" : "kc-y") : FIELD[first]).focus(); return; }
  const [h, mi] = known ? time.split(":").map(Number) : [0, 0], start = fromWall(y, mo, d, h, mi, p.tz).ms;
  const moments = known ? [start] : [0, 6, 12, 18, 23.98].map((n) => start + n * 36e5), key = (t) => `${t.month}-${t.adhika}-${t.tithi}`, seen = {};
  const tithis = moments.map(lunarDay).filter((t) => !seen[key(t)] && (seen[key(t)] = true));
  born = {
    tithis, stars: [...new Set(moments.map((ms) => star(moonAt(new Date(ms))).nak))],
    sign: signOf(sunAt(new Date(fromWall(y, mo, d, 13, 0, p.tz).ms))), // the solar month: the Sun's sign early that afternoon
    angle: elongation(moments[known ? 0 : 2]), south: p.lat < 0,
    near: known && [-5, 5].some((m) => lunarDay(start + m * 6e4).tithi !== tithis[0].tithi),
  };
  moon();
  show().then(() => $("bd-result").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }));
  if (window.gtag) window.gtag("event", "hindu_birthday", { kind: K.code, time_known: known ? "yes" : "no" }); // never birth details
});
moon();
window.PANCHANG.follow(K.cities, 1, () => { slug = $("citypick").value; show(); });
