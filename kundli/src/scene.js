/* The 3D stage of the birth chart. One set of objects takes three arrangements:
 *   sky    the zodiac belt round the birthplace as it stood at that moment, planets on it, ground and temple in the middle
 *   south  the South Indian chart on a paper board: each piece of the belt becomes a square
 *   north  the North Indian chart: each piece of the belt becomes a house
 * Everything is drawn here; planet surfaces come from tools/kundli_art.py. */
import {
  AmbientLight, BoxGeometry, BufferAttribute, BufferGeometry, CanvasTexture, CircleGeometry, Color, CylinderGeometry, DirectionalLight,
  DoubleSide, Group, HemisphereLight, Mesh, MeshBasicMaterial, MeshLambertMaterial, MeshStandardMaterial, PCFShadowMap, PerspectiveCamera,
  PlaneGeometry, Points, PointsMaterial, Quaternion, RingGeometry, Scene, ShadowMaterial, SphereGeometry, Sprite, SpriteMaterial, SRGBColorSpace, TextureLoader,
  TorusGeometry, Vector3, WebGLRenderer,
} from "three";
import { toSky } from "./astro.js";
import { fit, houses } from "./board.js";

const R = 1.75;             // radius of the zodiac belt
const BELT = 4.5;             // half its width, in degrees
const U = 10, V = 2;        // points along and across a piece of the belt
const SIZE = { sun: 1.08, moon: 0.84, mars: 0.74, mercury: 0.64, jupiter: 1, venus: 0.8, saturn: 0.62, rahu: 0.74, ketu: 0.7 };
const TABLE = "#1d5a39", PAPER = ["#fffcf3", "#f7efdc"], LAGNA = "#f6cdb6", COUNT = "#f4c247";
const SKY = [[-16, "#191b36"], [-7, "#4d3f63"], [-1, "#d9824f"], [6, "#eeb878"], [14, "#8fc4dd"]]; // by the Sun's height in degrees

const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const mix = (a, b, t) => a + (b - a) * t;
const toward = (x, to, step) => (x < to ? Math.min(to, x + step) : Math.max(to, x - step * 4));

function skyColor(alt) {
  let i = 0;
  while (i < SKY.length - 2 && alt > SKY[i + 1][0]) i++;
  const [a, ca] = SKY[i], [b, cb] = SKY[i + 1];
  return new Color(ca).lerp(new Color(cb), clamp((alt - a) / (b - a), 0, 1));
}

function paint(size, draw) {
  const c = document.createElement("canvas");
  c.width = c.height = size;
  draw(c.getContext("2d"), size);
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  return t;
}
const halo = (stops) => paint(128, (g, s) => {
  const r = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  stops.forEach(([at, c]) => r.addColorStop(at, c));
  g.fillStyle = r;
  g.fillRect(0, 0, s, s);
});

function planet(id, load) {
  const g = new Group();
  const node = id === "rahu" || id === "ketu";
  const ball = new Mesh(new SphereGeometry(1, 48, 32), node ? new MeshStandardMaterial({ color: id === "rahu" ? "#1d1014" : "#2c2a33", roughness: 0.55 })
    : id === "sun" ? new MeshBasicMaterial({ map: load("sun.webp") }) : new MeshStandardMaterial({ map: load(id + ".webp"), roughness: 0.95 }));
  ball.castShadow = true;
  ball.userData.id = id;
  g.add(ball);
  const glow = { sun: [[0, "rgba(255,190,60,.95)"], [0.5, "rgba(255,160,40,.55)"], [1, "rgba(255,150,30,0)"]],
    // the lunar nodes have no body: Rahu is drawn as an eclipsed Sun, Ketu as a smoky head
    rahu: [[0, "rgba(255,120,40,1)"], [0.66, "rgba(255,130,50,1)"], [0.74, "rgba(214,70,20,.55)"], [1, "rgba(150,40,20,0)"]],
    ketu: [[0, "rgba(150,160,190,1)"], [0.64, "rgba(160,170,200,.9)"], [0.74, "rgba(110,115,145,.5)"], [1, "rgba(90,95,120,0)"]] }[id];
  if (glow) {
    const s = new Sprite(new SpriteMaterial({ map: halo(glow), depthWrite: false }));
    s.scale.setScalar(id === "sun" ? 3.3 : 3);
    s.renderOrder = 3;
    g.add(s);
  }
  if (id === "saturn") {
    const geo = new RingGeometry(1.35, 2.2, 72, 1), p = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < p.count; i++) uv.setXY(i, (Math.hypot(p.getX(i), p.getY(i)) - 1.35) / 0.85, 0.5);
    const ring = new Mesh(geo, new MeshBasicMaterial({ map: load("ring.png"), transparent: true, side: DoubleSide, depthWrite: false }));
    ring.rotation.set(-1.15, 0.25, 0);
    ring.renderOrder = 3;
    g.add(ring);
    g.userData.ring = ring;
  }
  Object.assign(g.userData, { id, ball });
  return g;
}

