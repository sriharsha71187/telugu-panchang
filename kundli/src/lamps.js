/* The ring of 27 lamps above the list of birth stars. The Moon stays about a day with each star. One lamp burns: the star the
 * Moon is with now, or the birth star once there is a chart. Tapping another shows its deity. */
const DIYA = '<svg viewBox="0 0 32 32" aria-hidden="true"><path class="l-flame" d="M16 2c4 5 5 8 5 10.5a5 5 0 0 1-10 0C11 10 12 7 16 2Z"/><path class="l-bowl" d="M4 18h24c-1 7-6 10-12 10S5 25 4 18Z"/></svg>';

/* stars = [{ name, native, deity: [who, what] }]; the returned show(n, lead) lights a lamp */
export function lamps(ring, say, stars, lang, onPick) {
  const buttons = stars.map((s, i) => {
    const b = document.createElement("button"), a = (i / 27) * 2 * Math.PI;
    b.type = "button";
    b.setAttribute("aria-label", s.name);
    b.style.left = 50 + 44.5 * Math.sin(a) + "%";
    b.style.top = 50 - 44.5 * Math.cos(a) + "%";
    b.innerHTML = DIYA;
    b.addEventListener("click", () => onPick(i));
    /* one stop for the Tab key; the arrow keys go round the ring */
    b.addEventListener("keydown", (e) => {
      const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: 26, ArrowUp: 26 }[e.key];
      if (step) { e.preventDefault(); onPick((i + step) % 27); buttons[(i + step) % 27].focus(); }
    });
    ring.append(b);
    return b;
  });
  const line = (cls, text, code) => { const p = document.createElement("p"); p.className = cls; p.textContent = text; if (code) p.lang = code; return p; };
  return (n, lead) => {
    buttons.forEach((b, i) => { b.setAttribute("aria-pressed", String(i === n)); b.tabIndex = i === n ? 0 : -1; });
    const s = stars[n];
    say.replaceChildren(line("l-lead", lead), ...(s.native ? [line("l-star", s.native, lang), line("l-en", s.name)] : [line("l-star", s.name)]),
      line("l-deity", s.deity[0][0].toUpperCase() + s.deity[0].slice(1)), line("l-what", s.deity[1]));
  };
}
