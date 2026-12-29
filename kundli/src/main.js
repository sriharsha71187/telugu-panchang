/* The birth chart page: the form, the results, and the 3D stage (scene.js, loaded after the page is readable).
 * Birth details stay in this page: nothing here sends or stores them. */
import { chart, dashas, fromWall, lagnaAt, moonAt, offsetAt, signOf, spread, star, vara, wallAt } from "./astro.js";
import { lamps } from "./lamps.js";
import { ring, wheel } from "./shape.js";
import { flat } from "./flat.js";

const $ = (id) => document.getElementById(id);
const K = JSON.parse($("kc-data").textContent);
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const STYLE_KEY = "panchang-chart-style";
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const native = K.code !== "en";
const ORD = ["", "1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"];

const el = (tag, cls, ...kids) => { const e = document.createElement(tag); if (cls) e.className = cls; e.append(...kids.filter((k) => k != null)); return e; };
const own = (s) => { const e = el("span", "", s); e.lang = K.code; return e; };
const ev = (name, data) => { if (window.gtag) window.gtag("event", name, data || {}); }; // never birth details
const dm = (deg) => { const m = Math.floor(deg * 60 + 1e-6); return Math.floor(m / 60) + "°" + String(m % 60).padStart(2, "0") + "′"; };
const planetName = (id) => { const p = K.planets[id]; return native ? `${p.name} (${p.en})` : `${p.en} (${p.sa})`; };
const signName = (i) => (native ? `${K.signs[i]} (${K.signsEn[i]})` : `${K.signsEn[i]} (${K.signsWest[i]})`);
const starName = (i) => (native ? `${K.naks[i]} (${K.naksEn[i]})` : K.naksEn[i]);
const clock = (w) => `${w.h % 12 || 12}:${String(w.mi).padStart(2, "0")} ${w.h < 12 ? "AM" : "PM"}`;
const day = (w) => `${w.d} ${MONTHS[w.mo - 1]} ${w.y}`;

let style = K.style, view = "sky", scene = null, now = null, picked = null;
try { const s = localStorage.getItem(STYLE_KEY); if (s === "south" || s === "north") style = s; } catch (e) { /* private browsing */ }

/* ---------------------------------------------------------------- the stage */
function words(c) {
  const planets = {};
  c.grahas.forEach((g) => { planets[g.id] = { name: native ? K.planets[g.id].name : K.planets[g.id].en, short: K.planets[g.id].short, full: `${planetName(g.id)}, ${signName(g.sign)}` }; });
  return { planets, signs: K.signs, lagna: K.lagna, houses: ORD, middle: now.middle };
}
function caption() {
  $("kc-title").textContent = view === "sky" ? now.title : now.chartTitle;
  $("kc-hint").textContent = { sky: now.c.timeKnown ? "The belt is the zodiac. Planets below the brown ground had set or not yet risen. Drag to look around." : "Drawn for noon, because no birth time was given. Drag to look around.",
    south: "South Indian style: each sign keeps its square, and the lagna square is shaded.", north: "North Indian style: the first house is the top diamond, and the numbers are the signs (1 is Mesha)." }[view];
  if (view !== "sky" && !now.c.timeKnown) $("kc-hint").textContent += " Houses are counted from the Moon, because no birth time was given.";
}
function setView(v, from) {
  view = v;
  document.querySelectorAll("#kc-views button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.view === v));
  if (v !== "sky") {
    style = v;
    if (from === "tap") try { localStorage.setItem(STYLE_KEY, v); } catch (e) { /* fine */ }
    drawFlat();
  }
  caption();
}
function drawFlat() { $("kc-flat").replaceChildren(flat(now.c, words(now.c), style)); }

function pick(id) {
  picked = id && id !== picked ? id : null;
  scene?.pick(picked ? [picked] : []);
  document.querySelectorAll("[data-graha]").forEach((r) => r.classList.toggle("is-on", r.dataset.graha === picked));
  const box = $("kc-pick");
  box.hidden = step != null && !picked;
  if (!picked) { box.textContent = "Tap a planet to read where it stands."; return; }
  const g = now.c.by[picked];
  box.replaceChildren(el("b", "", planetName(picked)), ` ${dm(g.deg)} in ${signName(g.sign)}. ${starName(g.nak)}, pada ${g.pada}. `
    + (now.c.timeKnown ? `${ORD[g.house]} house from the lagna.` : `${ORD[g.house]} from the Moon.`) + (g.retro ? " Retrograde (R): seen from Earth it was moving backwards." : "")
    + (picked === "rahu" || picked === "ketu" ? " Not a body in the sky, but one of the two points where the Moon’s path crosses the Sun’s." : ""));
}

async function stage() {
  try {
    const { create } = await import("./scene.js");
    if (document.fonts) await Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 1500))]);
    scene = create($("kc-stage"), { base: K.base, still, onPick: pick, onView: (v) => setView(v) });
    $("kc-stage").classList.add("is-ready");
    scene.show(now.c, words(now.c), view, true);
    document.querySelectorAll("[data-lesson]").forEach((b) => { b.hidden = false; });
  } catch (e) { // no WebGL: the flat chart takes the stage's place
    document.body.classList.add("kc-no3d");
    if (view === "sky") setView(style);
    console.warn("3D view unavailable:", e);
  }
}

