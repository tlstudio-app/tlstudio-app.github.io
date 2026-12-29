"""Construit les pages du site.  python3 _site/construire.py
Étape 1 : les deux directions d'accueil, dans _directions/a/ et _directions/b/ (adresses internes = celles du site final)."""
import html, json, os, re, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); sys.path.insert(0, ICI)
from textes import T, APP_STORE, PLAY
ROLES = json.load(open(f"{ICI}/roles.json")); SITE = "https://tlstudio.app"; LANGUES = ("fr", "en", "es")


def e(s):
    """Texte -> HTML, avec l'apostrophe et les espaces insécables de la typographie française."""
    return html.escape(re.sub(r" ([?!:;])", "\u00a0\\1", s.replace("'", "’")))


A = "/assets/site"
SEG = {"fr": dict(regles="regles", roles="roles", blog="blog"), "en": dict(regles="rules", roles="roles", blog="blog"), "es": dict(regles="reglas", roles="roles", blog="blog")}
VERSION = "1"


def url(l, page):
    b = "/" if l == "fr" else f"/{l}/"
    if page == "accueil": return b
    if page.startswith("role:"):
        r = next(r for r in ROLES if r["id"] == page[5:]); return f"{b}{SEG[l]['roles']}/{r[l]['slug']}/"
    return f"{b}{SEG[l][page]}/"


def deux(s, sur=False):
    """Une phrase du slogan sur deux lignes, coupée au plus équilibré."""
    m = s.split(" "); k = min(range(1, len(m)), key=lambda k: max(len(" ".join(m[:k])), len(" ".join(m[k:]))))
    return " <br>".join(f'<span class="sur"><span>{e(x)}</span></span>' if sur else e(x) for x in (" ".join(m[:k]), " ".join(m[k:])))
def titre(s):
    """Titre : la dernière ligne passe sur le trait de surligneur."""
    *a, z = s.split("|"); return "".join(f"{e(x)}<br>" for x in a) + (f'<span class="sur"><span>{e(z)}</span></span>' if a else e(z))
def h2(s): return f'<h2 style="--n:{max(map(len, s.split("|")))}">{titre(s)}</h2>'
def paras(ps): return "".join(f"<p>{e(p)}</p>" for p in ps)
def nom(r, l): return r[l]["nom"][0].upper() + r[l]["nom"][1:]


def badges(l, cls=""):
    t = T[l]; W = {"app_store": dict(fr=418, en=395, es=395)[l], "google_play": dict(fr=447, en=446, es=446)[l]}
    return f'<div class="badges {cls}">' + "".join(
        f'<a href="{u}" data-store="{s}" rel="noopener"><img src="{A}/img/{k}-{l}.webp" width="{W[k]}" height="132" alt="{e(t[a])}"></a>'
        for u, k, a, s in ((APP_STORE, "app_store", "badge_ios", "ios"), (PLAY, "google_play", "badge_android", "android"))) + "</div>"


def ecran(k, l, cls="", lazy=True):
    return f'<img class="ecran {cls}" src="{A}/ecrans/{k}-{l}.webp" width="560" height="{1212 if (k, l) == ("carte", "fr") else 1218}" alt="{e(T[l]["alt"][k])}"{" loading=lazy" if lazy else ""} decoding="async">'


def carte(r, l, lien=True, taille="", lazy=True):
    t = "a" if lien else "div"; h = f' href="{url(l, "role:" + r["id"])}"' if lien else ""
    return (f'<{t} class="carte {taille}"{h}><img src="{A}/roles/{r["id"]}-360.webp" srcset="{A}/roles/{r["id"]}-360.webp 360w, {A}/roles/{r["id"]}.webp 720w" sizes="(max-width:600px) 45vw, 260px" '
            f'width="360" height="360" alt="{e(nom(r, l))}"{" loading=lazy" if lazy else ""} decoding="async"><b>{e(nom(r, l))}</b></{t}>')


