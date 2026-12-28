/* Compares src/lunar.js with 500 random moments from 1900 to 2030 (births.json, made by tools/check_tithidays.py). */
import { readFileSync } from "node:fs";
import { lunarDay } from "../src/lunar.js";

const rows = JSON.parse(readFileSync(new URL("./births.json", import.meta.url)));
let bad = 0, edge = 0, extra = 0;
for (const [ms, month, adhika, tithi] of rows) {
  const t = lunarDay(ms), part = tithi % 1;
  extra += adhika;
  if (t.tithi === Math.floor(tithi) && t.month === month && +t.adhika === adhika) continue;
  if (part < 0.002 || part > 0.998) { edge++; continue; } // within about 3 minutes of the change
  bad++;
  console.log("FAIL", new Date(ms).toISOString(), t, { month, adhika, tithi });
}
console.log(`${rows.length - bad - edge} of ${rows.length} birth tithis and months match (${extra} in an extra month, ${edge} at the moment of change)`);
process.exit(bad ? 1 : 0);
