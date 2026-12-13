(function () {
  var t = "macos";
  try { t = localStorage.getItem("odtheme") || t; } catch (e) {}
  document.documentElement.setAttribute("data-theme", t);
  window.setTheme = function (n) {
    document.documentElement.setAttribute("data-theme", n);
    try { localStorage.setItem("odtheme", n); } catch (e) {}
    var s = document.querySelector("select.theme-selector");
    if (s) s.value = n;
  };
  document.addEventListener("DOMContentLoaded", function () {
    var s = document.querySelector("select.theme-selector");
    if (s) s.onchange = function () { setTheme(s.value); };
    setTheme(document.documentElement.getAttribute("data-theme"));
  });
})();