/* ---------------------------------------------------------------- the lesson: how a kundli is made
 * The words are the numbered list lower on the page; the 3D view acts them out with the chart on show. */
let step = null;
const NORMAL = [-1.2, 0.36], EAST = [-Math.PI / 2, 0.2]; // looking east, the rising sign is straight ahead
const STEPS = [
  { look: NORMAL, line: () => `${now.when}, ${now.place.name} (${coord(now.place.lat, "N", "S")}, ${coord(now.place.lon, "E", "W")}).` },
  { look: NORMAL, belt: 1, line: () => `This is how the belt ${was()} tilted over ${now.place.name}.` },
  { look: EAST, belt: 1, lagna: 1, east: 1, line: (c) => (c.lagna ? `${signName(c.lagna.sign)} ${was()} rising, ${dm(c.lagna.deg)} into the sign.` : "No birth time was given, so the lagna can’t be found.") },
  { look: NORMAL, belt: 1, lagna: 1, grahas: 1, line: (c) => c.grahas.map((g) => `${K.planets[g.id].en} in ${K.signsEn[g.sign]}`).join(", ") + "." },
  { board: 1, belt: 1, lagna: 1, grahas: 1, drop: 1, line: (c) => { const m = c.by.moon.sign; return `The Moon is in ${signName(m)}, so it goes into the ${K.signsEn[m]} box${style === "north" ? `, marked ${m + 1}` : ""}.`; } },
  { board: 1, belt: 1, lagna: 1, grahas: 1, houses: 1, line: (c) => (c.lagna ? `${signName(c.lagna.sign)} is the 1st house, and the Moon is in the ${ORD[c.by.moon.house]}.${tags()}` : `Without a birth time, houses are counted from the Moon, so ${signName(c.by.moon.sign)} is the 1st.${tags()}`) },
  { board: 1, belt: 1, lagna: 1, grahas: 1, moon: 1, line: (c) => { const m = c.by.moon, lord = planetName(dashas(m.lon, c.date)[0].lord);
    return `The Moon is ${dm(m.deg)} into ${K.signsEn[m.sign]}, which is ${starName(m.nak)}, pada ${m.pada}. ` + (!now.birth ? `A child born now would begin in the ${lord} mahadasha.` : c.timeKnown ? `Life began in the ${lord} mahadasha.` : "This is for noon, because no birth time was given."); } },
];
const was = () => (now.birth ? "was" : "is");
const tags = () => (style === "north" ? " The red tags number the houses." : "");
const coord = (x, plus, minus) => `${Math.abs(x).toFixed(1)}° ${x < 0 ? minus : plus}`;

/* One short line over the 3D view for whatever is moving: a rasi, a graha, a house, or the sky turning */
function say({ sign, hours, graha, house }) {
  const s = STEPS[step], g = graha && now.c.by[graha], name = graha && (native ? K.planets[graha].name : K.planets[graha].en);
  if (graha) return s.board ? `${name} goes to ${K.signs[g.sign]}` : `${name} in ${K.signs[g.sign]}`;
  if (house) return `${ORD[house]}: ${$("kc-houses").children[house - 1].lastElementChild.textContent}`;
  if (s.east && sign != null) return `${clock(wallAt(+now.c.date + hours * 36e5, now.place.tz))}: ${K.signs[sign]} rising`;
  if (step === 1) return sign != null ? `${sign + 1}. ${K.signs[sign]}` : "12 rasis × 30° = 360°";
  return "";
}
function rising(hours) {
  const lon = lagnaAt(new Date(+now.c.date + hours * 36e5), now.place.lat, now.place.lon);
  return { lon, sign: signOf(lon) };
}