def voix(l, v):
    t = T[l]["voix"]; n = v.capitalize(); barres = "<i></i>" * 23
    return (f'<figure class="voix voix-{v}" data-voix="{A}/voix/{v}-{l}"><img src="{A}/img/{v}.webp" width="720" height="{dict(mora=957, nyx=1279)[v]}" alt="" loading="lazy" decoding="async">'
            f'<figcaption><b>{n}</b><span>{e(t[v])}</span></figcaption>'
            f'<button type="button" aria-label="{e(t["ecouter"].format(n=n))}" data-ecouter="{e(t["ecouter"].format(n=n))}" data-arreter="{e(t["arreter"].format(n=n))}"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="lire" d="M7 4.5v15l13-7.5z"/><path class="stop" d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg><span class="barres" aria-hidden="true">{barres}</span></button></figure>')


ONDES = ["M0 60V34C30 35 134 42 183 39C232 36 251 23 297 19C343 15 405 13 461 15C517 17 573 28 632 30C691 32 766 30 815 29C864 28 885 26 926 24C967 22 1011 16 1062 16C1113 16 1168 18 1231 21C1294 24 1405 34 1440 37V60z",
         "M0 60V16C23 19 86 33 140 33C194 33 264 13 325 14C386 15 453 38 504 40C555 42 583 32 630 29C677 26 730 22 787 22C844 22 914 31 974 31C1034 31 1084 23 1144 21C1204 19 1285 18 1334 20C1383 22 1422 33 1440 36V60z"]
def onde(i): return f'<svg class="onde" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="{ONDES[i % 2]}"/></svg>'
def tache(css): return f'<svg class="tache" style="{css}" viewBox="0 0 100 100" aria-hidden="true"><path d="M43 3C62 0 72 9 86 17C99 25 100 43 95 60C89 79 74 96 55 97C35 99 24 90 13 80C1 69-1 52 5 36C11 18 24 6 43 3z"/></svg>'


def entete(l, page, d):
    t = T[l]; m = t["menu"]
    liens = "".join(f'<a href="{url(l, k)}"{" aria-current=page" if page == k or (k == "roles" and page.startswith("role:")) else ""}>{e(m[k])}</a>' for k in ("regles", "roles", "blog"))
    langs = "".join(f'<a href="{url(x, page)}" hreflang="{x}" lang="{x}" data-lang="{x}" title="{T[x]["nom_langue"]}"{" aria-current=true" if x == l else ""}>{x.upper()}</a>' for x in LANGUES)
    bands = "".join(f'<div class="bandeau" lang="{x}" data-pour="{x}" hidden><span>{e(T[x]["bandeau"][0])}</span><a href="{url(x, page)}" hreflang="{x}" data-lang="{x}">{e(T[x]["bandeau"][1])}</a><button type="button" aria-label="{e(T[x]["bandeau"][2])}">×</button></div>' for x in LANGUES if x != l)
    return (f'<a class="passer" href="#contenu">{e(t["passer"])}</a>{bands}<header class="haut"><a class="marque" href="{url(l, "accueil")}"><img src="/assets/icon.webp" width="40" height="40" alt=""><span>Night Claw</span></a>'
            f'<nav class="menu" aria-label="Menu">{liens}</nav><nav class="langues" aria-label="{e(t["langue"])}">{langs}</nav></header>')


def pied(l):
    t = T[l]; p = t["pied"]; m = t["menu"]
    return (f'<footer class="pied"><div class="bloc"><div><b>{e(p["jeu"])}</b>' + "".join(f'<a href="{url(l, k)}">{e(m[k])}</a>' for k in ("regles", "roles", "blog")) + '<a href="/nightclaw/halloween-2026/">' + e(p["halloween"]) + '</a></div>'
            f'<div><b>{e(p["suivre"])}</b>' + "".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in t["reseaux"]) + '</div>'
            f'<div><b>{e(p["studio"])}</b><a href="mailto:contact@tlstudio.app">contact@tlstudio.app</a><a href="/nightclaw/privacy/">{e(p["privacy"])}</a><a href="/nightclaw/terms/">{e(p["terms"])}</a></div>'
            f'<p>© 2026 T&amp;L Studio. {e(p["independant"])}</p></div></footer>')


