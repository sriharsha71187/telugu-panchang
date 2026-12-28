/* The birth chart's astronomy, worked out in the visitor's browser so birth details never leave the device.
 * Same conventions as engine/panchang.py: sidereal zodiac, Lahiri ayanamsa. Rahu is the mean node, houses are whole signs,
 * and Vimshottari years are 365.25 days. test/check.mjs compares the results with the Swiss Ephemeris. */
import {
  Body, GeoVector, MakeTime, Observer, RotateVector, Rotation_EQJ_ECT, SearchRiseSet, SiderealTime, SphereFromVector, e_tilt,
} from "astronomy-engine";

export const PLANETS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"];
const BODY = { sun: Body.Sun, moon: Body.Moon, mars: Body.Mars, mercury: Body.Mercury, jupiter: Body.Jupiter, venus: Body.Venus, saturn: Body.Saturn };
/* Vimshottari order with each lord's years; Ashwini, Magha and Mula belong to Ketu */
export const DASHA = [["ketu", 7], ["venus", 20], ["sun", 6], ["moon", 10], ["mars", 7], ["rahu", 18], ["jupiter", 16], ["saturn", 19], ["mercury", 17]];
const YEAR_MS = 365.25 * 864e5;
const NAK = 360 / 27;
const RAD = Math.PI / 180;

export const mod = (x, m) => ((x % m) + m) % m;

/* Lahiri ayanamsa without nutation, fitted to the Swiss Ephemeris over 1900 to 2100 */
export function ayanamsa(t) {
  const T = t.tt / 36525;
  return 23.857102 + 1.396888 * T + 0.000308 * T * T;
}

function meanNode(t) {
  const T = t.tt / 36525;
  return mod(125.0445479 - 1934.1362891 * T + 0.0020754 * T * T + (T * T * T) / 467441, 360);
}

/* Ecliptic longitude and latitude of date, freed of nutation: subtracting the ayanamsa then gives the sidereal place */
function place(body, t) {
  if (body === "rahu") return { lon: meanNode(t), lat: 0 };
  if (body === "ketu") return { lon: mod(meanNode(t) + 180, 360), lat: 0 };
  const s = SphereFromVector(RotateVector(Rotation_EQJ_ECT(t), GeoVector(BODY[body], t, true)));
  return { lon: mod(s.lon - e_tilt(t).dpsi / 3600, 360), lat: s.lat };
}

function ascendant(t, lat, lon) {
  const tilt = e_tilt(t), e = tilt.tobl * RAD, ramc = (SiderealTime(t) * 15 + lon) * RAD;
  const a = Math.atan2(Math.cos(ramc), -(Math.sin(ramc) * Math.cos(e) + Math.tan(lat * RAD) * Math.sin(e))) / RAD;
  return mod(a - tilt.dpsi / 3600, 360);
}

export const signOf = (lon) => Math.floor(mod(lon, 360) / 30);
export function star(lon) {
  const v = mod(lon, 360) / NAK, n = Math.floor(v);
  return { nak: n, pada: Math.floor((v - n) * 4) + 1, part: v - n };
}

/* How many rasis the seven grahas from the Sun to Saturn stand in, 1 to 7: the count behind the Sankhya yogas (engine/kundli.py SHAPES) */
export function spread(date) {
  const t = MakeTime(date), a = ayanamsa(t);
  return new Set(PLANETS.slice(0, 7).map((p) => signOf(place(p, t).lon - a))).size;
}
export function lagnaAt(date, lat, lon) {
  const t = MakeTime(date);
  return mod(ascendant(t, lat, lon) - ayanamsa(t), 360);
}
export function sunAt(date) {
  const t = MakeTime(date);
  return mod(place("sun", t).lon - ayanamsa(t), 360);
}
export function moonAt(date) {
  const t = MakeTime(date);
  return mod(place("moon", t).lon - ayanamsa(t), 360);
}

/* The whole chart for a moment (Date) and a place. Without a known time, houses are counted from the Moon's sign. */
export function chart(date, lat, lon, timeKnown = true) {
  const t = MakeTime(date), later = MakeTime(new Date(+date + 36e5)), ay = ayanamsa(t);
  const grahas = PLANETS.map((id) => {
    const p = place(id, t), sid = mod(p.lon - ay, 360);
    const node = id === "rahu" || id === "ketu";
    const step = mod(place(id, later).lon - p.lon + 180, 360) - 180;
    return { id, lon: sid, tropical: p.lon, lat: p.lat, sign: signOf(sid), deg: mod(sid, 30), ...star(sid), retro: !node && step < 0 };
  });
  const by = Object.fromEntries(grahas.map((g) => [g.id, g]));
  const asc = timeKnown ? mod(ascendant(t, lat, lon) - ay, 360) : null;
  const first = timeKnown ? signOf(asc) : by.moon.sign;
  grahas.forEach((g) => { g.house = mod(g.sign - first, 12) + 1; });
  const tithi = Math.floor(mod(by.moon.lon - by.sun.lon, 360) / 12);
  return {
    date, lat, lon, timeKnown, grahas, by, first, tithi, ayanamsa: ay,
    lagna: timeKnown ? { lon: asc, sign: first, deg: mod(asc, 30), ...star(asc) } : null,
    sky: { lst: mod(SiderealTime(t) * 15 + lon, 360), tilt: e_tilt(t).tobl, lat, ay },
  };
}