function teach(i) {
  const s = STEPS[i], li = $("kc-steps").children[i], last = i === STEPS.length - 1;
  step = i;
  document.body.classList.add("kc-teaching");
  pick(null);
  if (s.board ? view === "sky" : view !== "sky") setView(s.board ? style : "sky");
  scene.teach({ ...s, view, say, rising });
  scene.pick(s.moon ? ["moon"] : []);
  $("kc-lesson").hidden = false;
  $("kc-l-count").textContent = `Step ${i + 1} of ${STEPS.length}`;
  $("kc-l-text").replaceChildren(el("h2", "", li.querySelector("h3").textContent), el("p", "", li.querySelector("p").textContent),
    el("p", "kc-l-own", el("b", "", now.birth ? "In this chart: " : `Over ${now.place.name} now: `), s.line(now.c)));
  $("kc-l-back").disabled = !i;
  $("kc-l-next").textContent = !last ? "Next" : now.birth ? "Finish" : "Make my chart";
  $("kc-l-swap").hidden = !s.board;
  $("kc-l-swap").textContent = `Show it in ${style === "south" ? "North" : "South"} Indian style`;
}
function endLesson() {
  if (step == null) return;
  step = null;
  document.body.classList.remove("kc-teaching");
  $("kc-lesson").hidden = true;
  scene.teach(null);
  pick(null);
}
document.querySelectorAll("[data-lesson]").forEach((b) => b.addEventListener("click", () => {
  teach(0);
  $("kc-view").scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
  $("kc-l-next").focus({ preventScroll: true });
  ev("birth_chart_lesson", { kind: "start" });
}));
$("kc-l-back").addEventListener("click", () => { teach(step - 1); if (!step) $("kc-l-next").focus({ preventScroll: true }); });
$("kc-l-next").addEventListener("click", () => {
  if (step < STEPS.length - 1) { teach(step + 1); return; }
  ev("birth_chart_lesson", { kind: "finish" });
  endLesson();
  if (now.birth) $("kc-start").focus({ preventScroll: true });
  else { $("kc-form").scrollIntoView({ behavior: still ? "auto" : "smooth", block: "center" }); $("kc-d").focus({ preventScroll: true }); }
});
$("kc-l-swap").addEventListener("click", () => { setView(style === "south" ? "north" : "south", "tap"); teach(step); });
$("kc-l-leave").addEventListener("click", () => { endLesson(); $("kc-start").focus({ preventScroll: true }); });

