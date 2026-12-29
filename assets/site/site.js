(function () {
  "use strict";
  var LANG = document.documentElement.lang, CLE = "lang";
  var lire = function (k) { try { return localStorage.getItem(k); } catch (x) { return null; } };
  var garder = function (k, v) { try { localStorage.setItem(k, v); } catch (x) {} };
  var tous = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // A chosen language is remembered (the root page reads it on the next visit)
  tous("a[data-lang]").forEach(function (a) { a.addEventListener("click", function () { garder(CLE, a.dataset.lang); }); });

  // First visit: offer the browser's language, never redirect
  if (!lire(CLE) && !lire("bandeau")) {
    var nav = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""]).map(function (x) { return x.slice(0, 2).toLowerCase(); });
    var voulu = nav.filter(function (x) { return x === "fr" || x === "en" || x === "es"; })[0] || "en";
    var b = voulu !== LANG && document.querySelector('.bandeau[data-pour="' + voulu + '"]');
    if (b) { b.hidden = false; b.querySelector("button").addEventListener("click", function () { b.hidden = true; garder("bandeau", "ferme"); }); }
  }

  // Narrator: click to play, bars driven by the app's own envelope files
  var calme = matchMedia("(prefers-reduced-motion: reduce)").matches, enCours = null;
  tous(".voix").forEach(function (f) {
    var bt = f.querySelector("button"), barres = tous(".barres i", f), audio, env, raf, milieu = 11;
    function plat() { barres.forEach(function (i) { i.style.height = ""; }); }
    function dessiner() {
      if (env && !calme) {
        var s = env.samples[Math.min(env.samples.length - 1, Math.floor(audio.currentTime * 1000 / env.windowMs))] || [];
        barres.forEach(function (i, n) { i.style.height = 4 + (s[Math.abs(n - milieu)] || 0) / env.scale * 24 + "px"; });
      }
      raf = requestAnimationFrame(dessiner);
    }
    function stop() { audio.pause(); audio.currentTime = 0; cancelAnimationFrame(raf); plat(); f.classList.remove("joue"); bt.setAttribute("aria-label", bt.dataset.ecouter); enCours = null; }
    bt.addEventListener("click", function () {
      if (enCours && enCours !== stop) enCours();
      if (f.classList.contains("joue")) return stop();
      if (!audio) {
        audio = new Audio(f.dataset.voix + ".mp3"); audio.addEventListener("ended", stop);
        fetch(f.dataset.voix + ".json").then(function (r) { return r.json(); }).then(function (j) { env = j; }).catch(function () {});
      }
      f.classList.add("joue"); bt.setAttribute("aria-label", bt.dataset.arreter); enCours = stop;
      audio.play().then(function () { cancelAnimationFrame(raf); dessiner(); }).catch(function () { if (enCours === stop) stop(); });
    });
  });

  // Role gallery (direction A)
  var defile = document.querySelector(".defile");
  if (defile) tous(".fleches button").forEach(function (bt) {
    bt.addEventListener("click", function () { defile.scrollBy({ left: bt.dataset.sens * (defile.firstElementChild.offsetWidth + 20) * 2, behavior: calme ? "auto" : "smooth" }); });
  });

  // Moon and sun share one wheel (direction A): the moon leaves right while the sun comes from the left
  var cycle = document.querySelector(".cycle");
  if (cycle && !calme) {
    var jour = cycle.querySelector(".jour"), prevu = false, etapes = cycle.querySelector(".pas"); // With steps, neither star may cross their text: the moon leaves early, the sun rises late
    var poser = function (v, y, de, a) { cycle.style.setProperty(v, Math.max(0, Math.min(1, (innerHeight * de - y) / (innerHeight * (de - a)))).toFixed(3)); };
    var tourner = function () { prevu = false; var y = jour.getBoundingClientRect().top; poser("--t", y, etapes ? 0.4 : 0.75, etapes ? 0.05 : 0.1); poser("--l", y, etapes ? 1.3 : 0.75, etapes ? 0.9 : 0.1); };
    addEventListener("scroll", function () { if (!prevu) { prevu = true; requestAnimationFrame(tourner); } }, { passive: true });
    addEventListener("resize", tourner); cycle.classList.add("roue"); tourner();
  }

  // Draw a card (direction B)
  var pioche = document.querySelector(".pioche");
  if (pioche) {
    var jeu = JSON.parse(pioche.querySelector(".jeu").textContent), t = pioche.querySelector(".tiree"), bt = pioche.querySelector("button"), dernier = "white_rabbit";
    bt.addEventListener("click", function () {
      var choix = jeu.filter(function (r) { return r[0] !== dernier; }), r = choix[Math.floor(Math.random() * choix.length)]; dernier = r[0];
      var img = new Image(); img.src = t.querySelector(".recto img").getAttribute("src").replace(/[^/]+$/, r[0] + ".webp");
      bt.disabled = true; t.classList.add("dos");
      var pret = img.decode ? img.decode().catch(function () {}) : Promise.resolve();
      Promise.all([pret, new Promise(function (ok) { setTimeout(ok, calme ? 0 : 480); })]).then(function () {
        var c = t.querySelector(".recto img"); c.removeAttribute("srcset"); c.src = img.src; c.alt = r[1]; t.querySelector(".recto b").textContent = r[1];
        var p = pioche.querySelector(".pouvoir"); p.innerHTML = "<b></b> "; p.firstChild.textContent = r[1] + "."; p.appendChild(document.createTextNode(r[2]));
        pioche.querySelector(".tirage a").href = r[3]; t.classList.remove("dos"); bt.disabled = false; bt.textContent = bt.dataset.encore;
      });
    });
  }
})();
