/* The second share button (templates/_share.html, and the leaf in app.js): opens the device's share sheet,
 * or copies the link where the browser has none. Listens on the document because app.js redraws the leaf. */
(function () {
  var sheet = !!navigator.share;
  if (sheet) document.documentElement.classList.add("can-share");

  function legacyCopy(text) {
    var t = document.createElement("textarea");
    t.value = text;
    t.style.position = "fixed";
    t.style.opacity = "0";
    document.body.appendChild(t);
    t.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) {}
    t.remove();
    return ok;
  }
  function copy(text) {
    if (!navigator.clipboard) return Promise.resolve(legacyCopy(text));
    return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return legacyCopy(text); });
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".share-more");
    if (!b) return;
    var url = b.getAttribute("data-share-url");
    if (sheet) {
      navigator.share({ title: document.title, text: b.getAttribute("data-share-text"), url: url + "?utm_source=share_sheet&utm_medium=share" })
        .catch(function () {}); // closing the sheet also rejects
      return;
    }
    var label = b.querySelector(".share-copy");
    copy(url + "?utm_source=copy_link&utm_medium=share").then(function (ok) {
      label.setAttribute("role", "status");
      label.textContent = ok ? "Link copied" : "Could not copy";
      setTimeout(function () { label.textContent = "Copy link"; }, 2500);
    });
  });
})();