/* ---------------------------------------------------------------- places */
let places = null, chosen = null, options = [], active = -1;
const plain = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
const country = (() => { let d; try { d = new Intl.DisplayNames(["en"], { type: "region" }); } catch (e) { /* old browser */ } return (c) => (d ? d.of(c) : c); })();
let fetching = null;
function loadPlaces() {
  return (fetching ||= fetch(K.base + "places.json?v=" + K.v).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
    places = d.places.map(([name, st, cc, lat, lon, tz, also]) => ({ name, lat, lon, tz: d.zones[tz], where: [d.states[st], country(cc)].filter((x) => x && x !== name).join(", "),
      keys: [plain(name), ...(also ? plain(also).split(", ") : [])] }));
  }).catch((e) => { fetching = null; throw e; }));
}
function search(q) {
  const [head, ...rest] = plain(q).split(",").map((s) => s.trim());
  if (head.length < 2) return [];
  const tail = rest.join(" "), a = [], b = [], c = [];
  for (const p of places) {
    if (tail && !plain(p.where).includes(tail)) continue;
    if (p.keys.some((k) => k === head)) a.push(p);
    else if (p.keys.some((k) => k.startsWith(head))) b.push(p);
    else if (p.keys.some((k) => k.includes(" " + head))) c.push(p);
  }
  return [...a, ...b, ...c].slice(0, 7);
}
const box = $("kc-place"), list = $("kc-options");
function mark(i) {
  active = i;
  [...list.children].forEach((li, j) => li.setAttribute("aria-selected", j === i));
  if (i >= 0) box.setAttribute("aria-activedescendant", "kc-o" + i); else box.removeAttribute("aria-activedescendant");
}
function close() { list.hidden = true; box.setAttribute("aria-expanded", "false"); mark(-1); }
function choose(p) { chosen = p; box.value = `${p.name}, ${p.where}`; fail("place", ""); close(); }
async function suggest() {
  chosen = null;
  try { await loadPlaces(); } catch (e) { fail("place", "The list of places did not load. Check your connection and type again."); return; }
  options = search(box.value);
  list.replaceChildren(...options.map((p, i) => {
    const li = el("li", "", el("b", "", p.name), el("span", "", p.where));
    li.id = "kc-o" + i;
    li.setAttribute("role", "option");
    li.addEventListener("pointerdown", (e) => { e.preventDefault(); choose(p); });
    return li;
  }));
  const none = !options.length && box.value.trim().length > 2;
  fail("place", none ? "No match. Try the nearest larger town: 25 km away makes almost no difference to the chart." : "");
  list.hidden = !options.length;
  box.setAttribute("aria-expanded", String(!!options.length));
  mark(options.length ? 0 : -1);
}
box.addEventListener("focus", () => { loadPlaces().catch(() => {}); });
box.addEventListener("input", suggest);
box.addEventListener("blur", () => { if (!chosen && options.length && options[0].keys.includes(plain(box.value))) choose(options[0]); close(); });
box.addEventListener("keydown", (e) => {
  if (list.hidden) return;
  if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); mark((active + (e.key === "ArrowDown" ? 1 : options.length - 1)) % options.length); }
  if (e.key === "Enter" && active >= 0) { e.preventDefault(); choose(options[active]); }
  if (e.key === "Escape") close();
});

/* ---------------------------------------------------------------- the form */
function fail(field, msg) {
  $("kc-e-" + field).textContent = msg;
  const input = { place: box, date: $("kc-y"), time: $("kc-t") }[field];
  if (msg) input.setAttribute("aria-invalid", "true"); else input.removeAttribute("aria-invalid");
}
$("kc-unknown").addEventListener("change", (e) => { $("kc-t").disabled = e.target.checked; fail("time", ""); });

$("kc-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const d = +$("kc-d").value, mo = +$("kc-m").value, y = +$("kc-y").value, known = !$("kc-unknown").checked, time = $("kc-t").value;
  const real = new Date(Date.UTC(y, mo - 1, d)), today = new Date();
  let bad = null;
  const check = (field, wrong, msg, focus) => { fail(field, wrong ? msg : ""); if (wrong && !bad) bad = focus; };
  check("date", !d || !mo || !y, "Enter the day, month and year of birth.", !d ? $("kc-d") : !mo ? $("kc-m") : $("kc-y"));
  if (!$("kc-e-date").textContent) check("date", y < 1900 || real > today || real.getUTCDate() !== d, y < 1900 ? "The chart covers births from 1900 on." : real > today ? "This date is in the future." : `${MONTHS[mo - 1]} ${y} has no day ${d}.`, $("kc-y"));
  check("time", known && !time, "Enter the birth time, or tick the box below if you don’t know it.", $("kc-t"));
  if (!chosen && box.value.trim() && places) { const hit = search(box.value)[0]; if (hit && hit.keys.includes(plain(box.value.split(",")[0]))) choose(hit); }
  check("place", !chosen, box.value.trim() ? "Pick the birthplace from the list." : "Enter the city or town of birth.", box);
  if (bad) { bad.focus(); return; }
  const [h, mi] = known ? time.split(":").map(Number) : [12, 0];
  make({ y, mo, d, h, mi, known, place: chosen });
});

