/* Compares src/astro.js with 400 Swiss Ephemeris charts (reference.json, made by tools/birth_chart_reference.py)
 * and checks clock times, dashas and the packing of planets into houses. */
import { readFileSync } from "node:fs";
import { chart, dashas, fromWall, spread, toSky, vara } from "../src/astro.js";
import { houses, fit } from "../src/board.js";

const rows = JSON.parse(readFileSync(new URL("./reference.json", import.meta.url)));
const diff = (a, b) => Math.abs(((a - b + 540) % 360) - 180) * 3600;
const worst = {};
let bad = 0;
const ok = (cond, what) => { if (!cond) { bad++; console.log("FAIL", what); } };
for (const r of rows) {
  const c = chart(new Date(r.ms), r.lat, r.lon);
  for (const [k, [lon, retro]] of Object.entries(r.pos)) {
    worst[k] = Math.max(worst[k] || 0, diff(c.by[k].lon, lon));
    if (k !== "rahu" && c.by[k].retro !== retro) worst.retroMismatch = (worst.retroMismatch || 0) + 1;
  }
  const signs = Object.entries(r.pos).filter(([k]) => k !== "rahu" && k !== "ketu").map(([, [lon]]) => lon / 30);
  if (signs.every((x) => Math.abs(x - Math.round(x)) > 0.001)) ok(spread(new Date(r.ms)) === new Set(signs.map(Math.floor)).size, "number of rasis filled");
  worst.lagna = Math.max(worst.lagna || 0, diff(c.lagna.lon, r.asc));
  const [e, u, s] = toSky(c.sky, c.by.jupiter.tropical, c.by.jupiter.lat);
  worst.altitude = Math.max(worst.altitude || 0, Math.abs(Math.asin(u) * 180 / Math.PI - r.alt) * 3600);
  worst.azimuth = Math.max(worst.azimuth || 0, diff(Math.atan2(e, -s) * 180 / Math.PI, r.az) * Math.cos(r.alt * Math.PI / 180));
}
console.log("Largest difference in arcseconds over", rows.length, "charts:", Object.fromEntries(Object.entries(worst).map(([k, v]) => [k, +v.toFixed(1)])));
for (const [k, v] of Object.entries(worst)) if (k !== "retroMismatch") ok(v < 60, k + " is off by " + v + " arcseconds");
ok((worst.retroMismatch || 0) <= 2, "retrograde flags"); // within the hour a planet turns, either answer is right

const off = (...a) => fromWall(...a);
ok(off(1988, 3, 14, 6, 20, "Asia/Kolkata").offset === 330, "India");
ok(off(1943, 6, 1, 12, 0, "Asia/Kolkata").offset === 390, "India in wartime, 1943");
ok(off(1995, 7, 1, 12, 0, "America/Toronto").offset === -240, "Toronto in summer");
ok(off(2024, 3, 10, 2, 30, "America/Chicago").note === "skipped", "clocks forward");
ok(off(2024, 11, 3, 1, 30, "America/Chicago").note === "twice", "clocks back");
ok(vara(off(2027, 1, 14, 5, 0, "Asia/Kolkata").ms, "Asia/Kolkata", 17.38, 78.46) === 3, "before sunrise is still Wednesday");
ok(vara(off(2027, 1, 14, 9, 0, "Asia/Kolkata").ms, "Asia/Kolkata", 17.38, 78.46) === 4, "after sunrise is Thursday");

const birth = Date.UTC(2000, 0, 1), d = dashas(100, birth); // 100 degrees: halfway through Pushya, Saturn's star
ok(d[0].lord === "saturn" && Math.abs((d[0].to - birth) / (365.25 * 864e5) - 9.5) < 1e-6, "dasha balance at birth");
ok(d.every((m) => m.subs[m.subs.length - 1].to - m.to < 1000), "antardashas fill the mahadasha");

for (const style of ["south", "north"]) {
  const hs = houses(style, 4);
  ok(hs.length === 12, style + " has 12 places");
  for (const h of hs) for (let n = 1; n <= 9; n++) ok(fit(h, n).at.length === n, `${style} fits ${n}`);
  console.log(style, "smallest cell with 1, 4 and 7 planets:", [1, 4, 7].map((n) => Math.min(...hs.map((h) => fit(h, n).size)).toFixed(2)).join(", "));
}
console.log(bad ? bad + " checks failed" : "All checks passed");
process.exit(bad ? 1 : 0);
