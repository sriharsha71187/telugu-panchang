/* The same chart as a flat drawing: for printing, and for browsers without WebGL */
import { fit, houses } from "./board.js";

export function flat(chart, text, style) {
  const NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg");
  const add = (tag, at, str) => { const e = document.createElementNS(NS, tag); Object.entries(at).forEach(([k, v]) => e.setAttribute(k, v)); if (str != null) e.textContent = str; svg.append(e); };
  svg.setAttribute("viewBox", "-2.04 -2.04 4.08 4.08");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Birth chart. The table lists the same positions.");
  const line = { fill: "#fffcf3", stroke: "#b8261a", "stroke-width": 0.02 };
  const t = { "text-anchor": "middle", fill: "#2a1608" };
  add("rect", { x: -2, y: -2, width: 4, height: 4, ...line });
  for (const h of houses(style, chart.first)) {
    const here = chart.lagna && h.sign === chart.lagna.sign, list = chart.grahas.filter((g) => g.sign === h.sign);
    add("polygon", { points: h.edge.map((p) => p.join()).join(" "), ...line, fill: here ? "#f6cdb6" : "#fffcf3" });
    add("text", { ...t, x: h.label[0], y: h.label[1] + 0.04, "font-size": 0.12, fill: "#93190f" }, style === "south" ? text.signs[h.sign] : h.sign + 1);
    if (list.length) fit(h, list.length).at.forEach(([x, y], i) => add("text", { ...t, x, y: y + 0.06, "font-size": 0.17, "font-weight": 700 }, text.planets[list[i].id].short + (list[i].retro ? " R" : "")));
    if (here && style === "south") add("text", { ...t, x: h.edge[3][0] + 0.06, y: h.edge[3][1] - 0.07, "text-anchor": "start", "font-size": 0.12, fill: "#93190f" }, text.lagna);
  }
  if (style === "south") text.middle.forEach((s, i, all) => add("text", { ...t, x: 0, y: (i - (all.length - 1) / 2) * 0.22, "font-size": i ? 0.14 : 0.18, "font-weight": i ? 500 : 800 }, s));
  return svg;
}