function make(b) {
  endLesson();
  const p = b.place, at = fromWall(b.y, b.mo, b.d, b.h, b.mi, p.tz), c = chart(new Date(at.ms), p.lat, p.lon, b.known);
  const moon = c.by.moon, when = day(b) + (b.known ? ", " + clock(b) : "");
  now = { c, birth: b, at, place: p, when, title: `The sky over ${p.name}, ${when}`, chartTitle: `${K.pageName}: ${p.name}, ${when}`, middle: [K.pageName, when, p.name, `${K.naks[moon.nak]}, pada ${moon.pada}`] };
  if (!b.known) now.middle[3] = K.signs[moon.sign];
  picked = null;
  results();
  pick(null);
  drawFlat();
  if (scene) { scene.pick([]); scene.show(c, words(c), style); caption(); } else setView(style);
  $("kc-results").hidden = false;
  $("kc-top").scrollIntoView({ behavior: still ? "auto" : "smooth", block: "start" });
  ev("birth_chart_made", { style, time_known: b.known ? "yes" : "no", kind: K.code });
}

/* ---------------------------------------------------------------- the results */
function results() {
  const { c, birth: b, at } = now, moon = c.by.moon, p = b.place;
  const tithi = c.tithi % 15 === 14 ? (c.tithi === 14 ? K.purnima : K.amavasya) : `${K.tithi[c.tithi % 15]}, ${c.tithi < 15 ? K.pk.Shukla : K.pk.Krishna}`;
  const weekday = K.vara[vara(at.ms, p.tz, p.lat, p.lon)];
  const warn = [];

  /* Everything a sankalpam or a puja needs, in the words a priest uses */
  const rows = [];
  if (b.known) {
    rows.push(["Janma nakshatra", `${starName(moon.nak)}, pada ${moon.pada}`], ["Janma rasi (Moon sign)", signName(moon.sign)], ["Lagna (rising sign)", `${signName(c.lagna.sign)}, ${dm(c.lagna.deg)}`], ["Tithi", tithi], ["Weekday", weekday]);
    const near = [-5, 5].map((m) => lagnaAt(new Date(at.ms + m * 6e4), p.lat, p.lon)).map(signOf).find((s) => s !== c.lagna.sign);
    if (near != null) warn.push(`The lagna changes between ${signName(c.lagna.sign)} and ${signName(near)} within 5 minutes of this time, so check the birth time before relying on it.`);
    const other = [-5, 5].map((m) => star(moonAt(new Date(at.ms + m * 6e4))).nak).find((n) => n !== moon.nak);
    if (other != null) warn.push(`The nakshatra changes between ${starName(moon.nak)} and ${starName(other)} within 5 minutes of this time.`);
  } else {
    const a = fromWall(b.y, b.mo, b.d, 0, 0, p.tz).ms, m0 = moonAt(new Date(a)), m1 = moonAt(new Date(a + 864e5 - 6e4)), s0 = star(m0).nak, s1 = star(m1).nak, r0 = signOf(m0), r1 = signOf(m1);
    const span = (x, y, f) => { const out = [f(x)]; for (let i = x; i !== y;) { i = (i + 1) % (f === starName ? 27 : 12); out.push(f(i)); } return out.join(" or "); };
    rows.push(["Janma nakshatra", span(s0, s1, starName)], ["Janma rasi (Moon sign)", span(r0, r1, signName)], ["Lagna (rising sign)", "Needs the birth time"]);
    if (s0 !== s1) warn.push("The Moon changed nakshatra that day, so the birth time decides which one is yours. Even “morning” or “evening” can settle it.");
  }
  if (at.note === "skipped") warn.push("The clocks went forward that night and skipped this time, so check the birth time.");
  if (at.note === "twice") warn.push("The clocks went back that night, so this time came twice. The chart uses the first.");
  $("kc-facts").replaceChildren(...rows.map(([k, v]) => el("div", "", el("dt", "", k), el("dd", "", v))));
  $("kc-warn").replaceChildren(...warn.map((w) => el("li", "", w)));
  $("kc-warn").hidden = !warn.length;
  starBirthday(rows[0][1].includes(" or ") ? null : moon.nak);
  const deity = rows[0][1].includes(" or ") ? null : K.deity[moon.nak];
  $("kc-deity").hidden = !deity;
  if (deity) $("kc-deity").firstElementChild.replaceChildren("The deity of ", el("b", "", starName(moon.nak)), " is ", el("b", "", deity[0]), `, ${deity[1]}. `);
  /* the first sound of a name goes by the pada, so it needs the birth time */
  const sounds = b.known ? [...new Set([-5, 0, 5].map((n) => star(moonAt(new Date(at.ms + n * 6e4)))).map((s) => K.syllable[s.nak][s.pada - 1]))] : [];
  $("kc-syllable").hidden = !sounds.length;
  if (sounds.length) $("kc-syllable").firstElementChild.replaceChildren("By custom, a name for this star and pada begins with ", el("b", "", sounds.join(" or ")), ". ");
  lampOf = deity ? [moon.nak, "Your birth star"] : null;
  burn();
  document.querySelectorAll("#kc-stars li").forEach((li, i) => li.classList.toggle("is-on", !!deity && i === moon.nak));
  const o = Math.abs(at.offset), zone = `UTC${at.offset < 0 ? "−" : "+"}${Math.floor(o / 60)}:${String(Math.floor(o % 60)).padStart(2, "0")}`;
  $("kc-used").textContent = `Worked out for ${p.name}, ${p.where}. Clocks there were at ${zone}${b.known ? "" : "; planets are shown for noon"}.`;
  now.text = [`Birth details${b.known ? "" : " (birth time not known)"}: ${day(b)}${b.known ? ", " + clock(b) : ""}, ${p.name}, ${p.where}`, ...rows.filter(([, v]) => v !== "Needs the birth time").map(([k, v]) => `${k}: ${v}`)].join("\n");
  $("kc-wa").href = "https://wa.me/?text=" + encodeURIComponent(`${now.text}\n\nMade at ${K.url}?utm_source=whatsapp&utm_medium=share`);

  $("kc-rows").replaceChildren(...[...(c.lagna ? [{ id: "lagna", ...c.lagna, house: 1 }] : []), ...c.grahas].map((g) => {
    const tr = el("tr");
    const who = el("th", "", g.id === "lagna" ? own(K.lagna) : native ? own(K.planets[g.id].name) : K.planets[g.id].en, el("small", "", g.id === "lagna" ? "Rising sign" : native ? K.planets[g.id].en : K.planets[g.id].sa));
    who.scope = "row";
    if (g.id !== "lagna") { tr.dataset.graha = g.id; tr.addEventListener("click", () => pick(g.id)); }
    tr.append(who, el("td", "", native ? own(K.signs[g.sign]) : K.signsEn[g.sign], el("small", "num", dm(g.deg) + (g.retro ? " R" : ""))), el("td", "", native ? own(K.naks[g.nak]) : K.naksEn[g.nak], el("small", "", "pada " + g.pada)), el("td", "num", String(g.house)));
    return tr;
  }));
  shape();
  $("kc-house").textContent = c.timeKnown ? "House" : "From Moon";
  dashaView(c, b, at);
}