def page(l, cle, d, corps, ttl, desc, precharge="", ld=None, noindex=True):
    u = SITE + url(l, cle)
    alt = "".join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{url(x, cle)}">' for x in LANGUES) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("fr", cle)}">'
    # Seule la racine renvoie vers la langue choisie lors d'une visite précédente, jamais selon le navigateur
    saut = '<script>(function(){try{var c=localStorage.getItem("lang"),interne=document.referrer.indexOf(location.origin+"/")===0;if(!interne&&(c==="en"||c==="es"))location.replace("/"+c+"/")}catch(x){}})()</script>' if cle == "accueil" and l == "fr" else ""
    loc = dict(fr="fr_FR", en="en_US", es="es_ES")[l]
    return f'''<!doctype html>
<html lang="{l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{saut}<title>{e(ttl)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else ''}
<link rel="canonical" href="{u}">
{alt}
<meta name="theme-color" content="{dict(b="#fbdba3").get(d, "#170508")}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(T[l]["app"])}"><meta property="og:locale" content="{loc}"><meta property="og:url" content="{u}">
<meta property="og:title" content="{e(ttl)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}{A}/img/partage.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{A}/polices/bowlby-sc.woff2" as="font" type="font/woff2" crossorigin>
{precharge}<link rel="stylesheet" href="{A}/commun.css?v={VERSION}">{"".join(f'<link rel="stylesheet" href="{A}/{x}.css?v={VERSION}">' for x in dict(c="ac").get(d, d))}
{'<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' if ld else ''}
</head>
<body class="{"a c" if d == "c" else d} p-{cle.split(":")[0]}">
{entete(l, cle, d)}
<main id="contenu">
{corps}
</main>
{pied(l)}
<script src="{A}/site.js?v={VERSION}" defer></script>
</body>
</html>
'''


