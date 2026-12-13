(function () {
  var t = "macos";
  try { t = localStorage.getItem("odtheme") || t; } catch (e) {}
  document.documentElement.setAttribute("data-theme", t);
  window.setTheme = function (n) {
    document.documentElement.setAttribute("data-theme", n);
    try { localStorage.setItem("odtheme", n); } catch (e) {}
    document.querySelectorAll(".theme-selector button").forEach(function (b) { b.classList.toggle("on", b.dataset.t === n); });
  };
  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".theme-selector button").forEach(function (b) { b.onclick = function () { setTheme(b.dataset.t); }; });
    setTheme(document.documentElement.getAttribute("data-theme"));
  });
})();