/* Where a point of the zodiac stands in the sky of the birthplace: a unit vector [east, up, south] */
export function toSky(sky, tropicalLon, eclLat = 0) {
  const l = tropicalLon * RAD, b = eclLat * RAD, e = sky.tilt * RAD, f = sky.lat * RAD;
  const x = Math.cos(b) * Math.cos(l), y = Math.cos(b) * Math.sin(l), z = Math.sin(b);
  const qy = y * Math.cos(e) - z * Math.sin(e), qz = y * Math.sin(e) + z * Math.cos(e);
  const h = sky.lst * RAD;
  const m = x * Math.cos(h) + qy * Math.sin(h); // towards the meridian on the equator
  const east = -x * Math.sin(h) + qy * Math.cos(h);
  return [east, m * Math.cos(f) + qz * Math.sin(f), m * Math.sin(f) - qz * Math.cos(f)];
}

/* Vimshottari mahadashas from birth on, each with its nine antardashas. Times are in milliseconds. */
export function dashas(moonLon, birth) {
  const s = star(moonLon), start = s.nak % 9;
  let from = +birth - s.part * DASHA[start][1] * YEAR_MS;
  const out = [];
  for (let i = 0; i < 9; i++) {
    const k = (start + i) % 9, [lord, years] = DASHA[k], to = from + years * YEAR_MS, subs = [];
    let a = from;
    for (let j = 0; j < 9; j++) {
      const [sub, y] = DASHA[(k + j) % 9], b = a + (years * y / 120) * YEAR_MS;
      if (b > +birth) subs.push({ lord: sub, from: Math.max(a, +birth), to: b });
      a = b;
    }
    out.push({ lord, from: Math.max(from, +birth), to, subs });
    from = to;
  }
  return out;
}

/* ---------------------------------------------------------------- clock times at the birthplace */
const formats = {};
function wall(ms, tz) {
  const f = formats[tz] || (formats[tz] = new Intl.DateTimeFormat("en-US", {
    timeZone: tz, hourCycle: "h23", era: "short", year: "numeric", month: "numeric", day: "numeric", hour: "numeric", minute: "numeric", second: "numeric",
  }));
  const p = {};
  f.formatToParts(new Date(ms)).forEach((x) => { p[x.type] = x.value; });
  return { y: +p.year, mo: +p.month, d: +p.day, h: +p.hour, mi: +p.minute, s: +p.second };
}
const utcOf = (w) => Date.UTC(w.y, w.mo - 1, w.d, w.h, w.mi, w.s || 0);
export const offsetAt = (ms, tz) => utcOf(wall(ms, tz)) - Math.floor(ms / 1000) * 1000;
export const wallAt = wall;

/* A clock time at the birthplace as a moment. note: "skipped" when the clocks jumped over it, "twice" when it happened twice
 * (the first is used). offset is the zone's distance from UTC in minutes, daylight saving included. */
export function fromWall(y, mo, d, h, mi, tz) {
  const guess = Date.UTC(y, mo - 1, d, h, mi);
  const hits = [...new Set([-864e5, 0, 864e5].map((x) => guess - offsetAt(guess + x, tz)))].filter((ms) => utcOf(wall(ms, tz)) === guess).sort((a, b) => a - b);
  const ms = hits.length ? hits[0] : guess - offsetAt(guess - 864e5, tz);
  return { ms, offset: offsetAt(ms, tz) / 6e4, note: hits.length === 0 ? "skipped" : hits.length > 1 ? "twice" : "" };
}

/* Weekday of the Hindu day (sunrise to sunrise) that holds a moment: 0 = Sunday */
export function vara(ms, tz, lat, lon) {
  const w = wall(ms, tz), midnight = fromWall(w.y, w.mo, w.d, 0, 0, tz).ms;
  const rise = SearchRiseSet(Body.Sun, new Observer(lat, lon, 0), +1, new Date(midnight), 1);
  const before = rise && ms < +rise.date;
  return mod(new Date(Date.UTC(w.y, w.mo - 1, w.d)).getUTCDay() - (before ? 1 : 0), 7);
}