/* The Sankhya yoga: the classical name for the number of rasis the seven grahas fill. It starts with the sky now and changes to
 * the visitor's chart; each of the seven buttons shows a real day with that shape. */
const EXAMPLES = ["1962-02-05", "2022-03-03", "2026-10-25", "2026-12-28", "2026-12-27", "2026-12-21", "2026-09-16"];
function drawShape(c, lead, ...after) {
  const seven = c.grahas.filter((g) => K.shapeOf.includes(g.id)), n = new Set(seven.map((g) => g.sign)).size, s = K.shapes[n - 1];
  $("kc-wheel").replaceChildren(wheel(seven.map((g) => ({ id: g.id, lon: g.lon, sign: g.sign, short: K.planets[g.id].short })), K.signs, K.code));
  $("kc-shape-lead").textContent = lead;
  $("kc-shape-name").replaceChildren(s[0], ...(s[1] ? [" ", own(s[1])] : []));
  $("kc-shape-text").replaceChildren(el("b", "", `${s[2][0].toUpperCase()}${s[2].slice(1)}. `), `The seven grahas stand in ${n} ${n === 1 ? "rasi" : "rasis"}. How common: ${s[3]}.`, ...after);
  document.querySelectorAll("#kc-shapes button").forEach((b, i) => b.setAttribute("aria-pressed", String(i === n - 1)));
}
/* the lamps of the 27 birth stars: the visitor's own star, or the one the Moon is with now */
let lampOf = null;
const light = lamps($("kc-lamps"), $("kc-lamp-say"), K.naksEn.map((name, i) => ({ name, native: native ? K.naks[i] : "", deity: K.deity[i] })), K.code, (n) => {
  light(n, lampOf && lampOf[0] === n ? lampOf[1] : `Star ${n + 1} of 27`);
  $("kc-lamp-back").textContent = lampOf ? "Back to your star" : "Back to the Moon’s star now";
  $("kc-lamp-back").hidden = false;
});
function burn() {
  const [n, lead] = lampOf || [star(moonAt(new Date())).nak, "The Moon is now with"];
  light(n, lead);
  $("kc-lamp-back").hidden = true;
}
$("kc-lamp-back").addEventListener("click", burn);

