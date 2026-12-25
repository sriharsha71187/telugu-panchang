/* The two printed layouts of a chart on a 4 by 4 board, x to the right and y down, centre at 0,0.
 * south: twelve fixed squares round an open middle, always the same sign in the same square.
 * north: a square cut by its diagonals and a diamond; the first house is always the top diamond. */
const P = (x, y) => [x, y];

/* index 0 = Mesha. Squares run clockwise from the second one of the top row */
const SOUTH = [[1, 0], [2, 0], [3, 0], [3, 1], [3, 2], [3, 3], [2, 3], [1, 3], [0, 3], [0, 2], [0, 1], [0, 0]];

/* index 0 = first house, then anticlockwise. Four corners each; a triangle repeats the middle of its long side.
 * The first corner is the one nearest the centre, where the sign's number is written. */
const NORTH = [
  [P(0, 0), P(-1, -1), P(0, -2), P(1, -1)],
  [P(-1, -1), P(-2, -2), P(-1, -2), P(0, -2)],
  [P(-1, -1), P(-2, 0), P(-2, -1), P(-2, -2)],
  [P(0, 0), P(-1, 1), P(-2, 0), P(-1, -1)],
  [P(-1, 1), P(-2, 2), P(-2, 1), P(-2, 0)],
  [P(-1, 1), P(0, 2), P(-1, 2), P(-2, 2)],
  [P(0, 0), P(1, 1), P(0, 2), P(-1, 1)],
  [P(1, 1), P(2, 2), P(1, 2), P(0, 2)],
  [P(1, 1), P(2, 0), P(2, 1), P(2, 2)],
  [P(0, 0), P(1, -1), P(2, 0), P(1, 1)],
  [P(1, -1), P(2, -2), P(2, -1), P(2, 0)],
  [P(1, -1), P(0, -2), P(1, -2), P(2, -2)],
];

const mean = (pts) => [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length];

/* The place of each sign (index 0 = Mesha) for a chart whose first house is the sign `first` */
export function houses(style, first) {
  return Array.from({ length: 12 }, (_, sign) => {
    const house = (sign - first + 12) % 12;
    let corners;
    if (style === "south") {
      const [cx, cy] = SOUTH[sign], x = cx - 2, y = cy - 2;
      corners = [P(x, y), P(x + 1, y), P(x + 1, y + 1), P(x, y + 1)];
    } else corners = NORTH[house];
    const edge = style === "north" && house % 3 !== 0 ? [corners[0], corners[1], corners[3]] : corners;
    const c = mean(edge);
    const toward = style === "south" ? 0.17 : house % 3 === 0 ? 0.2 : 0.24;
    const label = style === "south" ? P(corners[0][0] + 0.5, corners[0][1] + 0.14)
      : P(corners[0][0] + (c[0] - corners[0][0]) * toward * (house % 3 === 0 ? 1 : 1.3), corners[0][1] + (c[1] - corners[0][1]) * toward * (house % 3 === 0 ? 1 : 1.3));
    return { sign, house: house + 1, corners, edge, centre: c, label, style };
  });
}

function inside(poly, x, y, gap) {
  let side = 0;
  for (let i = 0; i < poly.length; i++) {
    const [ax, ay] = poly[i], [bx, by] = poly[(i + 1) % poly.length];
    const len = Math.hypot(bx - ax, by - ay), d = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / len;
    if (Math.abs(d) < gap) return false;
    if (side && Math.sign(d) !== side) return false;
    side = Math.sign(d);
  }
  return true;
}

const memo = {};
/* Places for n planets inside a house, each with room for its name below, as large as the house allows */
export function fit(h, n) {
  const key = h.style + (h.style === "south" ? h.sign : h.house) + "/" + n;
  if (memo[key]) return memo[key];
  const xs = h.edge.map((p) => p[0]), ys = h.edge.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const top = h.style === "south" ? 0.3 : 0;
  const c = [h.centre[0], h.centre[1] + top / 2];
  let best = null, largest = 0;
  // a slightly smaller size is worth it when the group then sits nearer the middle of the house
  for (let size = 0.62; size > Math.max(0.08, largest * 0.72); size -= 0.02) {
    const w = size / 2, hh = size * 0.6; // half of a cell: taller than wide, for the name
    for (let oy = 0; oy < 8; oy++) for (let ox = 0; ox < 8; ox++) {
      const cells = [];
      for (let y = y0 + top + hh + (oy / 8) * hh * 2; y <= y1 - hh; y += hh * 2)
        for (let x = x0 + w + (ox / 8) * w * 2; x <= x1 - w; x += w * 2) {
          if (h.style === "north" && Math.hypot(x - h.label[0], y - h.label[1]) < w * 0.7 + 0.12) continue;
          if ([[-w, -hh], [w, -hh], [w, hh], [-w, hh]].every(([a, b]) => inside(h.edge, x + a * 0.86, y + b * 0.86, h.style === "north" ? 0.06 : 0.02))) cells.push([x, y]);
        }
      if (cells.length < n) continue;
      cells.sort((a, b) => Math.hypot(a[0] - c[0], a[1] - c[1]) - Math.hypot(b[0] - c[0], b[1] - c[1]));
      const at = cells.slice(0, n), m = mean(at), score = size - 0.9 * Math.hypot(m[0] - c[0], m[1] - c[1]);
      largest = Math.max(largest, size);
      if (!best || score > best.score) best = { score, size, at };
    }
  }
  if (best) best.at.sort((a, b) => a[1] - b[1] || a[0] - b[0]);
  return (memo[key] = best || { size: 0.1, at: Array.from({ length: n }, () => h.centre) });
}
