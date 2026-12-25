/* The muhurat page (templates/ceremonies.html): one ceremony at a time, no past days, and filters by birth star and weekend. */
window.MUHURAT = function (tz, weekend) {
  var FIRST = 10; // dates shown before "Show all"
  var $ = function (id) { return document.getElementById(id); };
  var all = function (sel, el) { return [].slice.call((el || document).querySelectorAll(sel)); };
  var tabs = all("#cer-tabs a"), form = $("cer-form"), open = {};
  var today = new Intl.DateTimeFormat("en-CA", { timeZone: tz, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());

  // Tara Bala: count from the birth star to the day's star, in nines. The 3rd, 5th and 7th are avoided.
  function clashes(day, birth, key) {
    var tara = ((day - birth + 27) % 27) % 9;
    return tara === 2 || tara === 4 || tara === 6 || (key === "haircut" && day === birth);
  }

  function apply() {
    var key = location.hash.slice(1), sec = $(key);
    if (!sec || !sec.classList.contains("cer")) { sec = document.querySelector(".cer"); key = sec.id; }
    all(".cer").forEach(function (s) { s.classList.toggle("is-on", s === sec); });
    tabs.forEach(function (a) {
      if (a.getAttribute("href") === "#" + key) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
    var stars = [$("cer-star").value, $("cer-star2").value].filter(Boolean).map(Number), wk = $("cer-wk").checked, n = 0;
    all("li[data-d]", sec).forEach(function (li) {
      var d = li.getAttribute("data-d"), ok = d >= today && (!wk || weekend.indexOf(new Date(d + "T12:00:00Z").getUTCDay()) >= 0), left = 0;
      all("p[data-n]", li).forEach(function (p) {
        var bad = stars.some(function (s) { return clashes(+p.getAttribute("data-n"), s, key); });
        p.hidden = bad;
        if (!bad) left++;
      });
      ok = ok && left > 0;
      if (ok) n++;
      li.hidden = !ok || (n > FIRST && !open[key]);
    });
    all(".cer-month", sec).forEach(function (m) { m.hidden = !m.querySelector("li:not([hidden])"); });
    var more = sec.querySelector(".cer-more");
    more.hidden = n <= FIRST || !!open[key];
    more.textContent = "Show all " + n + " dates";
    $("cer-msg").textContent = n ? n + (n === 1 ? " date" : " dates") + (stars.length || wk ? " fit your choices." : " from today on. Add a birth star to narrow them down.")
      : stars.length || wk ? "No date fits. Try without the weekend or one of the stars." : "";
  }

  document.documentElement.classList.add("cer-js");
  form.hidden = false;
  form.addEventListener("change", apply);
  form.addEventListener("submit", function (e) { e.preventDefault(); });
  tabs.forEach(function (a) {
    a.addEventListener("click", function (e) { // switch in place: a jump to the section would hide the tabs
      e.preventDefault();
      history.replaceState(null, "", a.getAttribute("href"));
      apply();
    });
  });
  all(".cer-more").forEach(function (b) {
    b.addEventListener("click", function () {
      var sec = b.closest(".cer"), next = all("li[data-d]", sec).filter(function (li) { return !li.hidden; }).pop();
      open[sec.id] = true;
      apply();
      // keep the keyboard where the list goes on
      next.tabIndex = -1;
      next.focus({ preventScroll: true });
    });
  });
  window.addEventListener("hashchange", apply);
  apply();
};
