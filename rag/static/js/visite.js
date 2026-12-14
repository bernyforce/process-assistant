(function () {
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; }
  // « Essayer » : terminal intégré (ttyd, 127.0.0.1) sous la carte, dans le dépôt, commande tapée mais pas lancée.
  // Le navigateur ne passe que la clé et l'index ; le script relit la commande dans la table COMMANDES.
  // « Ouvrir dans Terminal » garde l'ancienne voie (Terminal.app par osascript).
  function essayer(c, b, d) {
    var etat = el("span", "etat-terminal"), cadre = null;
    c.commandes.forEach(function (cmd, i) {
      var n = c.commandes.length > 1 ? "Essayer " + (i + 1) + "/" + c.commandes.length : "Essayer";
      var x = el("button", "bouton", n); x.title = cmd;
      x.onclick = function () {
        if (!c.terminal) { etat.textContent = "Terminal intégré indisponible (ttyd non lancé par le serveur)."; return; }
        if (!cadre) { cadre = el("iframe", "terminal"); cadre.title = "Terminal intégré"; d.appendChild(cadre); }
        cadre.src = c.terminal + "?arg=" + encodeURIComponent(c.cle) + "&arg=" + i;
        etat.textContent = "Terminal intégré ouvert sous la carte : appuie sur Entrée pour lancer.";
      };
      b.appendChild(x);
    });
    var o = el("a", "discret", "Ouvrir dans Terminal"); o.href = "#";
    o.onclick = function (e) {
      e.preventDefault(); etat.textContent = "Ouverture du Terminal…";
      fetch("/visite/terminal", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: "cle=" + encodeURIComponent(c.cle) + "&i=0" })
        .then(function (r) { return r.json(); })
        .then(function (j) { etat.textContent = j.erreur ? "Refus : " + j.erreur : (j.code === 0 ? "Terminal ouvert : appuie sur Entrée." : "Échec osascript (code " + j.code + ")"); })
        .catch(function (e) { etat.textContent = "Échec : " + e; });
    };
    b.appendChild(o); b.appendChild(etat);
  }
  // Vidéo de la carte ; si une démo de phase l'a remplacée, l'ancienne reste en petit lien.
  function lecteur(c, d) {
    if (c.video) { var v = el("video"); v.controls = true; v.preload = "metadata"; v.src = c.video; d.appendChild(v); }
    else d.appendChild(el("p", "ko", "Vidéo absente pour cette brique."));
    if (c.ancienne) { var a = el("a", "discret", "ancienne version"); a.href = c.ancienne; a.target = "_blank"; a.rel = "noopener"; var p = el("p"); p.appendChild(a); d.appendChild(p); }
  }
  function commandes(c, d) {
    c.commandes.forEach(function (cmd) { var p = el("pre", "commande"); p.appendChild(el("code", null, cmd)); d.appendChild(p); });
  }
  function carte(c) {
    var d = el("section", "card"); d.id = "brique-" + c.num;
    d.appendChild(el("h2", null, c.num + " · " + c.titre));
    d.appendChild(el("p", null, c.texte));
    lecteur(c, d);
    var q = el("p", "question", "Question d'exemple : " + c.question); d.appendChild(q);
    var b = el("p", "boutons");
    essayer(c, b, d);
    var t = el("button", null, "Tester"); b.appendChild(t); d.appendChild(b);
    commandes(c, d);
    var a = el("a", "discret", "Poser la question dans le cockpit"); a.href = c.essayer; a.target = "_blank"; a.rel = "noopener";
    var pa = el("p"); pa.appendChild(a); d.appendChild(pa);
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
  fetch("/visite/phases.json").then(function (r) { return r.json(); }).then(function (ps) {
    var z = document.getElementById("phases-videos"); z.textContent = "";
    ps.forEach(function (p) {
      var d = el("section", "card"); d.id = "video-phase-" + p.phase;
      d.appendChild(el("h3", null, (p.phase === "complet" ? "Complète" : "Phase " + p.phase) + (p.titre ? " · " + p.titre : "")));
      if (p.video) { var v = el("video"); v.controls = true; v.preload = "metadata"; v.src = p.video; d.appendChild(v); }
      else d.appendChild(el("p", "ko", "Vidéo absente pour cette phase."));
      z.appendChild(d);
    });
  }).catch(function () { var z = document.getElementById("phases-videos"); if (z) z.textContent = "Vidéos des phases indisponibles."; });
  fetch("/visite/cartes.json").then(function (r) { return r.json(); }).then(function (cs) {
    var z = document.getElementById("cartes"); z.textContent = "";
    cs.forEach(function (c) { if (c.cle !== "complet") z.appendChild(carte(c)); });
    cs.filter(function (c) { return c.cle === "complet"; }).forEach(function (c) {
      var d = el("section", "card"); d.id = "essayer-complet";
      d.appendChild(el("h2", null, c.titre)); d.appendChild(el("p", null, c.texte));
      lecteur(c, d);
      var b = el("p", "boutons"); essayer(c, b, d); d.appendChild(b); commandes(c, d);
      z.insertBefore(d, z.firstChild);
    });
  });
})();