/* A small stepped gopuram, so the middle of the sky view reads as a place on the ground */
function temple() {
  const g = new Group(), stone = new MeshLambertMaterial({ color: "#e2b878" }), red = new MeshLambertMaterial({ color: "#b8452f" }), dark = new MeshLambertMaterial({ color: "#4a2412" });
  const gold = new MeshLambertMaterial({ color: "#f3c13a", emissive: "#5a3c00" });
  const box = (w, h, d, y, m, x = 0, z = 0) => { const b = new Mesh(new BoxGeometry(w, h, d), m); b.position.set(x, y + h / 2, z); b.castShadow = b.receiveShadow = true; g.add(b); };
  box(0.5, 0.05, 0.62, 0, stone);
  box(0.36, 0.17, 0.46, 0.05, stone);
  [-1, 1].forEach((s) => box(0.01, 0.13, 0.12, 0.05, dark, s * 0.181));
  let y = 0.22;
  for (let i = 0; i < 5; i++) {
    const k = 1 - i * 0.145;
    box(0.35 * k, 0.018, 0.47 * k, y, red);
    box(0.29 * k, 0.062, 0.4 * k, y + 0.018, stone);
    y += 0.08;
  }
  const roof = new Mesh(new CylinderGeometry(0.055, 0.055, 0.2, 16), red);
  roof.rotation.x = Math.PI / 2;
  roof.position.y = y + 0.015;
  g.add(roof);
  for (let i = -2; i <= 2; i++) { const k = new Mesh(new CylinderGeometry(0.002, 0.011, 0.05, 8), gold); k.position.set(0, y + 0.09, i * 0.042); g.add(k); }
  return g;
}

