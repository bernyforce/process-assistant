(function () {
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; }
  function carte(c) {
    var d = el("section", "card"); d.id = "brique-" + c.num;
    d.appendChild(el("h2", null, c.num + " · " + c.titre));
    d.appendChild(el("p", null, c.texte));
    if (c.video) { var v = el("video"); v.controls = true; v.preload = "metadata"; v.src = c.video; d.appendChild(v); }
    else d.appendChild(el("p", "ko", "Vidéo absente pour cette brique."));
    var q = el("p", "question", "Question d'exemple : " + c.question); d.appendChild(q);
    var b = el("p", "boutons");
    var a = el("a", "bouton", "Essayer"); a.href = c.essayer; a.target = "_blank"; a.rel = "noopener"; b.appendChild(a);
    var t = el("button", null, "Tester"); b.appendChild(t); d.appendChild(b);
    var nbs = c.notebooks || [];
    var nb = el("details", "notebooks");
    nb.appendChild(el("summary", null, "Notebooks (" + nbs.length + ")"));
    var tb = el("table", "nb"), hd = el("tr");
    ["Phase", "Local", "Colab"].forEach(function (h) { hd.appendChild(el("th", null, h)); });
    tb.appendChild(hd);
    nbs.forEach(function (n) {
      var tr = el("tr");
      tr.appendChild(el("td", null, n.phase + (n.titre ? " · " + n.titre : "")));
      var l = el("a", null, "Ouvrir"); l.href = n.local;
      var k = el("a", null, "Colab"); k.href = n.colab; k.target = "_blank"; k.rel = "noopener";
      var t1 = el("td"); t1.appendChild(l); tr.appendChild(t1);
      var t2 = el("td"); t2.appendChild(k); tr.appendChild(t2);
      tb.appendChild(tr);
    });
    nb.appendChild(tb); d.appendChild(nb);
    var res = el("div", "resultat"); d.appendChild(res);
    t.onclick = function () {
      t.disabled = true; res.textContent = "Test en cours…";
      fetch("/visite/tester", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: "cle=" + encodeURIComponent(c.cle) })
        .then(function (r) { return r.json(); })
        .then(function (j) {
          res.textContent = "";
          var v = el("p", j.verdict === "PASS" ? "ok" : "ko", (j.verdict || "FAIL") + " (code " + j.code + ") : " + (j.commande || j.erreur || ""));
          res.appendChild(v); res.appendChild(el("pre", null, j.sortie || ""));
        })
        .catch(function (e) { res.textContent = "FAIL : " + e; })
        .finally(function () { t.disabled = false; });
    };
    return d;
  }
  fetch("/visite/cartes.json").then(function (r) { return r.json(); }).then(function (cs) {
    var z = document.getElementById("cartes"); z.textContent = "";
    cs.forEach(function (c) { z.appendChild(carte(c)); });
  });
})();
