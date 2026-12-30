// The app's role selection screen (RoleSelectionScreen), rebuilt from its code: same rules, weights, timings and curves
(function () {
  "use strict";
  var pan = document.querySelector(".panneau"); if (!pan) return;
  var calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var un = function (s, r) { return (r || pan).querySelector(s); }, tous = function (s, r) { return Array.prototype.slice.call((r || pan).querySelectorAll(s)); };
  var creer = function (nom, classe, dedans) { var x = document.createElement(nom); if (classe) x.className = classe; if (dedans) x.innerHTML = dedans; if (nom === "button") x.type = "button"; return x; };
  var DEHORS = "cubic-bezier(.33,1,.68,1)", ENTRE = "cubic-bezier(.45,0,.55,1)", GLISSE = "cubic-bezier(.42,0,.58,1)";
  // Web animation that always ends, whatever the browser does with it
  var animer = function (x, etapes, ms, courbe, apres) {
    var fini = false, finir = function () { if (!fini) { fini = true; if (apres) apres(); } };
    if (calme || !x.animate) return finir();
    var a = x.animate(etapes, { duration: ms, easing: courbe || "linear", fill: "both" }); a.onfinish = function () { finir(); if (x.isConnected) a.cancel(); }; setTimeout(finir, ms + 400); return a;
  };

  var vue = un(".vue"), liste = un(".liste"), recap = un(".recap"), calque = un(".calque"), jauge = un(".jauge"), dit = un(".niveau"), mot = un(".mot"), corbeille = un(".corbeille i");
  var total = +pan.dataset.joueurs, dits = JSON.parse(pan.dataset.textes), loups = +un("[data-loups]").textContent, reste = 0, ordre = [], cartes = {}, images = {}, noms = {};
  var pas = tous(".pas-a-pas button"), u = function () { return vue.clientWidth / 390; };
  tous(".carte").forEach(function (c) { var id = c.dataset.role; cartes[id] = c; images[id] = un("img", c).getAttribute("src"); noms[id] = un("b", c).textContent; if (c.getAttribute("aria-pressed") === "true") ordre.push(id); });
  [["werewolf", ".loups"], ["villager", ".villageois"]].forEach(function (x) { images[x[0]] = un(x[1] + " img").getAttribute("src"); });
  var est = function (id) { return ordre.indexOf(id) >= 0; }, chezLoups = function (id) { return !!un(".camp-werewolf", cartes[id]); };
  var meute = function () { return loups + ordre.filter(chezLoups).length; };
  pan.addEventListener("touchstart", function () {}, { passive: true }); // lets iOS show the pressed buttons

  // Texts of the sheets, loaded when the screen gets near
  var textes, charger = function () { return textes || (textes = fetch(pan.dataset.fiches, { cache: "no-cache" }).then(function (r) { return r.json(); }).catch(function (x) { textes = null; throw x; })); };
  if (window.IntersectionObserver) { var veille = new IntersectionObserver(function (v) { if (v[0].isIntersecting) { veille.disconnect(); charger().catch(function () {}); } }, { rootMargin: "600px" }); veille.observe(pan); }

  /* ---- Header: folds with the scroll, comes back as soon as one goes up, settles on the closest end ---- */
  var pli = 0, dernier = 0, repos, plier = function (x) { pli = x; vue.style.setProperty("--pli", x); };
  var caler = function () { if (pli > 0 && pli < 1 && dernier >= 84 * u()) { vue.classList.add("cale"); plier(pli < 0.5 ? 0 : 1); } };
  liste.addEventListener("scroll", function () {
    var y = Math.min(liste.scrollHeight - liste.clientHeight, Math.max(0, liste.scrollTop)), dy = y - dernier; dernier = y;
    if (dy) { vue.classList.remove("cale"); plier(Math.min(1, Math.max(0, pli + dy / (84 * u())))); }
    clearTimeout(repos); repos = setTimeout(caler, 140);
  }, { passive: true });

  /* ---- Toast ---- */
  var minuteur, taire = function () { clearTimeout(minuteur); mot.classList.remove("vu"); };
  var annoncer = function (t) { clearTimeout(minuteur); mot.textContent = t; mot.classList.add("vu"); minuteur = setTimeout(taire, 2500); };

  /* ---- Recap ---- */
  var RESSORT = [{ transform: "scale(1)", offset: 0 }]; // 1 -> 1.35 in 110 ms, then the app's spring (stiffness 665, damping 13)
  for (var k = 0; k <= 40; k++) { var s = k * 0.02, w = 24.96; RESSORT.push({ transform: "scale(" + (1 + 0.35 * Math.exp(-6.5 * s) * (Math.cos(w * s) + 6.5 / w * Math.sin(w * s))).toFixed(4) + ")", offset: (110 + k * 20) / 910 }); }
  var vignettes = {}; tous("button", recap).forEach(function (b) { vignettes[b.dataset.id] = b; });
  var pastille = function (b, n) {
    var e = un("em", b), avant = e ? +e.textContent : 1; if (avant === n) return;
    if (n < 2) { if (e) e.remove(); return; }
    if (!e) { e = creer("em"); b.appendChild(e); } e.textContent = n; animer(e, RESSORT, 910);
  };
  var fin = function () { return Math.max(0, recap.scrollWidth - recap.clientWidth); };
  var recapituler = function (volante) {
    var entrees = [["werewolf", loups], ["villager", reste]].concat(ordre.map(function (id) { return [id, 1]; })).filter(function (x) { return x[1]; });
    var avant = {}, garde = {}, zone = recap.getBoundingClientRect(); Object.keys(vignettes).forEach(function (id) { avant[id] = vignettes[id].getBoundingClientRect(); }); entrees.forEach(function (x) { garde[x[0]] = 1; });
    var neuve = null;
    Object.keys(vignettes).forEach(function (id) { // leaves: shrinks where it was
      if (garde[id]) return; var b = vignettes[id], r = avant[id], v = vue.getBoundingClientRect(); delete vignettes[id]; b.remove();
      if (b.classList.contains("cache") || r.right < zone.left || r.left > v.right) return;
      var f = creer("div", "tenue"); f.appendChild(un("img", b)); f.style.left = r.left - v.left + "px"; f.style.top = r.top - v.top + "px"; if (calme) return; calque.appendChild(f);
      animer(f, [{ transform: "scale(1)" }, { transform: "scale(0)" }], 180, ENTRE, function () { f.remove(); });
    });
    entrees.forEach(function (x, i) {
      var id = x[0], b = vignettes[id];
      if (!b) { b = vignettes[id] = creer("button"); b.dataset.id = id; var im = creer("img"); im.src = images[id]; im.alt = ""; b.appendChild(im); tenir(b); neuve = b; if (id === volante) b.classList.add("cache"); else animer(b, [{ transform: "scale(0)" }, { transform: "scale(1)" }], 200, ENTRE); }
      if (recap.children[i] !== b) recap.insertBefore(b, recap.children[i] || null);
      pastille(b, x[1]); b.setAttribute("aria-label", x[1] + " " + (noms[id] || (id === "villager" ? (x[1] > 1 ? dits.plusieurs : dits.un) : un(".loups>b").textContent)));
    });
    recap.classList.toggle("deborde", recap.scrollWidth > Math.ceil(vue.clientWidth - 32 * u()) + 1);
    Object.keys(avant).forEach(function (id) { var b = vignettes[id]; if (!b) return; var dx = avant[id].left - b.getBoundingClientRect().left; if (Math.abs(dx) > 0.5) animer(b, [{ transform: "translateX(" + dx + "px)" }, { transform: "none" }], 220, ENTRE); });
    if (neuve) recap.scrollTo({ left: recap.lastElementChild === neuve ? fin() : 0, behavior: calme ? "auto" : "smooth" });
  };

  // A copy of the art flies from the card to its thumbnail: x eases out, y eases in, so the path bends
  var voler = function (id) {
    var b = vignettes[id], v = vue.getBoundingClientRect(), a = cartes[id].getBoundingClientRect(), p = b.getBoundingClientRect(), r = recap.getBoundingClientRect();
    var x = r.left + b.offsetLeft - (recap.classList.contains("deborde") ? fin() : 0); // where it will stop once the strip has scrolled
    var vol = creer("div", "vol", "<div><div><img alt=''></div></div>"), y = vol.firstChild, z = y.firstChild; z.firstChild.src = images[id];
    vol.style.cssText = "left:" + (a.left - v.left) + "px;top:" + (a.top - v.top) + "px;width:" + a.width + "px;height:" + a.height + "px"; calque.appendChild(vol);
    var arriver = function () { vol.remove(); b.classList.remove("cache"); };
    animer(vol, [{ transform: "none" }, { transform: "translateX(" + (x + p.width / 2 - a.left - a.width / 2) + "px)" }], 380, DEHORS);
    animer(z, [{ transform: "none" }, { transform: "scale(" + p.width / a.width + "," + p.height / a.height + ")" }], 380, DEHORS);
    animer(y, [{ transform: "none" }, { transform: "translateY(" + (p.top + p.height / 2 - a.top - a.height / 2) + "px)" }], 380, "cubic-bezier(.11,0,.5,0)", arriver);
  };

  /* ---- The deck ---- */
  var compter = function (volante) {
    reste = total - loups - ordre.length;
    var score = ordre.reduce(function (s, id) { return s + +cartes[id].dataset.poids; }, reste - 6 * loups), a = Math.abs(score);
    var niveau = a <= 3 ? "balanced" : (score > 0 ? "villagers" : "werewolves") + (a >= 9 ? "Strong" : "");
    jauge.style.setProperty("--x", Math.max(0, Math.min(1, 0.5 - score * 0.055)).toFixed(3));
    if (dit.dataset.niveau !== niveau) { dit.dataset.niveau = niveau; dit.firstElementChild.textContent = dits[niveau]; }
    Object.keys(cartes).forEach(function (id) { cartes[id].setAttribute("aria-pressed", est(id)); });
    un("[data-loups]").textContent = loups; un(".loups").classList.toggle("plus-aucun", !loups);
    var v = un(".villageois"), o = un("[data-villageois]"); o.textContent = reste; un(".reste b").textContent = reste > 1 ? dits.plusieurs : dits.un;
    v.classList.toggle("plus-aucun", !reste); o.hidden = un(".reste").hidden = !reste; un(".complet").hidden = !!reste;
    pas[0].disabled = !loups || meute() < 2; pas[1].disabled = !reste || (meute() + 1) * 2 > total;
    recapituler(volante);
  };
  var valide = function (ajout) { return reste >= ajout.length && (meute() + ajout.filter(chezLoups).length) * 2 <= total; };
  // Adds or removes a role; false when the deck did not change
  var toucher = function (id) {
    var lie = id === "white_rabbit" || id === "red_riding_hood", retenu = ["red_riding_hood", "white_rabbit"].filter(est);
    if (est(id)) {
      if (id === "hunter" && retenu.length) { taire(); ouvrirFenetre(retenu.length > 1 ? "bloque" : retenu[0] + "_bloque", retenu.length > 1 ? null : retenu[0]); return false; }
      ordre.splice(ordre.indexOf(id), 1); taire(); compter(); return true;
    }
    if (lie && !est("hunter")) {
      taire(); if (!valide([id, "hunter"])) { ouvrirFenetre(id + "_plein", id); return false; }
      ordre.push(id, "hunter"); compter(); ouvrirFenetre(id + "_ajoute", id); return true;
    }
    if (!valide([id])) {
      if (!chezLoups(id) || !loups || reste < 0 || meute() * 2 > total) { annoncer(dits.plein); return false; }
      loups--; // too many wolves: the special wolf takes a werewolf's seat
    }
    ordre.push(id); taire(); compter(calme ? null : id); if (!calme) voler(id); return true;
  };
  pas.forEach(function (b) { b.addEventListener("click", function () { if (b.dataset.sens < 0) taire(); loups += +b.dataset.sens; compter(); }); });
  Object.keys(cartes).forEach(function (id) { // a long press opens the role, as in the app
    var c = cartes[id], long, tenu = false, lacher = function () { clearTimeout(long); };
    c.addEventListener("pointerdown", function () { tenu = false; lacher(); long = setTimeout(function () { tenu = true; ouvrirFiche(id); }, 500); });
    ["pointerup", "pointercancel", "pointerleave"].forEach(function (n) { c.addEventListener(n, lacher); }); c.addEventListener("contextmenu", function (x) { x.preventDefault(); });
    c.addEventListener("click", function (x) { if (tenu && x.detail) { tenu = false; return; } toucher(id); });
  });
  tous("[data-fiche]").forEach(function (b) { b.addEventListener("click", function () { ouvrirFiche(b.dataset.fiche); }); });
  var partir = function () { var f = document.querySelector(".fin"); if (f) f.scrollIntoView({ behavior: calme ? "auto" : "smooth" }); };
  un(".jouer").addEventListener("click", function () { if (est("thief")) ouvrirFenetre("thief", "thief", partir); else partir(); });

  /* ---- A thumbnail dragged up to the trash ---- */
  var enMain = null;
  function tenir(b) {
    var id = b.dataset.id, depart = null, traine = false; b.draggable = false; if (id === "villager") b.style.touchAction = "auto";
    b.addEventListener("dragstart", function (x) { x.preventDefault(); });
    b.addEventListener("pointerdown", function (x) { if (x.button || enMain) return; traine = false; if (id === "villager" || (id === "werewolf" && pas[0].disabled) || b.classList.contains("cache")) return; depart = { x: x.clientX, y: x.clientY, n: x.pointerId }; });
    var bouger = function (x) {
      if (!depart || x.pointerId !== depart.n) return; var dx = x.clientX - depart.x, dy = x.clientY - depart.y, o = u();
      if (!enMain) {
        if (dy > 8 * o || (recap.classList.contains("deborde") && Math.abs(dx) > 12 * o && dy > -8 * o)) { depart = null; return; }
        if (dy > -8 * o) return;
        var r = b.getBoundingClientRect(), v = vue.getBoundingClientRect(), c = corbeille.getBoundingClientRect(); try { b.setPointerCapture(x.pointerId); } catch (e) {}
        var f = creer("div", "tenue"); f.appendChild(un("img", b).cloneNode()); f.style.left = r.left - v.left + "px"; f.style.top = r.top - v.top + "px"; f.style.transition = "transform .12s"; calque.insertBefore(f, calque.firstChild);
        enMain = { f: f, vx: c.left + c.width / 2 - r.left - r.width / 2, vy: c.top + c.height / 2 - r.top - r.height / 2, dedans: false }; traine = true; taire(); vue.classList.add("glisse"); if (id !== "werewolf" || loups === 1) b.classList.add("cache");
      }
      dy = Math.min(0, dy); var m = enMain, dedans = Math.hypot(dx - m.vx, dy - m.vy) < (m.dedans ? 56 : 40) * o;
      if (dedans !== m.dedans) { m.dedans = dedans; m.f.style.transition = "transform .18s,opacity .18s"; vue.classList.toggle("dessus", dedans); }
      m.f.style.opacity = dedans ? 0.45 : 1; m.f.style.transform = dedans ? "translate(" + m.vx + "px," + m.vy + "px) scale(.77)" : "translate(" + dx + "px," + dy + "px) scale(1.4)";
    };
    var poser = function (x) {
      if (!depart || x.pointerId !== depart.n) return; depart = null; if (!enMain) return;
      var m = enMain, sorti = false; enMain = null; vue.classList.remove("glisse", "dessus");
      if (m.dedans && x.type === "pointerup") { if (id === "werewolf") { if (!pas[0].disabled) { loups--; compter(); sorti = true; } } else sorti = toucher(id); }
      var de = getComputedStyle(m.f).transform; m.f.style.transition = "none"; if (de === "none") de = "translate(0)";
      animer(m.f, [{ transform: de }, { transform: sorti ? "translate(" + m.vx + "px," + m.vy + "px) scale(0)" : "none" }], sorti ? 160 : 200, ENTRE, function () { m.f.remove(); b.classList.remove("cache"); });
    };
    b.addEventListener("pointermove", bouger); b.addEventListener("pointerup", poser); b.addEventListener("pointercancel", poser);
    b.addEventListener("click", function () { if (traine) { traine = false; return; } ouvrirFiche(id); });
  }

  /* ---- Sheets: a role's page, and the notices at the bottom ---- */
  var ouvert = null, croix = function (t) { var b = creer("button", "croix", un("template.croix").innerHTML); b.setAttribute("aria-label", t.fermer); return b; };
  var portrait = function (r) { return '<div class="portrait"><img src="' + images[r.id].replace("-360", "") + '" alt="" loading="lazy">'; };
  var badge = function (id) { return un(id === "werewolf" ? ".jauge .camp-werewolf" : id === "villager" ? ".jauge .camp-villager" : '[data-role="' + id + '"] [class^=camp-]').outerHTML; };
  var montrer = function (x, fermer, foyer) { var avant = document.activeElement; tous(".liste,.pied-ecran").forEach(function (e) { e.inert = true; }); ouvert = { fermer: fermer, rendre: function () { ouvert = null; tous(".liste,.pied-ecran").forEach(function (e) { e.inert = false; }); if (avant && avant.focus) avant.focus({ preventScroll: true }); } }; x.setAttribute("role", "dialog"); foyer.focus({ preventScroll: true }); };
  pan.addEventListener("keydown", function (x) { if (x.key === "Escape" && ouvert) { x.stopPropagation(); ouvert.fermer(); } });

  function ouvrirFiche(id) {
    charger().then(function (t) {
      if (ouvert) return; var n = Math.max(0, t.roles.findIndex(function (r) { return r.id === id; })), x = creer("div", "carnet"), nom = creer("b"), points = creer("div", "points", t.roles.map(function () { return "<i></i>"; }).join("") + '<i class="ici"></i>'), pages = creer("div", "pages"), q = croix(t);
      t.roles.forEach(function (r) { var p = creer("div", "", portrait(r) + badge(r.id) + (r.alpha ? "<em></em>" : "") + "</div><span></span>"); if (r.alpha) un("em", p).textContent = t.badge; un("span", p).textContent = r.dit; if (r.merci) { var m = creer("small"); m.textContent = r.merci; p.appendChild(m); } pages.appendChild(p); });
      [nom, points, pages, q].forEach(function (e) { x.appendChild(e); }); vue.appendChild(x);
      var ici = points.lastChild, suivre = function () { // the pill stretches towards the next dot, then lets go of the first
        var f = pages.scrollLeft / pages.clientWidth, i = Math.floor(f), p = f - i, o = u(); ici.style.left = (i * 16 + Math.max(0, p - 0.5) * 32) * o + "px"; ici.style.width = (8 + (p < 0.5 ? p : 1 - p) * 32) * o + "px"; nom.textContent = t.roles[Math.min(t.roles.length - 1, Math.max(0, Math.round(f)))].nom;
      };
      pages.scrollLeft = n * pages.clientWidth; suivre(); pages.addEventListener("scroll", suivre, { passive: true });
      pages.addEventListener("keydown", function (e) { var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0; if (d) { e.preventDefault(); pages.scrollBy({ left: d * pages.clientWidth, behavior: calme ? "auto" : "smooth" }); } }); pages.tabIndex = 0;
      souris(pages);
      var fermer = function () { if (!ouvert) return; ouvert.rendre(); animer(x, [{ transform: "none" }, { transform: "translateY(100%)" }], 400, DEHORS, function () { x.remove(); }); };
      q.addEventListener("click", fermer); montrer(x, fermer, q); animer(x, [{ transform: "translateY(100%)" }, { transform: "none" }], 450, "cubic-bezier(.2,.8,.2,1)");
    }).catch(function () {});
  }
  // With a mouse, the pages are dragged as with a finger
  function souris(x) {
    var de = null; x.addEventListener("pointerdown", function (e) { if (e.pointerType === "mouse" && !e.button) { de = { x: e.clientX, l: x.scrollLeft }; x.style.scrollSnapType = "none"; x.setPointerCapture(e.pointerId); } });
    x.addEventListener("pointermove", function (e) { if (de) x.scrollLeft = de.l - (e.clientX - de.x); });
    ["pointerup", "pointercancel"].forEach(function (n) { x.addEventListener(n, function (e) { if (!de) return; var d = e.clientX - de.x, p = Math.round(de.l / x.clientWidth) - (Math.abs(d) > x.clientWidth * 0.15 ? Math.sign(d) : 0); de = null; x.scrollTo({ left: p * x.clientWidth, behavior: calme ? "auto" : "smooth" }); setTimeout(function () { if (!de) x.style.scrollSnapType = ""; }, 600); }); });
  }

  function ouvrirFenetre(quoi, role, apres) {
    charger().then(function (t) {
      if (ouvert) return; var fond = creer("div", "rideau-bas"), x = creer("div", "fenetre", '<div class="poignee"></div>' + (role ? portrait({ id: role }) + "</div>" : "") + "<b></b><span></span><div></div>"), q = croix(t), ok = creer("button", "touche large"), dedans = creer("span");
      un(":scope>b", x).textContent = t.fenetres[quoi][0]; un(":scope>span", x).textContent = t.fenetres[quoi][1]; dedans.textContent = t.compris; ok.appendChild(dedans); x.lastChild.appendChild(ok); x.insertBefore(q, x.children[1]); vue.appendChild(fond); vue.appendChild(x);
      var baisse = 0, fermer = function (suite) {
        if (!ouvert) return; ouvert.rendre(); animer(fond, [{ opacity: 0.32 }, { opacity: 0 }], 500, GLISSE, function () { fond.remove(); });
        animer(x, [{ transform: "translateY(" + baisse + "px)" }, { transform: "translateY(" + vue.clientHeight + "px)" }], 400, GLISSE, function () { x.remove(); if (suite === true && apres) apres(); });
      };
      montrer(x, fermer, ok); fond.addEventListener("click", fermer); q.addEventListener("click", fermer); ok.addEventListener("click", function () { fermer(true); });
      animer(fond, [{ opacity: 0 }, { opacity: 0.32 }], 500, GLISSE); animer(x, [{ transform: "translateY(" + vue.clientHeight + "px)" }, { transform: "none" }], 400, GLISSE);
      var po = x.firstChild, de = null; // pulled down by its handle, it closes
      po.addEventListener("pointerdown", function (e) { de = { y: e.clientY, t: e.timeStamp }; po.setPointerCapture(e.pointerId); });
      po.addEventListener("pointermove", function (e) { if (!de) return; baisse = Math.max(0, e.clientY - de.y); x.style.transform = "translateY(" + baisse + "px)"; });
      ["pointerup", "pointercancel"].forEach(function (n) { po.addEventListener(n, function (e) { if (!de) return; var v = baisse / Math.max(1, e.timeStamp - de.t); de = null; if (baisse > 100 * u() || v > 0.5) return fermer(); x.style.transform = ""; animer(x, [{ transform: "translateY(" + baisse + "px)" }, { transform: "none" }], 260, DEHORS); baisse = 0; }); });
    }).catch(function () {});
  }

  Object.keys(vignettes).forEach(function (id) { tenir(vignettes[id]); });
  compter();
})();
