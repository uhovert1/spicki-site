// Поиск по вкусам на странице табаков: прячет строки и пустые бренды, без перезагрузки.
(function () {
  var box = document.querySelector(".tb-search"), none = document.querySelector(".tb-none");
  if (!box) return;
  box.hidden = false;
  box.addEventListener("input", function () {
    var q = box.value.trim().toLowerCase(), any = false;
    document.querySelectorAll("[data-brand]").forEach(function (sec) {
      var shown = 0, brand = (sec.querySelector("h3").textContent || "").toLowerCase();
      sec.querySelectorAll("li").forEach(function (li) {
        var ok = !q || li.getAttribute("data-s").indexOf(q) >= 0 || brand.indexOf(q) >= 0;
        li.hidden = !ok; if (ok) shown++;
      });
      sec.hidden = !shown; if (shown) any = true;
    });
    none.hidden = any;
  });
})();