function shape() {
  const b = now.birth, day0 = b && !b.known ? fromWall(b.y, b.mo, b.d, 0, 0, b.place.tz).ms : null;
  const counts = day0 == null ? [] : [...new Set([0, 6, 12, 18, 23.98].map((h) => spread(new Date(day0 + h * 36e5))))];
  drawShape(now.c, b ? "Your chart is a" : "The sky right now is a", counts.length > 1 ? ` A planet changed rasi that day, so it could also be ${counts.filter((n) => n !== spread(now.c.date)).map((n) => K.shapes[n - 1][0]).join(" or ")}. The birth time decides.` : "");
  $("kc-shape-back").hidden = true;
  if (b) $("kc-shape-go").textContent = `Your chart’s shape: ${$("kc-shape-name").textContent}`;
}
document.querySelectorAll("#kc-shapes button").forEach((button, i) => {
  button.prepend(ring(i + 1));
  button.addEventListener("click", () => {
    const [y, m, d] = EXAMPLES[i].split("-").map(Number);
    drawShape(chart(new Date(Date.UTC(y, m - 1, d, 12)), 0, 0, false), `The sky on ${day({ y, mo: m, d })} was a`);
    $("kc-shape-back").hidden = false;
    $("kc-shape-back").textContent = now.birth ? "Back to your chart" : "Back to the sky now";
    ev("birth_chart_shape", { kind: K.shapes[i][0] });
  });
});
$("kc-shape-back").addEventListener("click", shape);

/* The link to the star birthday page takes the star and the solar month along in this tab only (static/star-birthday.js) */
function starBirthday(nak) {
  const box = $("kc-star");
  if (!box) return;
  box.hidden = nak == null;
  if (nak == null) return;
  const b = now.birth, p = b.place, noon = new Date(fromWall(b.y, b.mo, b.d, 13, 0, p.tz).ms), month = chart(noon, p.lat, p.lon, false).by.sun.sign;
  box.firstElementChild.onclick = () => { try { sessionStorage.setItem("panchang-star", JSON.stringify({ star: nak, month })); } catch (e) { /* the page still asks */ } };
}

function dashaView(c, b, at) {
  $("kc-dasha").hidden = !b.known;
  if (!b.known) return;
  const all = dashas(c.by.moon.lon, new Date(at.ms)), end = all[8].to, today = Date.now(), tz = b.place.tz;
  const my = (ms) => { const w = wallAt(ms, tz); return `${MONTHS[w.mo - 1]} ${w.y}`; };
  const age = (ms) => Math.floor((ms - at.ms) / (365.25 * 864e5) + 1e-6);
  const current = all.find((m) => today >= m.from && today < m.to), sub = current?.subs.find((s) => today >= s.from && today < s.to);
  $("kc-now").textContent = current ? `Now: ${planetName(current.lord)} mahadasha until ${my(current.to)}` + (sub ? `, with ${planetName(sub.lord)} antardasha until ${my(sub.to)}.` : ".") : "";
  const total = end - at.ms;
  $("kc-ribbon").replaceChildren(...all.map((m) => {
    const s = el("span", "g-" + m.lord + (m === current ? " is-now" : ""), (m.to - m.from) / total > 0.05 ? K.planets[m.lord].short : "");
    s.style.flexGrow = (m.to - m.from) / total * 1000;
    return s;
  }), ...(current ? [(() => { const i = el("i", ""); i.style.left = ((today - at.ms) / total) * 100 + "%"; return i; })()] : []));
  $("kc-periods").replaceChildren(...all.map((m) => {
    const d = el("details", m === current ? "is-now" : ""), a0 = age(m.from), a1 = age(m.to);
    d.append(el("summary", "", el("i", "g-" + m.lord), el("b", "", native ? own(K.planets[m.lord].name) : K.planets[m.lord].en), el("span", "num", `${my(m.from)} to ${my(m.to)}`), el("small", "", `age ${a0} to ${a1}`)),
      el("ul", "", ...m.subs.map((s) => el("li", s === sub ? "is-now" : "", el("span", "", native ? own(K.planets[s.lord].name) : K.planets[s.lord].en), el("span", "num", `until ${my(s.to)}`)))));
    d.addEventListener("toggle", () => { if (d.open && picked !== m.lord) pick(m.lord); });
    return d;
  }));
}

