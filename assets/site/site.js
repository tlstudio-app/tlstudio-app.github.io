(function () {
  "use strict";
  var LANG = document.documentElement.lang, CLE = "lang";
  var lire = function (k) { try { return localStorage.getItem(k); } catch (x) { return null; } };
  var garder = function (k, v) { try { localStorage.setItem(k, v); } catch (x) {} };
  var tous = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var mesurer = function (nom, infos) { if (window.posthog) window.posthog.capture(nom, Object.assign({ language: LANG }, infos)); };
  tous("a[data-store]").forEach(function (a) { a.addEventListener("click", function () { mesurer("store_clicked", { store: a.dataset.store, section: a.closest("section").className }); }); });

  // A chosen language is remembered (the root page reads it on the next visit)
  tous("a[data-lang]").forEach(function (a) { a.addEventListener("click", function () { garder(CLE, a.dataset.lang); mesurer("language_selected", { language: a.dataset.lang }); }); });

  // First visit: offer the browser's language, never redirect
  if (!lire(CLE) && !lire("bandeau")) {
    var nav = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""]).map(function (x) { return x.slice(0, 2).toLowerCase(); });
    var voulu = nav.filter(function (x) { return x === "fr" || x === "en" || x === "es"; })[0] || "en";
    var b = voulu !== LANG && document.querySelector('.bandeau[data-pour="' + voulu + '"]');
    if (b) { b.hidden = false; b.querySelector("button").addEventListener("click", function () { b.hidden = true; garder("bandeau", "ferme"); }); }
  }

  // Narrator: click to play, bars driven by the app's own envelope files
  var calme = matchMedia("(prefers-reduced-motion: reduce)").matches, enCours = null, st = document.querySelector(".sous-titre");
  // The app's own text animation (FadeText, NarratorIntroText): each word comes out of a blur, sharp half a second
  // before it is said; the line being said stays on the middle row, and the block moves up when the next one starts
  function entre(p, v) { var k = [0, 0.3, 0.6, 1], i = p >= 0.6 ? 2 : p >= 0.3 ? 1 : 0; return v[i] + (v[i + 1] - v[i]) * Math.min(1, (p - k[i]) / (k[i + 1] - k[i])); }
  function ecrire(phrases) {
    st.textContent = ""; st.classList.add("vu");
    var bloc = st.appendChild(document.createElement("span")), mots = [], lignes = [], defile = 0, vise = 0, depart = 0, de = 0;
    phrases.forEach(function (ph) {
      var l = bloc.appendChild(document.createElement("span"));
      ph.forEach(function (m) { var e = document.createElement("i"); e.textContent = m[1]; l.appendChild(e); l.appendChild(document.createTextNode(" ")); mots.push({ e: e, t: m[0] * 1000 }); });
    });
    mots.forEach(function (m) { var y = m.e.offsetTop, d = lignes[lignes.length - 1]; if (!d || y > d.y + 4) lignes.push(d = { y: y, t: m.t - 500 }); m.l = lignes.length - 1; });
    return function (ms) {
      var n = 0, maintenant = performance.now(); lignes.forEach(function (l, i) { if (ms >= l.t) n = i; });
      if (n !== vise) { de = defile; vise = n; depart = maintenant; }
      var x = calme ? 1 : Math.min(1, (maintenant - depart) / 450); defile = ms > 1e8 ? vise : de + (vise - de) * (x < 0.5 ? 2 * x * x : 1 - 2 * (1 - x) * (1 - x));
      bloc.style.transform = "translateY(" + ((lignes[0].y - lignes[Math.floor(defile)].y - (defile % 1) * ((lignes[Math.ceil(defile)] || lignes[0]).y - lignes[Math.floor(defile)].y))).toFixed(1) + "px)";
      mots.forEach(function (m) {
        var p = Math.min(1, (ms - m.t + 1400) / 1500), rang = m.l - defile, o = p < 0 ? 0 : entre(p, [0.3, 0.5, 0.5, 1]) * Math.max(0, Math.min(1, 1 + rang * 0.7));
        m.e.style.opacity = o.toFixed(3); if (calme) return;
        m.e.style.filter = p < 0 || p >= 0.6 ? "none" : "blur(" + entre(p, [6, 5, 0, 0]).toFixed(2) + "px)";
        m.e.style.transform = p < 0 || p >= 0.6 ? "none" : "translateY(" + entre(p, [0.25, 0.1, 0, 0]).toFixed(3) + "em) scale(" + entre(p, [0.98, 0.99, 1, 1]).toFixed(4) + ")";
      });
    };
  }
  tous(".voix").forEach(function (f) {
    var bt = f.querySelector("button"), barres = tous(".barres i", f), audio, env, raf, texte, milieu = 11, haut = [];
    function plat() { haut = []; barres.forEach(function (i) { i.style.height = ""; }); }
    function dessiner() {
      if (env && env.phrases) { if (!texte) texte = ecrire(env.phrases); texte(audio.currentTime * 1000); }
      if (env) { // same reading as the app: 20 samples a second, eased; kept with reduced motion, as in the app
        var s = env.samples[Math.min(env.samples.length - 1, Math.floor(audio.currentTime * 1000 / env.windowMs))] || [];
        barres.forEach(function (i, n) { var d = Math.abs(n - milieu), h = haut[n] || 4; haut[n] = h + (4 + (s[d] || 0) / env.scale * 40 - h) * 0.3; i.style.height = (haut[n] / 0.44).toFixed(1) + "%"; });
      }
      raf = requestAnimationFrame(dessiner);
    }
    function stop(fini) { f.classList.toggle("fini", fini === true); audio.pause(); audio.currentTime = 0; cancelAnimationFrame(raf); plat(); if (fini === true && texte) texte(1e9); else st.classList.remove("vu"); f.classList.remove("joue"); bt.setAttribute("aria-label", bt.dataset.ecouter); enCours = null; }
    function charger() { if (!env) fetch(f.dataset.voix + ".json", { cache: "no-cache" }).then(function (r) { return r.json(); }).then(function (j) { env = j; }).catch(function () {}); }
    new IntersectionObserver(function (x, o) { if (x[0].isIntersecting) { o.disconnect(); charger(); } }, { rootMargin: "600px" }).observe(f); // bars ready before the click
    bt.addEventListener("click", function () {
      if (enCours && enCours !== stop) enCours();
      if (f.classList.contains("joue")) return stop();
      charger();
      if (!audio) {
        audio = new Audio(f.dataset.voix + ".mp3"); audio.addEventListener("ended", function () { stop(true); });
      }
      st.textContent = ""; texte = null; mesurer("narrator_played", { voice: f.dataset.voix.split("/").pop().split("-")[0] }); f.classList.add("joue"); bt.setAttribute("aria-label", bt.dataset.arreter); enCours = stop;
      audio.play().then(function () { cancelAnimationFrame(raf); dessiner(); }).catch(function () { if (enCours === stop) stop(); });
    });
  });

  // Role gallery
  // Steps: one step per click; an arrow is off when there is nothing left on its side
  tous(".glisse").forEach(function (g) {
    var ol = g.querySelector(".pas"), bts = tous("button", g);
    function etat() { bts[0].disabled = ol.scrollLeft < 8; bts[1].disabled = ol.scrollLeft > ol.scrollWidth - ol.clientWidth - 8; }
    bts.forEach(function (bt) { bt.addEventListener("click", function () { ol.scrollBy({ left: bt.dataset.sens * (ol.children[1].offsetLeft - ol.children[0].offsetLeft), behavior: calme ? "auto" : "smooth" }); }); });
    ol.addEventListener("scroll", etat, { passive: true }); addEventListener("resize", etat); etat();
  });
  var defile = document.querySelector(".defile");
  if (defile) tous(".suite .fleches button").forEach(function (bt) {
    bt.addEventListener("click", function () { defile.scrollBy({ left: bt.dataset.sens * (defile.firstElementChild.offsetWidth + 20) * (innerWidth > 760 ? 2 : 1), behavior: calme ? "auto" : "smooth" }); });
  });

  // Balance gauge: same weights and thresholds as the app
  // All the roles: show one side only (the headings follow the number of cards left)
  tous(".filtre button").forEach(function (bt) { bt.addEventListener("click", function () {
    tous(".filtre button").forEach(function (x) { x.setAttribute("aria-pressed", x === bt); });
    tous(".tous .tapis").forEach(function (g) {
      var n = tous(".grande", g).filter(function (c) { c.hidden = !!bt.dataset.camp && c.dataset.camp !== bt.dataset.camp; return !c.hidden; }).length, h = g.previousElementSibling, nb = h.querySelector("span");
      g.hidden = h.hidden = !n; nb.hidden = !!bt.dataset.camp;
    });
  }); });

  var pan = document.querySelector(".panneau");
  if (pan) {
    var total = +pan.dataset.joueurs, dits = JSON.parse(pan.dataset.textes), loups = +pan.querySelector("[data-loups]").textContent, reste, minuteur;
    var pap = tous(".pas-a-pas button", pan), choix = tous(".carte", pan), jauge = pan.querySelector(".jauge"), dit = pan.querySelector(".niveau"), mot = pan.querySelector(".mot"), recap = pan.querySelector(".recap");
    var source = {}, ordre = []; // recap thumbnails: wolves, villagers, then roles in the order they were picked
    tous(".ligne img", pan).forEach(function (i, n) { source[n ? "villager" : "werewolf"] = i.getAttribute("src"); });
    choix.forEach(function (c) { source[c.dataset.role] = c.querySelector("img").getAttribute("src"); if (c.getAttribute("aria-pressed") === "true") ordre.push(c.dataset.role); });
    var carte = function (id) { return pan.querySelector('[data-role="' + id + '"]'); };
    var annoncer = function (k) { mot.textContent = dits[k]; mot.classList.add("vu"); clearTimeout(minuteur); minuteur = setTimeout(function () { mot.classList.remove("vu"); }, 2200); };
    var mettre = function (id, oui) { carte(id).setAttribute("aria-pressed", oui); ordre = ordre.filter(function (x) { return x !== id; }); if (oui) ordre.push(id); };
    var compter = function () {
      reste = total - loups - ordre.length;
      var score = ordre.reduce(function (s, id) { return s + +carte(id).dataset.poids; }, reste - 6 * loups), a = Math.abs(score);
      var niveau = a <= 3 ? "balanced" : (score > 0 ? "villagers" : "werewolves") + (a >= 9 ? "Strong" : "");
      jauge.style.setProperty("--x", Math.max(0, Math.min(1, 0.5 - score * 0.055)).toFixed(3)); jauge.classList.toggle("vers-loups", score < 0);
      if (dit.dataset.niveau !== niveau) { dit.dataset.niveau = niveau; dit.textContent = dits[niveau]; }
      pan.querySelector("[data-loups]").textContent = loups;
      var v = pan.querySelector(".villageois"), o = v.querySelector("output"); o.textContent = reste; v.classList.toggle("plus-aucun", !reste);
      o.hidden = v.querySelector(".reste").hidden = !reste; v.querySelector(".complet").hidden = !!reste;
      pap[0].disabled = loups <= 1; pap[1].disabled = !reste || loups >= Math.floor(total / 2);
      recap.textContent = "";
      [["werewolf", loups], ["villager", reste]].concat(ordre.map(function (id) { return [id, 1]; })).forEach(function (x) {
        if (!x[1]) return;
        var s = document.createElement("span"), i = document.createElement("img"); i.src = source[x[0]]; i.alt = ""; s.appendChild(i);
        if (x[1] > 1) { var n = document.createElement("em"); n.textContent = x[1]; s.appendChild(n); }
        recap.appendChild(s);
      });
      recap.scrollLeft = recap.scrollWidth;
    };
    pap.forEach(function (b) { b.addEventListener("click", function () { loups += +b.dataset.sens; compter(); }); });
    choix.forEach(function (c) { c.addEventListener("click", function () {
      var id = c.dataset.role, lie = id === "white_rabbit" || id === "red_riding_hood", chasseur = ordre.indexOf("hunter") >= 0;
      if (ordre.indexOf(id) >= 0) { // the Hunter stays while a paired role needs him, as in the app
        if (id === "hunter" && (ordre.indexOf("white_rabbit") >= 0 || ordre.indexOf("red_riding_hood") >= 0)) return annoncer("bloque");
        mettre(id, false); return compter();
      }
      if (reste < (lie && !chasseur ? 2 : 1)) return annoncer("plein");
      mettre(id, true); if (lie && !chasseur) { mettre("hunter", true); annoncer("ajoute"); } compter();
    }); });
    pan.querySelector(".jouer").addEventListener("click", function () { document.querySelector(".fin").scrollIntoView({ behavior: calme ? "auto" : "smooth" }); });
    compter();
  }

  // The floating QR card rides up with the curtain, so it never hides the game's name
  var flash = document.querySelector(".flash"), rideau = document.querySelector(".rideau");
  if (flash && rideau) {
    var monter = function () { flash.style.transform = "translateY(" + Math.min(0, rideau.getBoundingClientRect().bottom - innerHeight).toFixed(1) + "px)"; };
    addEventListener("scroll", monter, { passive: true }); addEventListener("resize", monter); monter();
  }

  // Header parallax: Lolly's five layers, the village in front. Each one moves at its own speed with the scroll, and slides with the mouse
  var affiche = document.querySelector(".affiche");
  if (affiche && !calme) {
    // layer: [share of the scroll it holds back, slide with the mouse in % of the width]
    var plans = { ciel: [0.5, 0], lune: [0.72, 5.5], loups: [0.52, 3], taches: [0.2, -2] }, but = [0, 0], ici = [0, 0], anime = false, dernier = 0;
    var dessiner = function (net) {
      ici = ici.map(function (v, i) { return v + (but[i] - v) * (net === true ? 1 : 0.1); });
      var y = Math.min(affiche.offsetHeight, Math.max(0, -affiche.getBoundingClientRect().top)), vw = innerWidth / 100;
      for (var n in plans) affiche.querySelector("." + n).style.transform = "translate3d(" + (ici[0] * plans[n][1] * vw).toFixed(1) + "px," + (y * plans[n][0] + ici[1] * plans[n][1] * vw / 2).toFixed(1) + "px,0)";
      anime = Math.abs(but[0] - ici[0]) + Math.abs(but[1] - ici[1]) > 0.002; if (anime) { dernier = Date.now(); requestAnimationFrame(dessiner); }
    };
    // Draws at once if the browser has paused animation frames (it can, inside an embedded page)
    var relancer = function () { if (!anime) { anime = true; dernier = Date.now(); requestAnimationFrame(dessiner); } else if (Date.now() - dernier > 150) dessiner(true); };
    addEventListener("scroll", relancer, { passive: true }); dessiner();
    affiche.addEventListener("pointermove", function (x) { if (x.pointerType === "touch") return; but = [x.clientX / innerWidth * 2 - 1, x.clientY / innerHeight * 2 - 1]; relancer(); });
    affiche.addEventListener("pointerleave", function () { but = [0, 0]; relancer(); });
  }

  // Blood drops behind every section: the big faint ones follow slowly, the small solid ones pass faster.
  // A drop is always whole: it stops before its section's edges, and is left out when it does not fit
  var couches = [].slice.call(document.querySelectorAll(".gouttes")).map(function (c) { return { c: c, g: [].map.call(c.children, function (g) { return { e: g, haut: parseFloat(g.style.top), v: +g.dataset.v }; }) }; });
  if (couches.length) {
    var mesurer = function () {
      couches.forEach(function (k) {
        var h = k.c.offsetHeight, vague = Math.min(56, Math.max(22, innerWidth * 0.04)) + 10;
        k.g.forEach(function (g) { var t = parseFloat(getComputedStyle(g.e).width); g.bas = h - vague - t * 1.06; g.min = 12 + t * 0.06; g.e.style.visibility = g.haut > g.bas || g.bas < g.min ? "hidden" : ""; });
      });
      goutter();
    };
    var goutter = function () {
      couches.forEach(function (k) {
        var r = k.c.getBoundingClientRect(); if (r.bottom < -200 || r.top > innerHeight + 200) return;
        k.g.forEach(function (g) { var d = calme ? 0 : (r.top + g.haut - innerHeight / 2) * g.v; g.e.style.transform = "translate3d(0," + (Math.max(g.min, Math.min(g.bas, g.haut + d)) - g.haut).toFixed(1) + "px,0)"; });
      });
    };
    if (!calme) addEventListener("scroll", goutter, { passive: true });
    if (window.ResizeObserver) { var ro = new ResizeObserver(mesurer); couches.forEach(function (k) { ro.observe(k.c); }); } else addEventListener("resize", mesurer);
    mesurer();
  }

  // The moon sets behind the village roofs, then the sun sets the same way behind the day screens
  var cycle = document.querySelector(".cycle");
  if (cycle && !calme) {
    var jour = cycle.querySelector(".jour"), nuit = cycle.querySelector(".nuit"), village = cycle.querySelector(".village"), prevu = false;
    var poser = function (v, y, de, a) { cycle.style.setProperty(v, Math.max(0, Math.min(1, (innerHeight * de - y) / (innerHeight * (de - a)))).toFixed(3)); };
    var tourner = function () { prevu = false; var y = jour.getBoundingClientRect().top; poser("--t", y, 0.5, -0.3); var h = nuit.getBoundingClientRect(); poser("--l", h.top + village.offsetTop, 0.55, -0.1); poser("--v", h.top, 0.7, -h.height / innerHeight + 0.3); };
    addEventListener("scroll", function () { if (!prevu) { prevu = true; requestAnimationFrame(tourner); } }, { passive: true });
    addEventListener("resize", tourner); cycle.classList.add("roue"); tourner();
  }

  // Lolly drawing: starts when it comes into view (never with reduced motion), and can always be paused
  var film = document.querySelector(".film");
  if (film) {
    var v = film.querySelector("video"), bf = film.querySelector("button"), joue = !calme;
    var maj = function () { film.classList.toggle("tourne", !v.paused); bf.setAttribute("aria-label", v.paused ? bf.dataset.lire : bf.dataset.pause); };
    var lancer = function () { if (!v.src) v.src = v.dataset.src; v.play().catch(function () {}); };
    v.addEventListener("play", maj); v.addEventListener("pause", maj);
    bf.addEventListener("click", function () { joue = v.paused; if (v.paused) lancer(); else v.pause(); });
    new IntersectionObserver(function (x) { if (!x[0].isIntersecting) v.pause(); else if (joue) lancer(); }, { threshold: 0.35 }).observe(film);
  }
})();
