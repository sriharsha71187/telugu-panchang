/* The wheel behind "the shape of your chart": twelve rasis on a dark disc, the seven grahas from the Sun to Saturn at their
 * places, and a line joining them in zodiac order. The rasis they fill light up; their number names the shape. */
const NS = "http://www.w3.org/2000/svg", C = 170, BAND = [132, 162], RING = 112;
const svg = (tag, attrs, ...kids) => {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  e.append(...kids);
  return e;
};
/* Mesha starts at the left and the signs run anticlockwise */
const at = (lon, r) => { const a = Math.PI + (lon * Math.PI) / 180; return [C + r * Math.cos(a), C - r * Math.sin(a)]; };
const xy = (lon, r) => at(lon, r).map((n) => n.toFixed(1)).join(" ");
const wedge = (from, to, r0, r1) => `M${xy(from, r0)}L${xy(from, r1)}A${r1} ${r1} 0 0 0 ${xy(to, r1)}L${xy(to, r0)}A${r0} ${r0} 0 0 1 ${xy(from, r0)}Z`;

/* grahas = [{ id, lon, sign, short }]; names = the twelve rasis in the page's language */
export function wheel(grahas, names, lang) {
  const sorted = [...grahas].sort((a, b) => a.lon - b.lon), filled = new Set(sorted.map((g) => g.sign));
  const out = svg("svg", { viewBox: `0 0 ${2 * C} ${2 * C}`, class: "kc-wheel", "aria-hidden": "true" });
  out.append(svg("circle", { cx: C, cy: C, r: 166, class: "w-disc" }));
  for (let i = 0; i < 12; i++) {
    const lit = filled.has(i), low = i > 0 && i < 5; // names in the lower part run the other way, to stay upright
    if (lit) out.append(svg("path", { d: wedge(i * 30, i * 30 + 30, 0, BAND[0]), class: "w-beam" }));
    out.append(svg("path", { d: wedge(i * 30 + 0.6, i * 30 + 29.4, ...BAND), class: lit ? "w-sign is-lit" : "w-sign" }));
    const id = "kc-w" + i, r = low ? 151 : 143;
    out.append(svg("path", { id, fill: "none", d: low ? `M${xy(i * 30, r)}A${r} ${r} 0 0 0 ${xy(i * 30 + 30, r)}` : `M${xy(i * 30 + 30, r)}A${r} ${r} 0 0 1 ${xy(i * 30, r)}` }));
    const path = svg("textPath", { href: "#" + id, startOffset: "50%" }, names[i]);
    out.append(svg("text", { class: lit ? "w-name is-lit" : "w-name", lang }, path));
  }
  out.append(svg("path", { d: "M" + sorted.map((g) => xy(g.lon, RING)).join("L") + "Z", class: "w-line", pathLength: 1 }));
  /* grahas close together step inwards, so their letters stay apart */
  let last = null, depth = 0;
  sorted.forEach((g, i) => {
    depth = last != null && g.lon - last < 13 ? depth + 1 : 0;
    last = g.lon;
    const [x, y] = at(g.lon, RING), [tx, ty] = at(g.lon, RING - 19 - (depth % 4) * 17), dot = svg("g", { class: "w-graha g-" + g.id });
    dot.style.setProperty("--i", i);
    dot.append(svg("circle", { cx: x, cy: y, r: 11, class: "w-glow" }), svg("circle", { cx: x, cy: y, r: 5, class: "w-dot" }),
      svg("text", { x: tx, y: ty + 4, lang }, g.short));
    out.append(dot);
  });
  return out;
}
/* A small ring with the first n rasis lit, for the buttons */
export function ring(n) {
  const out = svg("svg", { viewBox: "0 0 340 340", "aria-hidden": "true" });
  for (let i = 0; i < 12; i++) out.append(svg("path", { d: wedge(i * 30 + 3, i * 30 + 27, 96, 160), class: i < n ? "is-lit" : "" }));
  return out;
}