/* ---------------------------------------------------------------- buttons */
$("kc-views").addEventListener("click", (e) => {
  const v = e.target.closest("button")?.dataset.view;
  if (!v) return;
  setView(v, "tap");
  scene?.view(v);
  ev("birth_chart_view", { kind: v });
});
$("kc-copy").addEventListener("click", async (e) => {
  const b = e.currentTarget, old = b.textContent;
  try { await navigator.clipboard.writeText(now.text); b.textContent = "Copied"; } catch (err) { b.textContent = "Could not copy"; }
  setTimeout(() => { b.textContent = old; }, 2000);
});
$("kc-print").addEventListener("click", () => window.print());

/* A picture of the chart to keep or send. Shown in the page first, because some apps' browsers block downloads:
 * there, pressing on the picture offers to save it. */
const dialog = $("kc-dialog");
$("kc-picture").addEventListener("click", () => {
  if (view === "sky") { setView(style); scene.view(style); scene.step(99); scene.step(0); }
  const S = 1080, top = 150, foot = 90, c = document.createElement("canvas"), g = c.getContext("2d"), css = getComputedStyle(document.body);
  c.width = S;
  c.height = S + top + foot;
  g.fillStyle = "#f4c247";
  g.fillRect(0, 0, S, c.height);
  g.drawImage(scene.picture(S), 0, top);
  g.fillStyle = "#2a1608";
  g.textAlign = "center";
  g.font = `800 52px Fraunces, ${css.fontFamily}`;
  g.fillText(K.pictureTitle, S / 2, 74);
  g.font = `600 30px ${css.fontFamily}`;
  g.fillText(`${day(now.birth)}${now.birth.known ? ", " + clock(now.birth) : ""}, ${now.birth.place.name}`, S / 2, 120);
  g.fillText("Free birth charts at nripanchang.com", S / 2, S + top + 56);
  $("kc-img").src = c.toDataURL("image/jpeg", 0.92);
  $("kc-save").href = $("kc-img").src;
  dialog.showModal();
  ev("birth_chart_picture", { kind: style });
});
$("kc-close").addEventListener("click", () => dialog.close());

/* ---------------------------------------------------------------- start: the sky over the visitor's city, now */
(function start() {
  let slug = null;
  try { slug = JSON.parse(localStorage.getItem("panchang-city") || "{}").slug; } catch (e) { /* fine */ }
  const tz = Intl.DateTimeFormat().resolvedOptions().timeZone, off = (z) => offsetAt(Date.now(), z);
  const city = K.cities.find((c) => c[0] === slug) || K.cities.find((c) => c[4] === tz) || K.cities.find((c) => { try { return off(c[4]) === off(tz); } catch (e) { return false; } }) || K.cities[0];
  const date = new Date(), w = wallAt(+date, city[4]), c = chart(date, city[2], city[3]);
  now = { c, place: { name: city[1], lat: city[2], lon: city[3], tz: city[4] }, when: `${day(w)}, ${clock(w)}`, title: `The sky over ${city[1]} now, ${clock(w)}`, chartTitle: `The sky over ${city[1]} now, ${clock(w)}, as a chart`, middle: ["Now", `${day(w)}, ${clock(w)}`, city[1], K.naks[c.by.moon.nak]] };
  pick(null);
  setView("sky");
  drawFlat();
  shape();
  burn();
  document.body.classList.add("kc-on");
  stage();
})();

/* for filming Reels: kundli.scene.pause(), then kundli.scene.step(seconds) per frame */
window.kundli = { get scene() { return scene; }, make, places: () => loadPlaces().then(() => search) };
