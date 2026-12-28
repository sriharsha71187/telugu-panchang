/* The birthplace box: a text field with a list of matching towns from places.json (tools/birth_places.py).
 * main.js has its own older copy of this. fail(message) shows or clears the error under the field. */
export const plain = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();

export function placeBox(box, list, url, fail) {
  const names = (() => { try { return new Intl.DisplayNames(["en"], { type: "region" }); } catch (e) { return null; } })();
  let places = null, fetching = null, chosen = null, options = [], active = -1, asked = 0;
  const load = () => (fetching ||= fetch(url).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
    places = d.places.map(([name, st, cc, lat, lon, tz, also]) => ({ name, lat, lon, tz: d.zones[tz],
      where: [d.states[st], names ? names.of(cc) : cc].filter((x) => x && x !== name).join(", "), keys: [plain(name), ...(also ? plain(also).split(", ") : [])] }));
  }).catch((e) => { fetching = null; throw e; }));

  function search(q) {
    const [head, ...rest] = plain(q).split(",").map((s) => s.trim()), tail = rest.join(" "), found = [[], [], []];
    if (head.length < 2) return [];
    for (const p of places) {
      if (tail && !plain(p.where).replace(/,/g, "").includes(tail)) continue;
      const rank = p.keys.some((k) => k === head) ? 0 : p.keys.some((k) => k.startsWith(head)) ? 1 : p.keys.some((k) => k.includes(" " + head)) ? 2 : -1;
      if (rank >= 0) found[rank].push(p);
    }
    return found.flat().slice(0, 7);
  }
  function mark(i) {
    active = i;
    [...list.children].forEach((li, j) => li.setAttribute("aria-selected", j === i));
    if (i >= 0) box.setAttribute("aria-activedescendant", list.children[i].id); else box.removeAttribute("aria-activedescendant");
  }
  function close() { list.hidden = true; box.setAttribute("aria-expanded", "false"); mark(-1); }
  function choose(p) { chosen = p; box.value = `${p.name}, ${p.where}`; fail(""); close(); }
  async function suggest() {
    const turn = ++asked;
    chosen = null;
    try { await load(); } catch (e) { fail("The list of places did not load. Check your connection and type again."); return; }
    if (turn !== asked) return;
    options = search(box.value);
    list.replaceChildren(...options.map((p, i) => {
      const li = document.createElement("li"), b = document.createElement("b"), s = document.createElement("span");
      b.textContent = p.name; s.textContent = p.where; li.append(b, s);
      li.id = list.id + "-" + i;
      li.setAttribute("role", "option");
      li.addEventListener("pointerdown", (e) => { e.preventDefault(); choose(p); });
      return li;
    }));
    fail(!options.length && box.value.trim().length > 2 ? "No match. Try the nearest larger town." : "");
    list.hidden = !options.length;
    box.setAttribute("aria-expanded", String(!!options.length));
    mark(options.length ? 0 : -1);
  }
  const settle = () => { if (!chosen && places) { const hit = search(box.value)[0]; if (hit && hit.keys.includes(plain(box.value.split(",")[0]))) choose(hit); } };
  box.addEventListener("focus", () => { load().catch(() => {}); });
  box.addEventListener("input", suggest);
  box.addEventListener("blur", () => { settle(); close(); });
  box.addEventListener("keydown", (e) => {
    if (list.hidden) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); mark((active + (e.key === "ArrowDown" ? 1 : options.length - 1)) % options.length); }
    if (e.key === "Enter" && active >= 0) { e.preventDefault(); choose(options[active]); }
    if (e.key === "Escape") close();
  });
  return () => { settle(); return chosen; };
}
