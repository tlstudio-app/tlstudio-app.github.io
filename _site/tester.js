// Teste l'aperçu comme un visiteur.  node _site/tester.js <dossier de l'aperçu> [dossier des images]
const { chromium } = require("playwright"), http = require("http"), fs = require("fs"), path = require("path");
const dossier = path.resolve(process.argv[2]), images = process.argv[3];
const types = { html: "text/html", css: "text/css", js: "text/javascript", json: "application/json", webp: "image/webp", woff2: "font/woff2", mp3: "audio/mpeg", jpg: "image/jpeg" };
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

  await Promise.all([["ordinateur", 1440, 900], ["tablette", 820, 1100], ["téléphone", 390, 800]].flatMap(x => ["a", "b", "c"].map(d => [...x, d])).map(async ([taille, w, h, d]) => {
    const ou = `${d.toUpperCase()} ${taille} :`, dire = (ok, quoi, detail) => noter(ok, `${ou} ${quoi}`, detail), va = (p, nom, quoi) => aller(p, nom, `${ou} ${quoi}`);
    const p = await ouvrir(w, h, `#${d}-fr-accueil`); let f = await va(p, `${d}-fr-accueil`, "accueil");
    await f.click(".menu a >> nth=0"); f = await va(p, `${d}-fr-regles`, "menu Règles");
    await f.click(".menu a >> nth=1"); f = await va(p, `${d}-fr-roles`, "menu Rôles");
    await f.click(".tapis a >> nth=3"); f = await va(p, `${d}-fr-role-witch`, "carte vers la page Sorcière");
    await f.click('.langues a[data-lang="en"]'); f = await va(p, `${d}-en-role-witch`, "sélecteur EN : même page");
    await f.click('.langues a[data-lang="es"]'); f = await va(p, `${d}-es-role-witch`, "sélecteur ES : même page");
    await p.goBack(); f = await va(p, `${d}-en-role-witch`, "bouton précédent du navigateur");
    await f.click(".menu a >> nth=2"); f = await va(p, `${d}-en-blog`, "menu Blog");
    const autre = { a: "b", b: "c", c: "a" }[d]; await p.click(`[data-d=${autre}]`); await va(p, `${autre}-en-blog`, "l'autre direction garde la page et la langue");
    await p.click(`[data-d=${d}]`); f = await va(p, `${d}-en-blog`, "retour à la première direction");
    await p.click("summary"); await p.click('[data-essai="retour"]'); f = await va(p, `${d}-es-accueil`, "un habitué retrouve la dernière langue choisie (ES)");
    await f.click('.langues a[data-lang="fr"]'); f = await va(p, `${d}-fr-accueil`, "FR choisi : l'accueil français s'affiche");
    await p.click("summary"); await p.click('[data-essai="es"]'); await p.waitForTimeout(600); f = await va(p, `${d}-fr-accueil`, "visiteur espagnol : pas de redirection");
    dire(await f.isVisible('.bandeau[data-pour="es"]') && !(await f.isVisible('.bandeau[data-pour="en"]')), "bandeau espagnol affiché");
    await f.click('.bandeau[data-pour="es"] button'); dire(!(await f.isVisible('.bandeau[data-pour="es"]')), "bandeau fermé");
    await p.click("summary"); await p.click('[data-essai="en"]'); await p.waitForTimeout(600); f = cadre(p); await f.click('.bandeau[data-pour="en"] a'); f = await va(p, `${d}-en-accueil`, "bandeau anglais suivi");
    await p.click("summary"); await p.click('[data-essai="fr"]'); await p.waitForTimeout(600); f = await va(p, `${d}-fr-accueil`, "remise à zéro");
    dire(!(await f.isVisible(".bandeau")), "visiteur français : pas de bandeau");
    for (const v of ["mora", "nyx"]) { await f.click(`.voix-${v} button`); await p.waitForTimeout(900); const joue = await f.evaluate(v => [document.querySelector(".voix-" + v).classList.contains("joue"), document.querySelectorAll(".voix.joue").length], v); dire(joue[0] && joue[1] === 1, `voix de ${v}`, joue); }
    await f.click(".voix-nyx button"); dire(!(await f.$(".voix.joue")), "voix arrêtée");
    if (d === "b") { const lire = () => f.textContent(".pouvoir b"), avant = await lire(); await f.click(".pioche button"); await p.waitForTimeout(1400); const n = await lire(); dire(n !== avant && (await f.textContent(".recto b")) + "." === n, "tirer une carte", n); await f.click(".tirage a"); f = await va(p, "b-fr-role", "voir le rôle tiré"); }
    else { if (await f.isVisible(".fleches")) await f.click('.fleches [data-sens="1"]'); else await f.evaluate(() => document.querySelector(".defile").scrollBy(400, 0)); /* swipe on phones */ await p.waitForTimeout(900); dire(await f.evaluate(() => document.querySelector(".defile").scrollLeft > 100), "galerie des rôles"); await f.click(".portrait >> nth=2"); f = await va(p, `${d}-fr-role`, "portrait vers la page du rôle"); }
    await p.click("#plan"); await va(p, "plan", "plan des pages");
    for (const l of ["fr", "en", "es"]) for (const c of ["accueil", "regles", "roles", "blog", "role-little_girl"]) {
      await p.evaluate(x => { location.hash = x; }, `#${d}-${l}-${c}`); f = await attendre(p, `${d}-${l}-${c}`);
      const trop = await f.evaluate(() => { const W = document.documentElement.clientWidth; return [document.documentElement.scrollWidth - W, [...document.querySelectorAll("h1,h2,h3,.sur,p,summary,.badges,.haut a")].filter(x => !x.closest(".defile,.pas,.eventail,.main,.passer,.notice ol") && !x.matches(".passer")).filter(x => { const r = x.getBoundingClientRect(); return r.width && (r.right > W + 1 || r.left < -1); }).map(x => x.textContent.slice(0, 30))]; });
      if (trop[0] > 0 || trop[1].length) dire(false, `débordement ${l} ${c}`, JSON.stringify(trop));
    }
    dire(!p.soucis.length, "aucune erreur ni fichier manquant", p.soucis.slice(0, 3).join(" | ")); await p.context().close();
  }));
  if (images) await Promise.all([["ordi-a", 1440, 900, "#a-fr-accueil"], ["ordi-b", 1440, 900, "#b-fr-accueil"], ["ordi-plan", 1440, 900, "#plan"], ["ordi-role", 1440, 900, "#a-fr-role-white_rabbit"], ["ordi-roleb", 1440, 900, "#b-fr-role-white_rabbit"], ["ordi-roles", 1440, 900, "#b-en-roles"], ["ordi-regles", 1440, 900, "#a-fr-regles"], ["tab-a", 820, 1100, "#a-fr-accueil"], ["tab-b", 820, 1100, "#b-es-accueil"], ["ordi-c", 1440, 900, "#c-fr-accueil"], ["tab-c", 820, 1100, "#c-fr-accueil"], ["mob-c", 390, 800, "#c-fr-accueil"], ["mob-a", 390, 800, "#a-fr-accueil"], ["mob-b", 390, 800, "#b-fr-accueil"], ["mob-plan", 390, 800, "#plan"], ["mob-role", 390, 800, "#a-fr-role-white_rabbit"], ["mob-regles", 390, 800, "#b-fr-regles"]].map(async ([n, w, h, x]) => { const p = await ouvrir(w, h, x); await p.waitForTimeout(600); if (n === "ordi-b") { await p.click('[data-v="tel"]'); await p.click("summary"); await p.waitForTimeout(500); } await p.screenshot({ path: `${images}/${n}.png` }); await p.context().close(); }));
  await nav.close(); serveur.close(); console.log(ko ? `\n${ko} KO` : "\nTout est bon"); process.exit(ko ? 1 : 0);
});
