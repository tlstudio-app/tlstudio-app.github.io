// Teste l'aperçu comme un visiteur.  node _site/tester.js <dossier de l'aperçu> [dossier des images]
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
const dossier = path.resolve(process.argv[2]), images = process.argv[3];
const types = { html: "text/html", css: "text/css", js: "text/javascript", json: "application/json", webp: "image/webp", woff2: "font/woff2", mp3: "audio/mpeg", mp4: "video/mp4", jpg: "image/jpeg" };
const serveur = http.createServer((q, r) => {
  let f = path.join(dossier, decodeURIComponent(q.url.split("?")[0])); if (f.endsWith("/")) f += "index.html";
  fs.readFile(f, (x, b) => { r.writeHead(x ? 404 : 200, { "content-type": types[f.split(".").pop()] || "" }); r.end(b); });
});
let ko = 0; const noter = (ok, quoi, detail = "") => { if (!ok) ko++; console.log(ok ? "OK " : "KO ", quoi, ok ? "" : detail); };

serveur.listen(0, async () => {
  const base = `http://localhost:${serveur.address().port}/`, nav = await chromium.launch({ args: ["--autoplay-policy=no-user-gesture-required"] });
  const ouvrir = async (w, h, hash = "") => {
    const c = await nav.newContext({ viewport: { width: w, height: h }, locale: "fr-FR" }), p = await c.newPage(); p.soucis = [];
    p.on("console", m => m.type() === "error" && p.soucis.push(m.text())); p.on("pageerror", x => p.soucis.push(x.message)); p.on("response", r => r.status() > 399 && p.soucis.push(r.url()));
    await p.goto(base + hash); await p.waitForTimeout(900); return p;
  };
  const cadre = p => p.frames().find(f => f !== p.mainFrame() && f.url().includes("/pages/"));
  const attendre = async (p, nom) => { for (let i = 0; i < 40; i++) { const f = p.frames().filter(f => f !== p.mainFrame()); if (f.length === 1 && f[0].url().match(new RegExp(nom === "plan" ? "/plan.html" : `#${nom}`))) { try { await f[0].waitForSelector("h1", { timeout: 5000 }); await f[0].waitForLoadState(); } catch (x) {} return f[0]; } await p.waitForTimeout(100); } return cadre(p); };
  const aller = async (p, nom, quoi) => { const f = await attendre(p, nom); noter(f && f.url().match(new RegExp(nom === "plan" ? "/plan.html" : `#${nom}`)), quoi, f && f.url()); return f; };

  // Every link of every page leads to an existing page
  const lots = Object.assign({}, ...fs.readdirSync(dossier + "/pages").filter(n => n.endsWith(".json")).map(n => JSON.parse(fs.readFileSync(`${dossier}/pages/${n}`, "utf8")))), pages = Object.keys(lots); let casses = [];
  for (const n of pages) { const h = lots[n]; for (const m of h.matchAll(/(?:href=|, )"([^":#]+)\.html"/g)) if (!lots[m[1]]) casses.push(n + " -> " + m[1]); for (const m of h.matchAll(/"\.\.\/([^"?\s]+\.\w+)/g)) if (!fs.existsSync(`${dossier}/${m[1]}`)) casses.push(n + " -> " + m[1]); if (/(href|src)="\/[^/]/.test(h)) casses.push(n + " : adresse absolue"); }
  noter(!casses.length, `liens et fichiers des ${pages.length} pages`, casses.slice(0, 5).join(" | "));

  await Promise.all([["ordinateur", 1440, 900], ["tablette", 820, 1100], ["téléphone", 390, 800]].map(async ([taille, w, h]) => {
    const ou = `${taille} :`, dire = (ok, quoi, detail) => noter(ok, `${ou} ${quoi}`, detail), va = (p, nom, quoi) => aller(p, nom, `${ou} ${quoi}`);
    const p = await ouvrir(w, h, `#fr-accueil`); let f = await va(p, `fr-accueil`, "accueil");
    await f.click(".menu a >> nth=0"); f = await va(p, `fr-regles`, "menu Règles");
    await f.click(".menu a >> nth=1"); f = await va(p, `fr-roles`, "menu Rôles");
    await f.click(".tapis a >> nth=3"); f = await va(p, `fr-role-witch`, "carte vers la page Sorcière");
    await f.click('.langues a[data-lang="en"]'); f = await va(p, `en-role-witch`, "sélecteur EN : même page");
    await f.click('.langues a[data-lang="es"]'); f = await va(p, `es-role-witch`, "sélecteur ES : même page");
    await p.goBack(); f = await va(p, `en-role-witch`, "bouton précédent du navigateur");
    await f.click(".menu a >> nth=2"); f = await va(p, `en-blog`, "menu Blog");
    await p.click("#accueil"); await va(p, "en-accueil", "bouton Accueil de la barre");
    await p.click("summary"); await p.click('[data-essai="retour"]'); f = await va(p, `es-accueil`, "un habitué retrouve la dernière langue choisie (ES)");
    await f.click('.langues a[data-lang="fr"]'); f = await va(p, `fr-accueil`, "FR choisi : l'accueil français s'affiche");
    await p.click("summary"); await p.click('[data-essai="es"]'); await p.waitForTimeout(600); f = await va(p, `fr-accueil`, "visiteur espagnol : pas de redirection");
    dire(await f.isVisible('.bandeau[data-pour="es"]') && !(await f.isVisible('.bandeau[data-pour="en"]')), "bandeau espagnol affiché");
    await f.click('.bandeau[data-pour="es"] button'); dire(!(await f.isVisible('.bandeau[data-pour="es"]')), "bandeau fermé");
    await p.click("summary"); await p.click('[data-essai="en"]'); await p.waitForTimeout(600); f = cadre(p); await f.click('.bandeau[data-pour="en"] a'); f = await va(p, `en-accueil`, "bandeau anglais suivi");
    await p.click("summary"); await p.click('[data-essai="fr"]'); await p.waitForTimeout(600); f = await va(p, `fr-accueil`, "remise à zéro");
    dire(!(await f.isVisible(".bandeau")), "visiteur français : pas de bandeau");
    await f.click(".affiche a[data-app]"); dire(await f.isVisible(".magasins .qr") && await f.locator(".magasins a[data-store]").count() === 2, "bouton Télécharger : QR code et les deux stores"); await f.click(".magasins form button"); dire(!(await f.isVisible(".magasins")), "fenêtre fermée");
    for (const v of ["mora", "nyx"]) { await f.click(`.voix-${v} button`); await p.waitForTimeout(900); const joue = await f.evaluate(v => [document.querySelector(".voix-" + v).classList.contains("joue"), document.querySelectorAll(".voix.joue").length], v); dire(joue[0] && joue[1] === 1, `voix de ${v}`, joue); await p.waitForTimeout(500); dire(await f.evaluate(v => [...document.querySelectorAll(`.voix-${v} .barres i`)].some(i => parseFloat(i.style.height) > 6), v), `barres de ${v}`); const dit = await f.textContent(".sous-titre"); dire((v === "mora" ? /nuit tombe|Night falls|Cae la noche/ : /les yeux|your eyes|los ojos/).test(dit), `sous-titre de ${v}`, dit); }
    await f.click(".voix-nyx button"); dire(!(await f.$(".voix.joue")), "voix arrêtée");
    if (await f.isVisible(".titre-fleches .fleches")) { await f.click('.titre-fleches [data-sens="1"]'); await p.waitForTimeout(900); dire(await f.evaluate(() => document.querySelector(".pas").scrollLeft) > 50, "flèches des étapes"); }
    if (await f.isVisible(".suite .fleches")) await f.click('.suite .fleches [data-sens="1"]'); else await f.evaluate(() => document.querySelector(".defile").scrollBy(400, 0)); /* swipe on phones */ await p.waitForTimeout(900); dire(await f.evaluate(() => document.querySelector(".defile").scrollLeft > 100), "galerie des rôles"); await f.evaluate(() => document.querySelector(".film").scrollIntoView({ behavior: "instant" })); await p.waitForTimeout(900); const film = () => f.evaluate(() => document.querySelector(".film").classList.contains("tourne")); const t1 = await film(); await f.click(".film button"); await p.waitForTimeout(200); dire(!!(await f.evaluate(() => document.querySelector(".film video").src)) && t1 !== await film(), "film de Lolly : lecture et pause"); await f.click('.pas-a-pas [data-sens="1"]'); await f.click('.choix-roles [data-role="seer"]'); dire(await f.getAttribute(".niveau", "data-niveau") === "werewolvesStrong", "jauge : 3 loups sans Voyante", await f.textContent(".niveau")); /* the app's own screen: flight, toast, sheet, role page */ await f.evaluate(() => document.querySelector('[data-role="white_rabbit"]').click()); await p.waitForTimeout(700); dire(/Chasseur ajouté/.test(await f.textContent(".fenetre")), "fenêtre du Chasseur"); await f.click(".fenetre .large"); await p.waitForTimeout(700); await f.click('.choix-roles [data-role="cupid"]'); await p.waitForTimeout(700); dire(await f.evaluate(() => !document.querySelector(".fenetre,.vol,.recap .cache") && document.querySelectorAll(".recap button").length === 6), "carte arrivée dans le récap"); for (const r of ["seer", "elder"]) await f.evaluate(r => document.querySelector(`[data-role="${r}"]`).click(), r); dire(await f.isVisible(".mot.vu"), "message « plus de place »"); await f.click(".villageois .info"); await p.waitForTimeout(700); dire(await f.isVisible(".carnet .pages"), "fiche d'un rôle"); await f.click(".carnet .croix"); await p.waitForTimeout(700); await f.click(".defile .grande >> nth=2"); f = await va(p, `fr-role`, "carte Alpha vers la page du rôle");
    await p.click("#plan"); await va(p, "plan", "plan des pages");
    for (const l of ["fr", "en", "es"]) for (const c of ["accueil", "regles", "roles", "blog", "role-little_girl"]) {
      await p.evaluate(x => { location.hash = x; }, `#${l}-${c}`); f = await attendre(p, `${l}-${c}`);
      const trop = await f.evaluate(() => { const W = document.documentElement.clientWidth; return [document.documentElement.scrollWidth - W, [...document.querySelectorAll("h1,h2,h3,.sur,p,summary,.badges,.haut a")].filter(x => !x.closest(".defile,.pas,.eventail,.main,.passer,.notice ol") && !x.matches(".passer")).filter(x => { const r = x.getBoundingClientRect(); return r.width && (r.right > W + 1 || r.left < -1); }).map(x => x.textContent.slice(0, 30))]; });
      if (trop[0] > 0 || trop[1].length) dire(false, `débordement ${l} ${c}`, JSON.stringify(trop));
    }
    for (const n of ["fr-regles", "fr-role-witch"]) { await p.evaluate(x => { location.hash = "#" + x; }, n); f = await attendre(p, n); await f.click(".fin a[data-app]"); dire(await f.isVisible(".magasins .qr"), "bouton Télécharger en bas de " + n); }
    await p.evaluate(() => { location.hash = "#fr-roles"; }); f = await attendre(p, "fr-roles");
    for (const [c, n] of [["werewolves", 3], ["villagers", 15], ["", 18]]) { await f.click(`.filtre [data-camp="${c}"]`); const vus = await f.evaluate(() => [...document.querySelectorAll(".tous .grande")].filter(x => x.offsetWidth).length); dire(vus === n, "filtre des rôles " + (c || "tous"), vus); }
    dire(!p.soucis.length, "aucune erreur ni fichier manquant", p.soucis.slice(0, 3).join(" | ")); await p.context().close();
  }));
  for (const [quoi, ua, tactile, debut] of [["iPhone", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)", true, "https://apps.apple.com/"], ["iPad", "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", true, "https://apps.apple.com/"], ["Android", "Mozilla/5.0 (Linux; Android 15; Pixel 9)", true, "https://play.google.com/"]]) {
    const c = await nav.newContext({ viewport: { width: 390, height: 800 }, userAgent: ua, hasTouch: tactile }), p = await c.newPage(); await p.addInitScript(() => Object.defineProperty(navigator, "maxTouchPoints", { get: () => 5 })); /* real devices say 5, Playwright says 1 */ await p.goto(base + "#fr-accueil"); const f = await attendre(p, "fr-accueil");
    const u = await f.evaluate(() => [...document.querySelectorAll("a[data-app]")].map(a => a.href)); noter(u.length === 2 && u.every(x => x.startsWith(debut)), `bouton Télécharger sur ${quoi}`, u.join(" ")); await c.close();
  }
  if (images) await Promise.all([["ordi", 1440, 900, "#fr-accueil"], ["tab", 820, 1100, "#fr-accueil"], ["mob", 390, 800, "#fr-accueil"], ["ordi-role", 1440, 900, "#fr-role-white_rabbit"]].map(async ([n, w, h, x]) => { const p = await ouvrir(w, h, x); await p.waitForTimeout(600); await p.screenshot({ path: `${images}/${n}.png` }); await p.context().close(); }));
  await nav.close(); serveur.close(); console.log(ko ? `\n${ko} KO` : "\nTout est bon"); process.exit(ko ? 1 : 0);
});
