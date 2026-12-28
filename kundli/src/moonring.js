/* The ring on the Hindu birthday page: the Sun above, the Earth in the middle, and thirty steps of 12° that the Moon passes in
 * a lunar month. Each step is a tithi. Seen from the north, so the Moon runs anticlockwise from the Sun. */
import { svg } from "./svg.js";

const C = 170, CY = 196, BAND = [118, 134], ORBIT = 92;
const at = (deg, r) => { const a = Math.PI / 2 + (deg * Math.PI) / 180; return [C + r * Math.cos(a), CY - r * Math.sin(a)]; };
const xy = (deg, r) => at(deg, r).map((n) => n.toFixed(1)).join(" ");

/* angle = how far the Moon is ahead of the Sun, 0 to 360; lit = the tithis to light, 0 to 29 */
export function moonRing(angle, lit) {
  const out = svg("svg", { viewBox: "26 0 288 340", class: "kc-wheel", "aria-hidden": "true" });
  out.append(svg("circle", { cx: C, cy: CY, r: 140, class: "w-disc" }));
  out.append(svg("path", { d: `M${C} ${CY}L${xy(0, ORBIT)}A${ORBIT} ${ORBIT} 0 ${angle > 180 ? 1 : 0} 0 ${xy(angle, ORBIT)}Z`, class: "w-beam" }));
  out.append(svg("circle", { cx: C, cy: CY, r: ORBIT, class: "m-orbit" }));
  out.append(svg("path", { d: `M${C} 40V${CY}`, class: "m-sunline" }), svg("path", { d: `M${C} ${CY}L${xy(angle, ORBIT)}`, class: "m-moonline" }));
  for (let i = 0; i < 30; i++) {
    const a = i * 12 + 0.8, b = i * 12 + 11.2, on = lit.includes(i);
    out.append(svg("path", { class: "m-step" + (i < 15 ? " is-bright" : "") + (on ? " is-lit" : ""),
      d: `M${xy(a, BAND[0])}L${xy(a, BAND[1])}A${BAND[1]} ${BAND[1]} 0 0 0 ${xy(b, BAND[1])}L${xy(b, BAND[0])}A${BAND[0]} ${BAND[0]} 0 0 1 ${xy(a, BAND[0])}Z` }));
    if (on || i % 5 === 4) { const [x, y] = at(i * 12 + 6, on ? 126 : 107); out.append(svg("text", { x, y: y + 3.5, class: "m-num" + (on ? " is-lit" : "") }, String((i % 15) + 1))); }
  }
  out.append(svg("circle", { cx: C, cy: 30, r: 28, class: "m-sunglow" }), svg("circle", { cx: C, cy: 30, r: 17, class: "m-sun" }));
  out.append(svg("text", { x: C + 34, y: 34, class: "m-label", "text-anchor": "start" }, "Sun"));
  out.append(svg("circle", { cx: C, cy: CY, r: 17, class: "m-earth" }), svg("text", { x: C, y: CY + 32, class: "m-label" }, "Earth"));
  /* the half that faces the Sun is lit */
  const [x, y] = at(angle, ORBIT);
  out.append(svg("circle", { cx: x, cy: y, r: 19, class: "w-glow" }), svg("circle", { cx: x, cy: y, r: 11, class: "m-dark" }), svg("path", { d: `M${x - 11} ${y}A11 11 0 0 1 ${x + 11} ${y}Z`, class: "m-light" }));
  return out;
}
/* The Moon's face as seen from the Earth. In the northern half of the world a growing Moon is lit on the right. */
export function moonFace(angle, south) {
  const r = 30, k = Math.cos((angle * Math.PI) / 180), grow = angle < 180, right = grow !== south;
  const out = svg("svg", { viewBox: "0 0 68 68", class: "m-face", "aria-hidden": "true" });
  out.append(svg("circle", { cx: 34, cy: 34, r, class: "m-dark" }));
  const limb = `M34 4A${r} ${r} 0 0 ${right ? 1 : 0} 34 64`, edge = `A${(Math.abs(k) * r).toFixed(2)} ${r} 0 0 ${(k > 0) === right ? 0 : 1} 34 4Z`;
  out.append(svg("path", { d: limb + edge, class: "m-light" }));
  return out;
}