export function create(stage, opts) {
  const { base, still, onPick } = opts;
  const renderer = new WebGLRenderer({ antialias: true, powerPreference: "low-power" });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  const canvas = renderer.domElement;
  canvas.setAttribute("aria-hidden", "true");
  stage.prepend(canvas);
  const layer = document.createElement("div");
  layer.className = "kc-labels";
  stage.append(layer);

  const scene = new Scene();
  scene.background = new Color(TABLE);
  const camera = new PerspectiveCamera(25, 1, 0.1, 60);
  const loader = new TextureLoader();
  const load = (file) => { const t = loader.load(base + file, () => { dirty = true; }); t.colorSpace = SRGBColorSpace; t.anisotropy = 4; return t; };
  let dirty = true;

  const ambient = new AmbientLight("#ffffff", 0.9), hemi = new HemisphereLight("#ffffff", "#c79a5a", 0.6), sunLight = new DirectionalLight("#fff3dc", 2.4);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.set(1024, 1024);
  Object.assign(sunLight.shadow.camera, { left: -3, right: 3, top: 3, bottom: -3, near: 0.5, far: 14 });
  sunLight.shadow.radius = 4;
  scene.add(ambient, hemi, sunLight);

  /* ---- sky view: ground, temple, stars */
  const land = new Group();
  const ground = new Mesh(new CircleGeometry(1.42, 72), new MeshLambertMaterial({ color: "#c98f4e", transparent: true, opacity: 0.86, side: DoubleSide }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  const rim = new Mesh(new TorusGeometry(1.42, 0.012, 6, 96), new MeshLambertMaterial({ color: "#7d4a22" }));
  rim.rotation.x = Math.PI / 2;
  const shrine = temple();
  land.add(ground, rim, shrine);
  scene.add(land);
  const starGeo = new BufferGeometry(), starMat = new PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true, transparent: true, depthWrite: false });
  const starField = new Points(starGeo, starMat);
  starField.frustumCulled = false;
  scene.add(starField);
  let starRows = null;
  fetch(base + "stars.json").then((r) => r.json()).then((rows) => { starRows = rows; placeStars(); dirty = true; }).catch(() => {});

  /* ---- chart view: a red slab whose gaps between the paper pieces read as printed lines */
  const board = new Group();
  const slab = new Mesh(new BoxGeometry(4.12, 0.16, 4.12), new MeshLambertMaterial({ color: "#c22b1d" }));
  slab.position.y = -0.09;
  slab.castShadow = true;
  const middle = new Mesh(new PlaneGeometry(1.965, 1.965), new MeshBasicMaterial({ color: PAPER[0] }));
  middle.rotation.x = -Math.PI / 2;
  const shade = new Mesh(new PlaneGeometry(4, 4), new ShadowMaterial({ opacity: 0.3, depthWrite: false }));
  shade.rotation.x = -Math.PI / 2;
  shade.position.y = 0.012;
  shade.receiveShadow = true;
  shade.renderOrder = 2; // on top of the paper
  const under = new Mesh(new PlaneGeometry(14, 14), new ShadowMaterial({ opacity: 0.34, depthWrite: false }));
  under.rotation.x = -Math.PI / 2;
  under.position.y = -0.3;
  under.receiveShadow = true;
  board.add(slab, middle, shade, under);
  scene.add(board);

  /* ---- the twelve pieces of the zodiac */
  const index = [];
  for (let v = 0; v < V; v++) for (let u = 0; u < U; u++) { const a = v * (U + 1) + u, b = a + U + 1; index.push(a, b, a + 1, b, b + 1, a + 1); }
  const tiles = Array.from({ length: 12 }, (_, i) => {
    const geo = new BufferGeometry(), n = (U + 1) * (V + 1);
    geo.setAttribute("position", new BufferAttribute(new Float32Array(n * 3), 3));
    geo.setIndex(index);
    const m = new Mesh(geo, new MeshBasicMaterial({ color: PAPER[i % 2], side: DoubleSide, transparent: true }));
    m.frustumCulled = false;
    m.userData = { from: new Float32Array(n * 3), to: new Float32Array(n * 3), label: new Vector3(), labelFrom: new Vector3(), labelTo: new Vector3() };
    scene.add(m);
    return m;
  });

  const planets = Object.keys(SIZE).map((id) => {
    const g = planet(id, load);
    Object.assign(g.userData, { from: new Vector3(), to: new Vector3(), hover: new Vector3(), r0: 0.1, r1: 0.1, size: 0.1 });
    scene.add(g);
    return g;
  });
  const byId = Object.fromEntries(planets.map((p) => [p.userData.id, p]));
  const marks = planets.map(() => { const m = new Mesh(new TorusGeometry(1.32, 0.09, 8, 48), new MeshBasicMaterial({ color: "#b8261a" })); m.visible = false; scene.add(m); return m; });

  /* ---- names, as page elements so every script is shaped by the browser */
  const make = (cls, tag = "span") => { const e = document.createElement(tag); e.className = cls; layer.append(e); return e; };
  const names = planets.map((p) => {
    const e = make("kc-p", "button");
    e.type = "button";
    e.addEventListener("click", () => onPick(p.userData.id));
    return { id: p.userData.id, el: e, at: 0, w: 0, h: 0 };
  });
  const signs = tiles.map(() => ({ el: make("kc-s"), w: 0, h: 0 }));
  const compass = [["E", 1, 0], ["S", 0, 1], ["W", -1, 0], ["N", 0, -1]].map(([t, x, z]) => { const el = make("kc-c"); el.textContent = t; return { el, pos: new Vector3(x * 1.27, 0.02, z * 1.27), w: 14, h: 18 }; });
  const rising = { el: make("kc-l"), pos: new Vector3(), w: 0, h: 0 };
  const heart = make("kc-mid");
  const caption = document.createElement("p");
  caption.className = "kc-say";
  caption.setAttribute("aria-hidden", "true"); // the words below the stage say the same
  stage.append(caption);

  /* ---- state */
  let chart = null, text = null, mode = "sky", k0 = 0, k1 = 0, k = 0; // k: 0 in the sky view, 1 on the board
  let clock = 1, span = 1, then = null, wait = 0, layout = [], picked = [];
  const cam = { az: -1.2, el: 0.36, from: [-1.2, 0.36], to: [-1.2, 0.36] };
  /* The lesson hides parts of the sky and brings them in one after another. Outside it everything is shown. */
  let lesson = null, glide = null;
  const shown = { belt: 1, grahas: 1, houses: 1, turn: 1, drop: 1 }; // how far each part has come in
  const PACE = { belt: 5, grahas: 8, houses: 11, turn: 7, drop: 8 }; // seconds
  const REWIND = 6; // hours the sky is turned back before the lagna is shown rising
  let hours = 0, risen = null, lit = null; // sky time against the birth time, the sign rising then, the sign lit up
  const spinSky = new Quaternion(), pole = new Vector3();
  const wants = (part) => (!lesson || lesson[part] ? 1 : 0);
  const here = (part, i, n) => clamp(shown[part] * n - i, 0, 1); // the i-th of n pieces
  const at = (part, n) => (shown[part] > 0 && shown[part] < 1 ? Math.min(n - 1, Math.floor(shown[part] * n)) : null); // the piece now coming in
  const arrived = () => !glide && !hours && shown.turn === 1 && shown.drop === 1 && shown.belt === wants("belt") && shown.grahas === wants("grahas") && shown.houses === 1 && low === (lesson?.east ? 1 : 0);
  const houseOf = (sign) => (sign - chart.first + 12) % 12 + 1;
  const paper = PAPER.map((c) => new Color(c)), lagnaPaper = new Color(LAGNA), countPaper = new Color(COUNT);
  let low = 0; // 1 while the lesson looks east: the temple steps down and the rising sign lights up
  let sunAlt = 30, width = 1, height = 1, spin = 0;

  const beltPoint = (lonSid, lat, r = R) => { const p = toSky(chart.sky, lonSid + chart.sky.ay, lat); return new Vector3(p[0] * r, p[1] * r, p[2] * r); };

  function placeStars() {
    if (!starRows || !chart) return;
    const drift = 50.29 / 3600 * ((+chart.date - 946728e6) / (365.25 * 864e5)); // precession since 2000
    const pos = new Float32Array(starRows.length * 3), col = new Float32Array(starRows.length * 3);
    starRows.forEach(([lon, lat, mag], i) => {
      pos.set(toSky(chart.sky, lon + drift, lat).map((x) => x * 14), i * 3);
      const b = clamp(1.05 - mag * 0.19, 0.16, 1);
      col.set([b, b, b * 0.94], i * 3);
    });
    starGeo.setAttribute("position", new BufferAttribute(pos, 3));
    starGeo.setAttribute("color", new BufferAttribute(col, 3));
  }

  function aim(m) {
    layout = m === "sky" ? [] : houses(m, chart.first);
    tiles.forEach((t, i) => {
      const d = t.userData;
      d.from.set(t.geometry.attributes.position.array);
      d.labelFrom.copy(d.label);
      if (m === "sky") {
        for (let v = 0, n = 0; v <= V; v++) for (let u = 0; u <= U; u++, n += 3) beltPoint(i * 30 + 0.35 + (u / U) * 29.3, BELT - (v / V) * 2 * BELT).toArray(d.to, n);
        d.labelTo.copy(beltPoint(i * 30 + 15, -BELT - 5, R * 1.02));
      } else {
        const h = layout[i], c = h.centre, q = h.corners, inset = 0.982;
        for (let v = 0, n = 0; v <= V; v++) for (let u = 0; u <= U; u++, n += 3) {
          const a = u / U, b = v / V;
          const x = mix(mix(q[0][0], q[1][0], a), mix(q[3][0], q[2][0], a), b), z = mix(mix(q[0][1], q[1][1], a), mix(q[3][1], q[2][1], a), b);
          const tight = h.edge.length === 3 ? 0.965 : inset;
          d.to.set([c[0] + (x - c[0]) * tight, 0, c[1] + (z - c[1]) * tight], n);
        }
        d.labelTo.set(h.label[0], 0.01, h.label[1]);
      }
    });
    const groups = {};
    chart.grahas.forEach((g) => (groups[g.sign] ||= []).push(g));
    Object.values(groups).forEach((list) => list.sort((a, b) => a.lon - b.lon).forEach((g, j) => {
      const d = byId[g.id].userData;
      d.from.copy(byId[g.id].position);
      d.r0 = d.r1;
      if (m === "sky") {
        d.r1 = 0.125 * SIZE[g.id];
        // nearer bodies ride slightly inside the belt, so two in the same place stay apart
        d.to.copy(beltPoint(g.lon, g.lat, R * { moon: 0.8, mercury: 0.86, venus: 0.91, sun: 0.97, mars: 1.03, jupiter: 1.09, saturn: 1.15, rahu: 0.97, ketu: 0.97 }[g.id]));
      } else {
        const cell = fit(layout[g.sign], list.length), [x, z] = cell.at[j];
        d.r1 = Math.min(cell.size, 0.5) * 0.36 * SIZE[g.id];
        d.cell = cell.size;
        d.to.set(x, d.r1 + 0.05, z - cell.size * (m === "north" ? 0.06 : 0.14));
      }
    }));
    mode = m;
    k0 = k;
    k1 = m === "sky" ? 0 : 1;
    cam.from = [cam.az, cam.el];
    cam.to = m === "sky" ? [-1.2, 0.36] : [0, 1.1];
    layer.classList.toggle("is-sky", m === "sky");
    layer.dataset.view = m;
    write();
  }

  function go(m, seconds = 1.9) {
    glide = null;
    shown.drop = 1;
    aim(m);
    clock = 0;
    span = still ? 0.001 : seconds;
    wait = 0;
    dirty = true;
  }

  /* text of every label for the current view */
  function write() {
    if (!chart || !text) return;
    names.forEach((n) => {
      const g = chart.by[n.id], t = text.planets[n.id];
      const room = mode === "sky" ? 0 : (byId[n.id].userData.cell || 0.6) * unit(); // pixels across its cell
      n.el.innerHTML = "";
      const b = document.createElement("b");
      b.textContent = mode === "sky" || room > 88 ? t.name : t.short;
      n.el.append(b);
      if (room > 44) n.el.append(" " + Math.floor(g.deg) + "°" + (g.retro ? " R" : ""));
      n.el.setAttribute("aria-label", t.full);
      n.el.classList.toggle("is-tiny", mode !== "sky" && room < 26);
      n.w = 0;
    });
    signs.forEach((s, i) => {
      s.el.classList.toggle("is-count", !!lesson?.houses && mode === "north");
      s.el.textContent = lesson?.houses ? (mode === "north" ? houseOf(i) : text.houses[houseOf(i)]) : mode === "north" ? i + 1 : text.signs[i];
      s.w = 0;
    });
    rising.el.textContent = text.lagna;
    rising.w = 0;
    heart.innerHTML = "";
    text.middle.forEach((line, i) => { const e = document.createElement(i ? "span" : "b"); e.textContent = line; heart.append(e); });
    dirty = true;
  }

  const unit = () => { const d = camera.position.length() || 9; return height / (2 * Math.tan((camera.fov * Math.PI) / 360) * d); };

  function look(aspect) {
    const f = Math.tan((camera.fov * Math.PI) / 360);
    const dist = mix(Math.max(2.12 / f, 2.2 / (f * aspect)), Math.max(1.95 / f, 2.18 / (f * aspect)) + 0.6, k);
    camera.position.set(Math.sin(cam.az) * Math.cos(cam.el), Math.sin(cam.el), Math.cos(cam.az) * Math.cos(cam.el)).multiplyScalar(dist);
    camera.lookAt(0, mix(0.05, -0.05, k), mix(0, 0.06, k));
    camera.aspect = aspect;
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
  }

  function pose(dt) {
    if (clock < 1) {
      clock = Math.min(1, clock + dt / span);
      const e = ease(clock);
      k = mix(k0, k1, e);
      cam.az = mix(cam.from[0], cam.to[0], e);
      cam.el = mix(cam.from[1], cam.to[1], e);
      tiles.forEach((t, i) => {
        const d = t.userData, s = ease(clamp(clock * 1.35 - (i / 12) * 0.35, 0, 1)), a = t.geometry.attributes.position;
        for (let j = 0; j < a.array.length; j++) a.array[j] = mix(d.from[j], d.to[j], s);
        a.needsUpdate = true;
        d.label.lerpVectors(d.labelFrom, d.labelTo, s);
      });
      planets.forEach((p, i) => {
        const d = p.userData, s = ease(clamp(clock * 1.35 - (i / 9) * 0.35, 0, 1));
        if (shown.drop < 1) d.hover.set(d.from.x, 0.75, d.from.z).multiplyScalar(0.85);
        p.position.lerpVectors(d.from, shown.drop < 1 ? d.hover : d.to, s);
        p.position.y += Math.sin(s * Math.PI) * 0.5 * (k0 === k1 ? 0.6 : 1);
        d.size = shown.drop < 1 ? d.r0 : mix(d.r0, d.r1, s);
      });
      if (clock === 1 && then) { wait = still ? 0 : then.wait; }
    } else if (then) {
      wait -= dt;
      if (wait <= 0) { const f = then.fn; then = null; f(); }
    }
    if (glide) {
      glide.t = still ? 1 : Math.min(1, glide.t + dt / 1.5);
      [cam.az, cam.el] = [0, 1].map((i) => mix(glide.from[i], glide.to[i], ease(glide.t)));
      if (glide.t === 1 && clock === 1) glide = null;
    }
    const step = (part, to, quick) => { shown[part] = toward(shown[part], to, still ? 1 : dt / (quick ? 0.8 : PACE[part])); };
    const rest = !glide && clock === 1; // each part waits until the camera has come to rest
    ["belt", "grahas"].forEach((part) => { if (rest || !wants(part)) step(part, wants(part), !lesson); });
    if (rest) {
      step("houses", 1, !lesson?.houses);
      step("turn", 1, !lesson?.east);
      if (shown.drop < 1) {
        step("drop", 1, !lesson?.drop);
        planets.forEach((p, i) => {
          const d = p.userData, s = ease(here("drop", i, 9));
          p.position.lerpVectors(d.hover, d.to, s);
          p.position.y += Math.sin(s * Math.PI) * 0.35;
          d.size = mix(d.r0, d.r1, s);
        });
      }
    }
    // the sky turns back while the camera swings east, then runs on to the birth time
    if (lesson?.east && chart.lagna && !still) hours = -REWIND * (glide ? Math.max(ease(glide.t), -hours / REWIND) : 1 - shown.turn);
    else hours = Math.abs(hours) < 0.02 || still ? 0 : hours * Math.exp(-dt * 7);
    if (chart) spinSky.setFromAxisAngle(pole.set(0, Math.sin(chart.lat * Math.PI / 180), -Math.cos(chart.lat * Math.PI / 180)), -hours * 15.041 * Math.PI / 180);
    tiles.forEach((t) => t.quaternion.copy(spinSky));
    starField.quaternion.copy(spinSky);
    risen = chart?.lagna && wants("lagna") ? (lesson?.east && hours ? lesson.rising(hours) : chart.lagna) : null;
    const now = { belt: at("belt", 12), grahas: at("grahas", 9), houses: at("houses", 12), drop: at("drop", 9) }, graha = now.grahas ?? now.drop;
    lit = !lesson || glide || clock < 1 ? null : lesson.houses ? (now.houses == null ? null : (chart.first + now.houses) % 12)
      : graha != null ? chart.by[planets[graha].userData.id].sign : lesson.grahas ? null : now.belt ?? (lesson.east && risen ? risen.sign : null);
    const words = !lesson || glide || clock < 1 ? "" : lesson.houses ? lesson.say({ house: now.houses == null ? null : now.houses + 1 })
      : graha != null ? lesson.say({ graha: planets[graha].userData.id }) : lesson.say({ sign: lit, hours });
    if (caption.textContent !== words) caption.textContent = words;
    low = toward(low, lesson?.east ? 1 : 0, still ? 1 : dt / 1.5);
    shrine.scale.setScalar(mix(1, 0.4, ease(low)));
    planets.forEach((p, i) => { const s = ease(here("grahas", i, 9)); p.visible = s > 0; p.scale.setScalar(Math.max(p.userData.size * s, 1e-4)); });
    if (!still) spin += dt;
    planets.forEach((p, i) => { p.userData.ball.rotation.set(mix(0.25, 1.15, k), spin * 0.22 + i, 0.12); // on the board, tilted to face the reader
      if (p.userData.ring) p.userData.ring.rotation.x = mix(-1.15, -1.25, k); });

    const sunDir = chart ? new Vector3(...toSky(chart.sky, chart.by.sun.tropical)) : new Vector3(0, 1, 0);
    const day = clamp((sunAlt + 8) / 16, 0, 1);
    const lift = Math.max(sunDir.y, 0.12);
    sunLight.position.set(mix(sunDir.x, -0.45, k), mix(day > 0.3 ? lift : 0.8, 0.86, k), mix(sunDir.z, 0.3, k)).normalize().multiplyScalar(7);
    sunLight.intensity = mix(mix(0.5, 2.5, day), 2.3, k);
    ambient.intensity = mix(mix(1.1, 1, day), 1.15, k);
    hemi.intensity = mix(mix(0.25, 0.8, day), 0.5, k);
    scene.background.copy(skyColor(sunAlt)).lerp(new Color(TABLE), k);
    // in the sky the belt is a thin veil, so nothing behind it is lost; on the board it is solid paper
    const solid = clamp(k * 2.2 - 0.6, 0, 1);
    tiles.forEach((t, i) => {
      const s = here("belt", i, 12), rises = risen?.sign === i, on = lit === i;
      t.visible = s > 0;
      t.material.color.copy(rises ? lagnaPaper : paper[i % 2]);
      if (on) t.material.color.copy(countPaper);
      t.material.opacity = s * mix((rises || on) && lesson ? 0.92 : mix(0.34, 0.6, day), 1, solid);
      t.material.depthWrite = solid === 1; t.renderOrder = solid === 1 ? 0 : 1;
    });
    starMat.opacity = (1 - clamp((sunAlt + 14) / 10, 0, 1)) * (1 - k);
    starField.visible = starMat.opacity > 0.01;
    const away = clamp(1 - k * 1.6, 0, 1);
    land.visible = away > 0.01;
    land.scale.setScalar(Math.max(away, 0.01));
    land.position.y = -(1 - away) * 0.6;
    const flat = clamp(k * 1.7 - 0.7, 0, 1);
    board.visible = flat > 0.01;
    board.scale.set(Math.max(flat, 0.01), 1, Math.max(flat, 0.01));
    board.position.y = -0.004;
    middle.visible = mode === "south" && flat > 0.9;
    middle.position.y = 0.002;
    shade.visible = flat > 0.98;
    marks.forEach((m, i) => {
      const p = planets[i];
      m.visible = p.visible && picked.includes(p.userData.id);
      if (m.visible) {
        m.position.copy(p.position);
        m.scale.setScalar(p.scale.x);
        if (k > 0.5) { m.position.y = 0.03; m.rotation.set(-Math.PI / 2, 0, 0); } else m.quaternion.copy(camera.quaternion);
        m.material.color.set(k > 0.5 || day > 0.4 ? "#b8261a" : "#f4c247");
      }
    });
  }

  const v3 = new Vector3();
  const project = (p) => { v3.copy(p).project(camera); return [(v3.x + 1) / 2 * width, (1 - v3.y) / 2 * height, v3.z]; };
  const measure = (l) => { if (!l.w) { l.w = l.el.offsetWidth || 1; l.h = l.el.offsetHeight || 1; } };
  const put = (l, x, y, show = true) => { l.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; l.el.style.visibility = show ? "" : "hidden"; l.x = x; l.y = y; l.show = show; };

  function label() {
    if (!chart) return;
    const u = unit(), steady = clock === 1 && !glide, sky = mode === "sky";
    layer.classList.toggle("moving", !steady);
    if (!steady) return;
    const boxes = [];
    const free = (x, y, w, h) => x > 2 && y > 2 && x + w < width - 2 && y + h < height - 2 && !boxes.some((b) => x < b[0] + b[2] && x + w > b[0] && y < b[1] + b[3] && y + h > b[1]);
    if (sky) planets.forEach((p) => { if (!p.visible) return; const [x, y] = project(p.position), r = p.scale.x * u * 0.8; boxes.push([x - r, y - r, r * 2, r * 2]); });
    if (chart.lagna && wants("lagna")) {
      measure(rising);
      if (sky) {
        const [x, y] = project(beltPoint((risen ?? chart.lagna).lon, BELT + 5, R).applyQuaternion(spinSky));
        const px = clamp(x - rising.w / 2, 2, width - rising.w - 2), spot = [1, 2, 0, 3, 4, -1, 5].map((q) => y - rising.h * q).find((yy) => free(px, yy, rising.w, rising.h)) ?? y - rising.h;
        put(rising, px, spot);
        boxes.push([px, spot, rising.w, rising.h]);
      } else {
        const h = layout[chart.lagna.sign];
        if (mode === "south") { const [x, y] = project(new Vector3(h.edge[3][0] + 0.06, 0, h.edge[3][1] - 0.05)); put(rising, x, y - rising.h, u > 110 || !chart.grahas.some((g) => g.sign === chart.lagna.sign)); } // the square is shaded too
        else { const [x, y] = project(new Vector3(0, 0, -2.08)); put(rising, x - rising.w / 2, y - rising.h - 3); }
      }
    } else put(rising, 0, 0, false);
    names.forEach((n, i) => {
      if (here("grahas", i, 9) < 1 || here("drop", i, 9) < 1) { put(n, 0, 0, false); return; }
      measure(n);
      const p = byId[n.id];
      if (sky) {
        const [x, y] = project(p.position), r = p.scale.x * u + 3;
        const spots = [[x - n.w / 2, y + r], [x - n.w / 2, y - r - n.h], [x + r, y - n.h / 2], [x - r - n.w, y - n.h / 2], [x + r * 0.7, y + r * 0.7], [x - r * 0.7 - n.w, y - r * 0.7 - n.h],
          [x + r * 0.7, y - r * 0.7 - n.h], [x - r * 0.7 - n.w, y + r * 0.7], [x - n.w / 2, y + r + n.h], [x - n.w / 2, y - r - n.h * 2]];
        const order = [n.at, ...spots.keys()], hit = order.find((i) => free(...spots[i], n.w, n.h));
        n.at = hit ?? n.at;
        const s = spots[n.at];
        boxes.push([s[0], s[1], n.w, n.h]);
        put(n, clamp(s[0], 2, width - n.w - 2), s[1]);
        n.el.classList.toggle("is-below", p.position.y < -0.02);
      } else {
        const d = p.userData, [x, y] = project(v3.set(d.to.x, 0, d.to.z + d.cell * (mode === "north" ? 0.24 : 0.16)).clone());
        n.el.classList.remove("is-below");
        put(n, x - n.w / 2, y);
      }
    });
    signs.forEach((s, i) => {
      if (here("belt", i, 12) < 1 || (lesson?.houses && here("houses", houseOf(i) - 1, 12) === 0)) { put(s, 0, 0, false); return; }
      measure(s);
      const spot = tiles[i].userData.label, tag = lesson?.houses && mode === "north" && layout[i].edge.length === 4; // the four middle tags sit further into their houses, clear of each other
      const [x, y] = project(tag ? new Vector3(mix(spot.x, layout[i].centre[0], 0.2), 0, mix(spot.z, layout[i].centre[1], 0.2)) : sky ? spot.clone().applyQuaternion(spinSky) : spot), a = x - s.w / 2, b = y - s.h / 2, show = !sky || free(a, b, s.w, s.h);
      if (sky && show) boxes.push([a, b, s.w, s.h]);
      put(s, a, b, show);
    });
    compass.forEach((c) => { const [x, y] = project(c.pos); put(c, x - 7, y - 9, sky && free(x - 7, y - 9, 14, 18)); });
    const [hx, hy] = project(new Vector3(0, 0, 0));
    heart.style.width = 1.8 * u + "px";
    heart.style.transform = `translate(${hx}px,${hy}px) translate(-50%,-50%)`;
    heart.style.visibility = mode === "south" ? "" : "hidden";
    layer.classList.toggle("on-dark", !sky || sunAlt < 2);
  }

  function frame(dt) {
    pose(dt);
    look(width / height);
    label();
    renderer.render(scene, camera);
  }

  /* ---- running */
  let raf = 0, last = 0, seen = true, running = true;
  function tick(now) {
    raf = requestAnimationFrame(tick);
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    if (still && !dirty && clock === 1 && !then && arrived()) return;
    dirty = false;
    frame(dt);
  }
  function run() {
    const on = seen && running && !document.hidden;
    if (on && !raf) { last = performance.now(); raf = requestAnimationFrame(tick); }
    if (!on && raf) { cancelAnimationFrame(raf); raf = 0; }
  }
  new IntersectionObserver((e) => { seen = e[e.length - 1].isIntersecting; run(); }).observe(stage);
  document.addEventListener("visibilitychange", run);
  function resize() {
    width = stage.clientWidth || 1;
    height = stage.clientHeight || 1;
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    renderer.setSize(width, height, false);
    if (chart) { look(width / height); write(); }
    dirty = true;
  }
  new ResizeObserver(resize).observe(stage);
  document.fonts?.ready.then(() => { names.concat(signs, rising).forEach((l) => { l.w = 0; }); dirty = true; });

  /* ---- turning it by hand: sideways on touch so the page still scrolls, any way with a mouse, arrow keys too */
  function turn(dx, dy) {
    if (clock < 1) return;
    glide = null;
    cam.az -= dx;
    cam.el += dy;
    if (mode === "sky") cam.el = clamp(cam.el, 0.03, 1.2);
    else { cam.az = clamp(cam.az, -0.8, 0.8); cam.el = clamp(cam.el, 0.6, 1.5); }
    dirty = true;
  }
  let hold = null;
  stage.addEventListener("pointerdown", (e) => { if (!e.target.closest("button") || e.target.closest(".kc-p")) hold = { x: e.clientX, y: e.clientY, id: e.pointerId, moved: 0 }; });
  addEventListener("pointermove", (e) => {
    if (!hold || hold.id !== e.pointerId) return;
    const dx = e.clientX - hold.x, dy = e.clientY - hold.y;
    hold.moved += Math.abs(dx) + Math.abs(dy);
    hold.x = e.clientX;
    hold.y = e.clientY;
    if (hold.moved > 5) { turn(dx * 0.008, e.pointerType === "mouse" ? dy * 0.006 : 0); stage.classList.add("is-held"); }
  });
  const drop = (e) => {
    if (!hold) return;
    if (hold.moved <= 5 && e.type === "pointerup" && !e.target.closest?.("button")) {
      const box = stage.getBoundingClientRect(), x = e.clientX - box.left, y = e.clientY - box.top;
      const near = planets.filter((p) => p.visible).map((p) => { const [px, py] = project(p.position); return [Math.hypot(px - x, py - y) - p.scale.x * unit(), p.userData.id]; }).sort((a, b) => a[0] - b[0])[0];
      onPick(near && near[0] < 12 ? near[1] : null);
    }
    hold = null;
    stage.classList.remove("is-held");
  };
  addEventListener("pointerup", drop);
  addEventListener("pointercancel", drop);
  stage.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: [-0.12, 0], ArrowRight: [0.12, 0], ArrowUp: [0, 0.08], ArrowDown: [0, -0.08] }[e.key];
    if (d && e.target === stage) { e.preventDefault(); turn(...d); }
  });

  resize();
  run();

  return {
    canvas,
    /* first: jump to this arrangement; later calls glide through the sky of the new moment, then settle on `view` */
    show(c, t, view, direct) {
      const fresh = !chart;
      chart = c;
      text = t;
      sunAlt = Math.asin(clamp(toSky(c.sky, c.by.sun.tropical)[1], -1, 1)) * 180 / Math.PI;
      placeStars();
      then = null;
      if (fresh || direct) {
        go(view, 0.001);
        pose(1);
        go(view, 0.001);
        pose(1);
      } else {
        go("sky", 1.6);
        if (view !== "sky") then = { wait: 1.9, fn: () => { go(view, 2.1); opts.onView?.(view); } };
        opts.onView?.("sky");
      }
      write();
    },
    view(m) { then = null; if (m !== mode) go(m, m !== "sky" && mode !== "sky" ? 1.1 : 1.9); },
    /* One step of the lesson: which parts are there, which arrangement, and where to look from. null ends it. */
    teach(t) {
      const before = lesson, folds = t?.drop && mode === "sky" && !still;
      lesson = t;
      then = null;
      shown.houses = t?.houses && !before?.houses ? 0 : 1;
      shown.turn = t?.east && !before?.east && chart.lagna ? 0 : 1;
      if (t && t.view !== mode) {
        go(t.view);
        if (folds) shown.drop = 0; // the belt folds first, then the grahas go to their boxes one by one
        if (t.look) cam.to = t.look;
      } else if (t?.look) {
        const full = 2 * Math.PI, az = t.look[0] + full * Math.round((cam.az - t.look[0]) / full);
        glide = { from: [cam.az, cam.el], to: [az, t.look[1]], t: 0 };
        cam.to = glide.to;
      }
      write();
    },
    pick(ids) { picked = ids; names.forEach((n) => n.el.classList.toggle("is-on", ids.includes(n.id))); dirty = true; },
    /* A square picture of the current view with its labels, for saving and sharing */
    picture(size) {
      const w = width, h = height;
      width = height = 720; // the size the labels are laid out at
      renderer.setPixelRatio(size / 720);
      renderer.setSize(720, 720, false);
      look(1);
      write();
      look(1);
      label();
      renderer.render(scene, camera);
      const out = document.createElement("canvas");
      out.width = out.height = size;
      const g = out.getContext("2d"), z = size / 720;
      g.drawImage(canvas, 0, 0, size, size);
      g.scale(z, z);
      g.textBaseline = "top";
      const draw = (l) => {
        if (!l.show) return;
        const css = getComputedStyle(l.el), pad = parseFloat(css.paddingLeft) || 0;
        if (css.backgroundColor !== "rgba(0, 0, 0, 0)") { g.fillStyle = css.backgroundColor; g.beginPath(); g.roundRect(l.x, l.y, l.w, l.h, 4); g.fill(); }
        g.font = `${l.el.querySelector("b") ? 700 : css.fontWeight} ${css.fontSize} ${css.fontFamily}`;
        g.fillStyle = css.color;
        g.fillText(l.el.textContent, l.x + pad, l.y + (l.h - parseFloat(css.fontSize)) / 2);
      };
      [...signs, ...compass, rising, ...names].forEach(draw);
      if (mode === "south") {
        const [x, y] = project(new Vector3(0, 0, 0));
        g.textAlign = "center";
        g.fillStyle = "#2a1608";
        text.middle.forEach((t, i, all) => { g.font = `${i ? 500 : 800} ${i ? 17 : 22}px ${getComputedStyle(heart).fontFamily}`; g.fillText(t, x, y + (i - all.length / 2) * 27); });
      }
      width = w;
      height = h;
      resize();
      frame(0);
      return out;
    },
    /* for filming: stop the loop and step the clock by hand */
    pause() { running = false; run(); },
    step: frame,
    turn,
    dispose() { running = false; run(); renderer.dispose(); canvas.remove(); layer.remove(); caption.remove(); },
  };
}
