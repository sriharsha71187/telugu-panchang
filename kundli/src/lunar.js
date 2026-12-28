/* The tithi and amanta lunar month at a moment, as in engine/panchang.py. test/birthday.mjs compares them. */
import { mod, moonAt, signOf, sunAt } from "./astro.js";

const DAY = 864e5;
/* degrees the Moon is ahead of the Sun */
export const elongation = (ms) => mod(moonAt(new Date(ms)) - sunAt(new Date(ms)), 360);

function newMoonBefore(ms) {
  let t = ms - (elongation(ms) / 12.19) * DAY;
  for (let i = 0; i < 12; i++) {
    const e = mod(elongation(t) + 180, 360) - 180;
    t -= (e / 12.19) * DAY;
    if (Math.abs(e) < 1e-6) break;
  }
  return t > ms + 1000 ? newMoonBefore(ms - 15 * DAY) : t;
}

/* { month: 0 = Chaitra, adhika, tithi: 0..29 } */
export function lunarDay(ms) {
  const first = newMoonBefore(ms), next = newMoonBefore(first + 30.5 * DAY);
  const a = signOf(sunAt(new Date(first))), b = signOf(sunAt(new Date(next)));
  return { month: (a + 1) % 12, adhika: a === b, tithi: Math.floor(elongation(ms) / 12) };
}