def donnees(l):
    t = T[l]
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#studio", "name": "T&L Studio", "url": SITE + "/", "logo": SITE + "/assets/icon.png", "email": "contact@tlstudio.app", "sameAs": [u for _, u in t["reseaux"]]},
        {"@type": "WebSite", "@id": SITE + "/#site", "name": t["app"], "url": SITE + url(l, "accueil"), "inLanguage": l, "publisher": {"@id": SITE + "/#studio"}},
        {"@type": ["MobileApplication", "VideoGame"], "name": t["app"], "description": t["seo"]["desc"], "url": SITE + url(l, "accueil"), "image": SITE + "/assets/icon.png", "inLanguage": list(LANGUES), "operatingSystem": "iOS, Android",
         "applicationCategory": "GameApplication", "installUrl": [APP_STORE, PLAY], "numberOfPlayers": {"@type": "QuantitativeValue", "minValue": 5, "maxValue": 24}, "author": {"@id": SITE + "/#studio"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR", "description": t["offre"]}}]}


# ───────── Morceaux communs aux deux directions
def faq(l):
    t = T[l]["faq"]; return f'<section class="faq"><div class="bloc"><h2>{e(t["titre"])}</h2><div class="questions">' + "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(r)}</p></details>' for i, (q, r) in enumerate(t["liste"])) + '</div></div></section>'
def guides(l):
    t = T[l]["guides"]; img = dict(regles="villager", roles="white_rabbit", blog="cursed_jester")
    return f'<section class="guides"><div class="bloc"><h2>{e(t["titre"])}</h2><div class="trois">' + "".join(f'<a href="{url(l, k)}"><img src="{A}/roles/{img[k]}.webp" width="720" height="720" alt="" loading="lazy" decoding="async"><b>{e(n)}</b><span>{e(p)}</span></a>' for k, n, p in t["liste"]) + '</div></div></section>'
def histoire(l):
    t = T[l]["histoire"]
    return (f'<section class="histoire" id="studio"><div class="bloc"><figure><img src="/assets/nightclaw/halloween-2026/lolly-poster.webp" alt="{e(T[l]["alt"]["dessin"])}" width="720" height="1280" loading="lazy" decoding="async"><figcaption>{e(t["dessin"])}</figcaption></figure>'
            f'<div>{h2(t["titre"])}{paras(t["p"])}<ul class="equipe"><li><img src="{A}/img/aurelie.webp" width="256" height="300" alt="" loading="lazy"><span>{e(t["lolly"])}</span></li><li><img src="{A}/img/anthony.webp" width="194" height="300" alt="" loading="lazy"><span>{e(t["tito"])}</span></li></ul>'
            f'<p class="ecrire">{e(t["ecrire"])}<br><a href="mailto:contact@tlstudio.app">contact@tlstudio.app</a></p></div></div></section>')


# ───────── Direction A : « Une nuit au village »
def accueil_a(l):
    t = T[l]; alpha = [r for r in ROLES if r["alpha"]]; base = [r for r in ROLES if not r["alpha"]]; r_ = t["roles"]
    nuit = (f'<picture><source media="(max-width:760px)" srcset="{A}/img/nuit-mobile-640.webp 640w, {A}/img/nuit-mobile-1080.webp 1080w" sizes="100vw"><img class="decor" src="{A}/img/nuit-1920.webp" srcset="{A}/img/nuit-1280.webp 1280w, {A}/img/nuit-1920.webp 1920w, {A}/img/nuit-2560.webp 2560w" sizes="100vw" width="1920" height="1080" alt="{e(t["alt"]["nuit"])}" fetchpriority="high"></picture>')
    return f'''<section class="affiche">{nuit}<div class="bloc"><h1><small>{e(t["a_h1"])}</small>{deux(t["slogan"][0])}<br>{deux(t["slogan"][1], True)}</h1><p>{e(t["a_intro"])}</p>{badges(l)}<p class="offre">{e(t["offre"])}</p></div></section>
<section class="narrateur"><div class="bloc"><div>{h2(t["voix"]["titre"])}{paras(t["voix"]["p"])}<p class="choix">{e(t["voix"]["choix"])}</p></div><div class="duo">{voix(l, "mora")}{voix(l, "nyx")}</div></div></section>
<div class="cycle"><div class="astres" aria-hidden="true"><img class="lune" src="{A}/img/lune.webp" width="560" height="560" alt=""><img class="soleil" src="{A}/img/soleil.webp" width="560" height="560" alt=""></div>
<section class="nuit">{tache("width:260px;left:-90px;top:18%;opacity:.35")}{tache("width:54px;left:44%;bottom:16%")}<div class="bloc"><div>{h2(t["nuit"]["titre"])}{paras(t["nuit"]["p"])}</div><div class="paire">{ecran("loups", l)}{ecran("devorer", l)}</div></div><img class="village" src="{A}/img/village.webp" width="1600" height="809" alt="" loading="lazy"></section>
<section class="jour">{onde(0)}{tache("width:300px;right:-120px;bottom:12%;opacity:.25")}{tache("width:44px;left:47%;top:20%")}<div class="bloc"><div class="paire">{ecran("vote", l)}{ecran("fin", l)}</div><div>{h2(t["jour"]["titre"])}{paras(t["jour"]["p"])}</div></div></section></div>
<section class="galerie">{onde(1)}<div class="bloc"><div class="tete">{h2(r_["titre"])}<p>{e(r_["p"])}</p></div></div>
<div class="defile" tabindex="0" role="region" aria-label="{e(r_["alpha"])}">{"".join(f'<a class="portrait" href="{url(l, "role:" + r["id"])}"><img src="{A}/roles/{r["id"]}.webp" width="720" height="720" alt="" loading="lazy" decoding="async"><b>{e(nom(r, l))}</b><span>{e(r[l]["court"])}</span></a>' for r in alpha)}</div>
<div class="bloc suite"><p><b>{e(r_["alpha"])}</b> {e(r_["alpha_p"])}</p><div class="fleches"><button type="button" data-sens="-1" aria-label="{e(r_["retour"])}">‹</button><button type="button" data-sens="1" aria-label="{e(r_["defiler"])}">›</button></div></div>
<div class="bloc base"><p><b>{e(r_["base"])}</b> {e(r_["base_p"])}</p><ul>{"".join(f'<li><a href="{url(l, "role:" + r["id"])}"><img src="{A}/roles/{r["id"]}-360.webp" width="360" height="360" alt="" loading="lazy" decoding="async">{e(nom(r, l))}</a></li>' for r in base)}</ul><a class="bouton" href="{url(l, "roles")}">{e(r_["tous"])}</a></div></section>
<section class="partout"><div class="bloc">{h2(t["partout"]["titre"])}<dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in t["partout"]["points"])}</dl></div></section>
{faq(l)}{guides(l)}{histoire(l)}
<section class="fin"><img class="decor" src="{A}/img/nuit-1920.webp" width="1920" height="1080" alt="" loading="lazy"><div class="bloc">{h2(t["fin"]["titre"])}{badges(l)}<p class="offre">{e(t["offre_court"])}</p></div></section>'''


# ───────── Direction C : la direction A, où la nuit raconte la partie étape par étape (idée de Lolly, 29 déc. 2026)
def accueil_c(l):
    t = T[l]; et = t["etapes"]; h = accueil_a(l)
    pas = "".join(f'<li>{ecran(k, l)}<div class="dire"><i class="num">{i}</i><b>{e(a)}</b><p>{e(b)}</p></div></li>' for i, (k, a, b) in enumerate(et["liste"][:3], 1))
    debut, reste = h.split('<section class="nuit">'); _, reste = reste.split('<img class="village"', 1)
    nuit = f'<section class="nuit">{tache("width:260px;left:-90px;top:14%;opacity:.35")}<div class="bloc">{h2(et["titre_c"])}<ol class="pas">{pas}</ol></div>'
    entete = f'<img class="decor" src="{A}/img/entete-2000.webp" srcset="{A}/img/entete-1200.webp 1200w, {A}/img/entete-2000.webp 2000w" sizes="(max-width:760px) 303vw, 108vw" width="2000" height="1000" alt="{e(t["alt"]["entete"])}" fetchpriority="high">'
    debut = re.sub(r"<picture>.*?</picture>", entete, debut, count=1)
    debut = re.sub(r"<h1>.*?</h1>", lambda _: f'<h1><small>{e(t["a_h1"])}</small>{e(t["slogan"][0])}<br><span class="sur"><span>{e(t["slogan"][1])}</span></span></h1>', debut, count=1)
    return (debut + nuit + '<img class="village"' + reste).replace(f'<div>{h2(t["jour"]["titre"])}', f'<div><i class="num">4</i>{h2(t["jour"]["titre"])}')


# ───────── Direction B : « La boîte de jeu »
def accueil_b(l):
    t = T[l]; par = {r["id"]: r for r in ROLES}; r_ = t["roles"]; pi = t["pioche"]
    eventail = [par[x] for x in ("witch", "necromancer", "white_rabbit", "cursed_jester", "werewolf")]
    jeu = json.dumps([[r["id"], nom(r, l), r[l]["carte"], url(l, "role:" + r["id"])] for r in ROLES], ensure_ascii=False).replace("<", "\\u003c")
    v = par["white_rabbit"]
    return f'''<section class="couvercle"><img class="decor" src="{A}/img/jour.webp" width="1600" height="1600" alt="" fetchpriority="high"><div class="bloc"><div class="mots"><h1 style="--n:{max(map(len, t["b_h1"]))}">{e(t["b_h1"][0])}<br>{e(t["b_h1"][1])}<br><span class="sur"><span>{e(t["b_h1"][2])}</span></span></h1><p>{e(t["b_intro"])}</p>{badges(l)}<p class="offre">{e(t["offre_court"])}</p></div>
<div class="pioche"><div class="eventail">{"".join(carte(r, l, False, f"f{i}", False) for i, r in enumerate(eventail) if r is not v)}<div class="tiree"><div class="recto">{carte(v, l, False, "", False)}</div><div class="verso"><img src="{A}/img/verso.webp" width="440" height="585" alt=""></div></div></div>
<div class="tirage"><p class="qui">{e(pi["titre"])}</p><p class="pouvoir" aria-live="polite"><b>{e(nom(v, l))}.</b> {e(v[l]["carte"])}</p><button type="button" class="bouton" data-encore="{e(pi["encore"])}">{e(pi["bouton"])}</button> <a href="{url(l, "role:white_rabbit")}">{e(pi["voir"])}</a></div><script type="application/json" class="jeu">{jeu}</script></div></div></section>
<section class="boite"><div class="bloc"><ul>{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in t["boite"])}</ul></div></section>
<section class="notice"><div class="bloc"><h2>{e(t["etapes"]["titre"])}</h2><ol>{"".join(f'<li>{ecran(k, l)}<b>{e(a)}</b><p>{e(b)}</p></li>' for k, a, b in t["etapes"]["liste"])}</ol></div></section>
<section class="narrateur"><div class="bloc"><div class="plateau"><div class="mots">{h2(t["voix"]["titre"])}{paras(t["voix"]["p"])}<p class="choix">{e(t["voix"]["choix"])}</p></div>{voix(l, "mora")}{voix(l, "nyx")}</div></div></section>
<section class="collection"><div class="bloc"><div class="tete">{h2(r_["titre"])}<p>{e(r_["p"])}</p></div>
<h3>{e(r_["alpha"])} <span>{e(r_["alpha_p"])}</span></h3><div class="tapis">{"".join(carte(r, l) for r in ROLES if r["alpha"])}</div>
<h3>{e(r_["base"])} <span>{e(r_["base_p"])}</span></h3><div class="tapis huit">{"".join(carte(r, l) for r in ROLES if not r["alpha"])}</div><a class="bouton" href="{url(l, "roles")}">{e(r_["tous"])}</a></div></section>
<section class="partout"><div class="bloc">{h2(t["partout"]["titre"])}<dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in t["partout"]["points"])}</dl></div></section>
{faq(l)}{guides(l)}{histoire(l)}
<section class="fin"><div class="bloc"><div>{h2(t["fin"]["titre"])}{badges(l)}<p class="offre">{e(t["offre_court"])}</p></div><div class="main">{"".join(carte(par[x], l, False, f"f{i}") for i, x in enumerate(("seer", "werewolf", "hunter")))}</div></div></section>'''


# ───────── Pages suivantes : pour l'instant, leur place et leur sommaire
def maquette(l, cle):
    t = T[l]
    if cle.startswith("role:"):
        r = next(r for r in ROLES if r["id"] == cle[5:]); intro, pts = t["pages"]["role"]
        return (f'<section class="maquette fiche"><div class="bloc"><img src="{A}/roles/{r["id"]}.webp" width="720" height="720" alt="{e(nom(r, l))}"><div><p class="statut">{e(t["bientot"])}</p><h1>{e(nom(r, l))}</h1><p class="camp">{e(t["camp"][r["camp"]])}</p><p class="court">{e(r[l]["court"])}</p><p>{e(intro)}</p><ul>' + "".join(f"<li>{e(p)}</li>" for p in pts) + f'</ul><a class="bouton" href="{url(l, "roles")}">{e(t["roles"]["tous"])}</a></div></div></section>', f'{nom(r, l)} | {t["app"]}', r[l]["court"])
    h, intro, pts = t["pages"][cle]
    grille = '<div class="tapis">' + "".join(carte(r, l) for r in ROLES) + "</div>" if cle == "roles" else "<ul>" + "".join(f"<li>{e(p)}</li>" for p in pts) + "</ul>"
    return (f'<section class="maquette"><div class="bloc"><p class="statut">{e(t["bientot"])}</p><h1>{e(h)}</h1><p>{e(intro)}</p>{grille}<a class="bouton" href="{url(l, "accueil")}">{e(t["retour_accueil"])}</a></div></section>', f'{h} | Night Claw', intro)


CLES = ["accueil", "regles", "roles", "blog"] + ["role:" + r["id"] for r in ROLES]
if __name__ == "__main__":
    shutil.rmtree(f"{RACINE}/_directions", ignore_errors=True); n = 0
    for d in "abc":
        for l in LANGUES:
            for c in CLES:
                if c == "accueil":
                    s = T[l]["seo"]
                    pre = (f'<link rel="preload" as="image" type="image/webp" media="(max-width:760px)" imagesrcset="{A}/img/nuit-mobile-640.webp 640w, {A}/img/nuit-mobile-1080.webp 1080w" imagesizes="100vw">\n' if d == "a" else "")
                    h = page(l, c, d, dict(a=accueil_a, b=accueil_b, c=accueil_c)[d](l), s["titre"], s["desc"], pre, donnees(l))
                else:
                    corps, ttl, desc = maquette(l, c); h = page(l, c, d, corps, ttl, desc)
                p = f"{RACINE}/_directions/{d}{url(l, c)}index.html"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(h); n += 1
    print(n, "pages")
