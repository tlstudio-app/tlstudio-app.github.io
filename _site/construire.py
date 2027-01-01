"""Construit les pages du site.  python3 _site/construire.py
Écrit les pages à la racine du dépôt et sitemap.xml. Une page qui n'est pas dans FINIES reste en noindex et hors du sitemap."""
import datetime, html, json, os, re, shutil, sys, math
from urllib.parse import quote, urlencode
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); sys.path.insert(0, ICI)
from PIL import Image
from textes import T, APP_STORE, PLAY
from contenus import ARTICLES, BLOG, FICHES
from articles_fr import ARTICLES_FR, REGLES; ARTICLES.update(ARTICLES_FR)
from articles_fr2 import ARTICLES_FR2; ARTICLES.update(ARTICLES_FR2)
from fiches_fr import FICHES_FR
FICHES.update(FICHES_FR)
ROLES = json.load(open(f"{ICI}/roles.json")); SELECTION = json.load(open(f"{ICI}/selection.json")); SITE = "https://tlstudio.app"; LANGUES = ("fr", "en", "es")


def e(s):
    """Texte -> HTML, avec l'apostrophe et les espaces insécables de la typographie française."""
    return html.escape(re.sub(r"« ", "«\u00a0", re.sub(r" ([?!:;»])", "\u00a0\\1", s.replace("'", "’"))))


A = "/assets/site"
SEG = {"fr": dict(regles="regles", roles="roles", blog="blog"), "en": dict(regles="rules", roles="roles", blog="blog"), "es": dict(regles="reglas", roles="roles", blog="blog")}
VERSION = "2"
FINIES = {"accueil"}
GOOGLE = '<meta name="google-site-verification" content="NDYfTuz67fHcSC0JtaJhmEgoCuURwqawcfbWYEo8Jmo">'


def url(l, page):
    b = "/" if l == "fr" else f"/{l}/"
    if page == "accueil": return b
    if page.startswith("role:"):
        r = next(r for r in ROLES if r["id"] == page[5:]); return f"{b}{SEG[l]['roles']}/{r[l]['slug']}/"
    if page.startswith("article:"):   # un article absent dans une langue mène au blog de cette langue
        a = ARTICLES[page[8:]]; return f"{b}{SEG[l]['blog']}/" + (f"{a['slug']}/" if a["l"] == l else "")
    return f"{b}{SEG[l][page]}/"


def existe(l, page): return not page.startswith("article:") or ARTICLES[page[8:]]["l"] == l


def titre(s):
    """Titre : la dernière ligne passe sur le trait de surligneur. « ~ » : à la ligne sur téléphone seulement."""
    *a, z = s.split("|"); return "".join(f"{e(x)}<br>" for x in a).replace("~", ' <br class="tel">') + (f'<span class="sur"><span>{e(z)}</span></span>' if a else e(z))
def h2(s): return f'<h2 style="--n:{max(map(len, s.split("|")))}{";--m:" + str(max(map(len, s.replace("~", "|").split("|")))) if "~" in s else ""}">{titre(s)}</h2>'
def paras(ps): return "".join(f"<p>{e(p)}</p>" for p in ps)
def nom(r, l): return r[l]["nom"][0].upper() + r[l]["nom"][1:]


def calques(l):
    """L'entête : les 5 calques de Lolly, du plus loin au plus près (parallaxe)"""
    return "".join(f'<img class="decor {n}" src="{A}/img/entete-{n}-2000.webp" srcset="{A}/img/entete-{n}-1200.webp 1200w, {A}/img/entete-{n}-2000.webp 2000w" sizes="(max-width:600px) 230vw, 150vw" width="2000" height="1000" alt="{e(T[l]["alt"]["entete"]) if n == "loups" else ""}"{' fetchpriority="high"' if n == "loups" else ""}>'
                   for n in ("ciel", "lune", "loups", "taches", "village"))


def badges(l, cls=""):
    t = T[l]; W = {"app_store": dict(fr=418, en=395, es=395)[l], "google_play": dict(fr=447, en=446, es=446)[l]}
    return f'<div class="badges {cls}">' + "".join(
        f'<a href="{u}" data-store="{s}" rel="noopener"><img src="{A}/img/{k}-{l}.webp" width="{W[k]}" height="132" alt="{e(t[a])}"></a>'
        for u, k, a, s in ((APP_STORE, "app_store", "badge_ios", "ios"), (PLAY, "google_play", "badge_android", "android"))) + "</div>"


def telecharger(l):
    """Un seul bouton sur tout le site. Sur téléphone, site.js le fait mener au bon store ; sur ordinateur, il ouvre la fenêtre du QR code"""
    return f'<div class="badges un"><a class="bouton" href="/nightclaw/" data-app="{APP_STORE} {PLAY}" rel="noopener">{e(T[l]["bouton_app"])}</a><small>{e(T[l]["appareils"])}</small></div>'


def magasins(l):
    t = T[l]; return f'<dialog class="magasins" aria-labelledby="magasins"><form method="dialog"><button aria-label="{e(t["fermer"])}">×</button></form><p id="magasins">{e(t["qr"][0])}</p><img class="qr" src="{A}/img/qr-app.svg" width="220" height="220" alt="{e(t["qr"][1])}">{badges(l)}</dialog>'


def ecran(k, l, cls="", lazy=True, alt=None):
    return f'<img class="ecran {cls}" src="{A}/ecrans/{k}-{l}.webp" width="560" height="{Image.open(f"{RACINE}{A}/ecrans/{k}-{l}.webp").height}" alt="{e(alt or T[l]["alt"][k])}"{" loading=lazy" if lazy else ""}>'


def camp(r):
    """Badge de camp de l'app : fourche pour le village, patte pour les loups (le Loup Blanc compris)."""
    k = "villager" if r["camp"] == "villagers" else "werewolf"
    return f'<i class="camp-{k}">{icone("pitchfork" if k == "villager" else "werewolf")}</i>'


def vignette(r, l, sizes, bouton=None):
    """La carte de rôle de l'app (RoleCard) : crème quand le rôle est choisi. Sert aux compositions et aux rôles de base.
    bouton = True / False : carte à toucher (choisie ou non) dans « Composez vos parties »."""
    img = f'<img src="{A}/roles/{r["id"]}-360.webp" srcset="{A}/roles/{r["id"]}-360.webp 360w, {A}/roles/{r["id"]}.webp 720w" sizes="{sizes}" width="360" height="360" alt="" loading="lazy">'
    dedans = f'<span class="cadre"><span class="art">{img}</span>{camp(r)}<b>{e(nom(r, l))}</b></span>'
    if bouton is not None: return f'<button type="button" class="carte" data-role="{r["id"]}" data-poids="{POIDS[r["id"]]}" aria-pressed="{str(bouton).lower()}">{dedans}</button>'
    return f'<a class="carte" href="{url(l, "role:" + r["id"])}">{dedans}</a>'


def grande(r, l, sizes="(max-width:760px) 74vw, 300px"):
    """La carte du carrousel « Les rôles sélectionnés pour ta partie » (RoleCarouselCard) : c'est ainsi qu'on présente un rôle Alpha (Lolly, 29 déc. 2026)."""
    return (f'<a class="grande" data-camp="{"villagers" if r["camp"] == "villagers" else "werewolves"}" href="{url(l, "role:" + r["id"])}"><span class="cadre"><img src="{A}/roles/{r["id"]}.webp" srcset="{A}/roles/{r["id"]}-360.webp 360w, {A}/roles/{r["id"]}.webp 720w" sizes="{sizes}" width="720" height="720" alt="" loading="lazy">'
            f'{camp(r)}<span class="texte"><b>{e(nom(r, l))}</b><span>{e(r[l]["court"])}</span></span></span></a>')


# Jauge d'équilibre : mêmes poids et mêmes seuils que l'app (configs.json « balanceWeight », appConfig.balance), vérifiés le 29 déc. 2026
POIDS = dict(villager=1, werewolf=-6, seer=5, witch=5, hunter=5, cupid=3, little_girl=4, thief=0, protector=5, rabid_wolf=-9, white_rabbit=2, red_riding_hood=1, inquisitor=5, white_wolf=-2, necromancer=4, cursed_jester=0, elder=3, prankster_elf=3)   # dans l'ordre de la grille de l'app
def niveau(s): return "balanced" if abs(s) <= 3 else ("villagers" if s > 0 else "werewolves") + ("Strong" if abs(s) >= 9 else "")
def panneau(l, n, loups, pris=("seer", "witch")):
    """L'écran « Sélection des rôles » de l'app en entier (RoleSelectionScreen, 390 x 844), dans un téléphone, à essayer : mêmes mesures, mêmes boutons, mêmes animations (Lolly, 30 déc. 2026). Le mouvement est dans selection.js."""
    t = T[l]["composer"]; x = SELECTION[l]; r = {i["id"]: i for i in ROLES}; vill = n - loups - len(pris); s = loups * POIDS["werewolf"] + vill * POIDS["villager"] + sum(POIDS[i] for i in pris); niv = niveau(s)
    im = lambda i: f'<img src="{A}/roles/{i}-360.webp" width="360" height="360" alt="" loading="lazy">'
    info = lambda i: f'<button type="button" class="info" data-fiche="{i}" aria-label="{e(x["voir"].replace("{{role}}", nom(r[i], l)))}">{icone("info")}</button>'
    grille = lambda alpha: '<div class="choix-roles">' + "".join(f'<div class="choix">{vignette(r[i], l, "170px", i in pris)}{info(i)}</div>' for i in POIDS if i not in ("werewolf", "villager") and r[i]["alpha"] == alpha) + "</div>"
    recap = "".join(f'<button type="button" data-id="{i}" aria-label="{k} {e(nom(r[i], l))}">{im(i)}{f"<em>{k}</em>" if k > 1 else ""}</button>' for i, k in [("werewolf", loups), ("villager", vill), *((i, 1) for i in pris)] if k)
    prop = x["proposer"]; courriel = "mailto:contact@tlstudio.app?" + urlencode({"subject": "Night Claw " + prop["emailSubjectSuffix"], "body": prop["emailBody"]}, quote_via=quote)
    pas = lambda sens, quoi, i: f'<button type="button" class="touche sang" data-sens="{sens}" aria-label="{e(t[quoi])}">{icone(i)}</button>'
    return (f'<div class="panneau" data-joueurs="{n}" data-fiches="{A}/roles/fiches-{l}.json" data-textes="{e(json.dumps({**t["niveaux"], "plein": t["plein"], "un": nom(r["villager"], l), "plusieurs": t["villageois"]}, ensure_ascii=False))}"><div class="vue">'
            f'<div class="liste" tabindex="0" role="group" aria-label="{e(t["ecran"])}">'
            f'<div class="ligne loups"><span class="medaillon">{im("werewolf")}{info("werewolf")}</span><b>{e(t["loups"])}</b><span class="pas-a-pas">{pas(-1, "retirer", "minus")}<output data-loups>{loups}</output>{pas(1, "ajouter", "plus")}</span></div>'
            f'<div class="ligne villageois"><span class="medaillon">{im("villager")}{info("villager")}</span><span class="reste"><b>{e(t["villageois"])}</b><small>{e(t["completer"])}</small></span><span class="complet" hidden>{t["aucun"]}</span><output data-villageois>{vill}</output></div>'
            f'<div class="rayon">{e(t["speciaux"])}</div>{grille(False)}<div class="rayon">{e(t["alpha"])}</div>{grille(True)}'
            f'<div class="proposer"><div><div><img src="{A}/img/nouveau-role.webp" width="240" height="240" alt="" loading="lazy"><span><b>{e(prop["title"])}</b><a class="touche blanche" href="{e(courriel)}"><span>{e(prop["cta"])}</span></a></span></div></div></div></div>'
            f'<div class="haut-ecran"><div class="barre-titre"><span class="retour">{icone("arrow-back")}</span><span class="nom-ecran">{e(t["ecran"])}</span></div>'
            f'<div class="jauge" style="--x:{.5 - s * .055:.3f}">{camp(r["villager"])}<span class="piste"><i class="bande"></i><i class="plein"></i><i class="trait"></i></span>{camp(r["werewolf"])}</div><div class="niveau" role="status" data-niveau="{niv}"><span>{e(t["niveaux"][niv])}</span></div></div>'
            f'<div class="pied-ecran"><i class="ombre"></i><i class="neon"></i><div class="recap">{recap}</div><button type="button" class="touche blanche jouer"><span>{e(t["jouer"]).replace("{n}", f"<b>{n}</b>")}</span></button><div class="mot" role="status"></div></div>'
            f'<div class="calque"><div class="corbeille" aria-hidden="true"><span>{e(x["supprimer"])}</span><i>{icone("trash")}</i></div></div><template class="croix">{icone("close")}</template></div></div>')
def composer(l):
    t = T[l]["composer"]; return f'<section class="composer"><div class="bloc"><div>{h2(t["titre"])}{paras(t["p"])}</div>{panneau(l, 8, 2)}</div></section>'


def glisse(titre_, pas, l):
    """Les étapes ; sur téléphone et tablette, flèches à droite du titre pour les faire défiler."""
    a, b = T[l]["pas"]; return (f'<div class="glisse"><div class="titre-fleches">{titre_}<div class="fleches"><button type="button" data-sens="-1" aria-label="{e(a)}" disabled>‹</button><button type="button" data-sens="1" aria-label="{e(b)}">›</button></div></div><ol class="pas">{pas}</ol></div>')


def voix(l, v):
    """La carte de l'écran « Qui mène la partie ? » de l'app (VoiceChoiceCard) : bouton, puis barres de la voix, puis « Réécouter »."""
    t = T[l]["voix"]; n = v.capitalize(); barres = "<i></i>" * 23
    return (f'<figure class="voix voix-{v}" data-voix="{A}/voix/{v}-{l}"><img src="{A}/img/{v}.webp" width="867" height="1224" alt="" loading="lazy">'
            f'<figcaption><b>{n}</b><span>{e(t[v])}</span></figcaption>'
            f'<button type="button" aria-label="{e(t["ecouter"].format(n=n))}" data-ecouter="{e(t["ecouter"].format(n=n))}" data-arreter="{e(t["arreter"].format(n=n))}">'
            f'<span class="lire">{icone("play")}{e(t["lire"])}</span><span class="relire">{icone("replay")}{e(t["relire"])}</span>'
            f'<span class="pilule" aria-hidden="true"><span class="barres">{barres}</span></span></button></figure>')


ONDES = ["M0 60V34C30 35 134 42 183 39C232 36 251 23 297 19C343 15 405 13 461 15C517 17 573 28 632 30C691 32 766 30 815 29C864 28 885 26 926 24C967 22 1011 16 1062 16C1113 16 1168 18 1231 21C1294 24 1405 34 1440 37V60z",
         "M0 60V16C23 19 86 33 140 33C194 33 264 13 325 14C386 15 453 38 504 40C555 42 583 32 630 29C677 26 730 22 787 22C844 22 914 31 974 31C1034 31 1084 23 1144 21C1204 19 1285 18 1334 20C1383 22 1422 33 1440 36V60z"]
def icone(n): return open(f"{ICI}/icones/{n}.svg").read().strip().replace("<svg ", f'<svg class="i-{n}" aria-hidden="true" ', 1)   # joueurs : dessinée par Lolly ; les autres viennent de l'app
def onde(i): return f'<svg class="onde" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="{ONDES[i % 2]}"/></svg>'


# Gouttes de sang sur tout le site (Lolly, 30 déc. 2026) : ses propres taches, relevées sur son calque (gouttes.json ; 0 à 3 pleines, 4 à 6 pâles)
GOUTTES = json.load(open(f"{os.path.dirname(os.path.abspath(__file__))}/gouttes.json"))
FORMES = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + "".join(f'<path id="g{i}" d="{d}"/>' for i, d in enumerate(GOUTTES)) + "</defs></svg>"
# Un groupe = (forme, distance au bord en vw, décalage en px, taille : min px + vw, vitesse, rotation). Tailles très différentes, de la gouttelette à la très grande (Lolly).
# Au centre (plus de 20 vw) : des pâles, qui passent derrière les textes. Les pleines tiennent dans la marge. Aucune n'est coupée (Lolly) : ni par le bord de l'écran, ni par la limite d'une partie (site.js)
GROUPES = (((4, .8, 0, 90, 8, .10, 0), (0, .7, 118, 6, 2.6, .24, 0), (2, 3.2, 78, 3, .6, .30, 0), (5, 44, 150, 40, 5, .15, 40), (6, 53, 236, 14, 1.6, .22, 90)),
           ((3, .6, 30, 2, 3.4, .20, 20), (6, 2, 130, 30, 3, .14, 0), (1, 2.8, 10, 3, .8, .32, 0), (4, 30, 60, 130, 14, .07, 120), (5, 27, 40, 22, 2.4, .18, 0), (6, 62, 330, 34, 4, .13, 200)),
           ((6, 1, -20, 120, 11, .06, 60), (1, 1.2, 104, 5, 1.7, .28, 0), (2, 3, 150, 3, .4, .34, 30), (5, 48, 210, 60, 8, .11, 150), (4, 41, 180, 12, 1.3, .2, 0)),
           ((5, 1.4, 60, 46, 4, .13, 80), (0, .5, 170, 1, 3.7, .22, 140), (2, 2.6, 30, 4, .7, .3, 0), (6, 34, 250, 90, 10, .09, 20), (4, 58, 20, 24, 3, .17, 250)),
           ((4, 1.6, 40, 60, 6, .12, 180), (3, .6, 10, 5, 1.4, .27, 0), (1, 2.4, 64, 4, 1.1, .3, 70), (5, 33, 300, 150, 16, .06, 10), (6, 33, 270, 18, 2, .2, 0)))
def gouttes(n, depart):
    """n groupes, un tous les 560 px, à gauche puis à droite ; ce qui dépasse de la partie est coupé"""
    return '<div class="gouttes" aria-hidden="true">' + "".join(
        f'<svg class="{"pale" if f > 3 else "pleine"}" data-v="{v}" viewBox="0 0 100 100" style="{"right" if (k + depart) % 2 else "left"}:calc({x}vw + {5 if f > 3 else 0}px);top:{130 + k * 560 + y}px;width:calc({m}px + {w}vw)"><use href="#g{f}"{f' transform="translate(50 50) rotate({r}) scale(.86) translate(-50 -50)"' if r else ""}/></svg>'
        for k in range(n) for f, x, y, m, w, v, r in GROUPES[(k * 2 + depart) % 5]) + "</div>"
def semer(corps):
    """Une couche de gouttes au fond de chaque partie, sauf celles dont le dessin en a déjà"""
    i = iter(range(99))
    def poser(m): return m[0] if re.search("affiche|morts|fin\\b", m[2] or "") else m[0] + gouttes(11 if re.search("tous|papier|maquette", m[2] or "") else 3, next(i))
    return re.sub(r'<(section|article)(?: class="([^"]*)")?[^>]*>', poser, corps)


def entete(l, page):
    t = T[l]; m = t["menu"]
    liens = "".join(f'<a href="{url(l, k)}"{" aria-current=page" if page == k or (k == "roles" and page.startswith("role:")) or (k == "blog" and page.startswith("article:")) else ""}>{e(m[k])}</a>' for k in ("regles", "roles", "blog"))
    langs = "".join(f'<a href="{url(x, page)}" hreflang="{x}" lang="{x}" data-lang="{x}" title="{T[x]["nom_langue"]}"{" aria-current=true" if x == l else ""}>{x.upper()}</a>' for x in LANGUES)
    bands = "".join(f'<div class="bandeau" lang="{x}" data-pour="{x}" hidden><span>{e(T[x]["bandeau"][0])}</span><a href="{url(x, page)}" hreflang="{x}" data-lang="{x}">{e(T[x]["bandeau"][1])}</a><button type="button" aria-label="{e(T[x]["bandeau"][2])}">×</button></div>' for x in LANGUES if x != l)
    return (f'<a class="passer" href="#contenu">{e(t["passer"])}</a>{bands}<header class="haut"><a class="marque" href="{url(l, "accueil")}"><img src="/assets/icon.webp" width="40" height="40" alt=""><span>{e(t["app"].split(":")[0].strip())}<br>Night Claw</span></a>'
            f'<nav class="menu" aria-label="Menu">{liens}</nav><nav class="langues" aria-label="{e(t["langue"])}">{langs}</nav></header>')


# Le nom du jeu en très grand, pour finir chaque page (Lolly, 29 déc. 2026). Le nombre = la largeur de la ligne dans la police (en em) : chaque ligne remplit la largeur.
ENSEIGNE = dict(fr=(("LOUP GAROU", 7.227), ("NIGHT CLAW", 7.043)), en=(("WEREWOLF", 6.155), ("NIGHT CLAW", 7.043)), es=(("HOMBRE LOBO", 8.137), ("NIGHT CLAW", 7.043)))
def enseigne(l): return '<div class="enseigne" aria-hidden="true">' + "".join(f'<span style="--em:{n}">{x}</span>' for x, n in ENSEIGNE[l]) + "</div>"


def flash(l): return f'<aside class="flash"><img src="/assets/icon.webp" width="48" height="48" alt=""><p>{e(T[l]["qr"][0])}</p><img class="qr" src="{A}/img/qr-app.svg" width="104" height="104" alt="{e(T[l]["qr"][1])}"></aside>'


def pied(l):
    t = T[l]; p = t["pied"]; m = t["menu"]
    return (f'<footer class="pied"><div class="rideau"><div class="bloc"><div><b>{e(p["jeu"])}</b>' + "".join(f'<a href="{url(l, k)}">{e(m[k])}</a>' for k in ("regles", "roles", "blog")) + '<a href="' + (url(l, "article:halloween") if ARTICLES["halloween"]["l"] == l else "/nightclaw/halloween-2026/") + '">' + e(p["halloween"]) + '</a></div>'
            f'<div><b>{e(p["suivre"])}</b>' + "".join(f'<a href="{u}" rel="noopener">{n}</a>' for n, u in t["reseaux"]) + '</div>'
            f'<div><b>{e(p["studio"])}</b><a href="mailto:contact@tlstudio.app">contact@tlstudio.app</a><a href="/nightclaw/privacy/">{e(p["privacy"])}</a><a href="/nightclaw/terms/">{e(p["terms"])}</a></div>'
            f'<p>© 2026 T&amp;L Studio</p></div>{onde(0)}</div>{enseigne(l)}</footer>')


def page(l, cle, corps, ttl, desc, ld=None):
    u = SITE + url(l, cle)
    alt = "".join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{url(x, cle)}">' for x in LANGUES if existe(x, cle)) + f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("fr", cle)}">'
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
{'<meta name="robots" content="noindex">' if cle not in FINIES else GOOGLE if url(l, cle) == "/" else ''}
<link rel="canonical" href="{u}">
{alt}
<meta name="theme-color" content="#1a0b0c">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(T[l]["app"])}"><meta property="og:locale" content="{loc}"><meta property="og:url" content="{u}">
<meta property="og:title" content="{e(ttl)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}{A}/img/partage.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{A}/polices/bowlby-sc.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}/commun.css?v={VERSION}"><link rel="stylesheet" href="{A}/accueil.css?v={VERSION}">
{'<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>' if ld else ''}
</head>
<body class="a p-{cle.split(":")[0]}">
{entete(l, cle)}
{FORMES}
<main id="contenu">
{semer(corps)}
</main>
{pied(l)}
{flash(l)}
<script src="{A}/mesure.js?v={VERSION}" defer></script><script src="{A}/site.js?v={VERSION}" defer></script>{f'<script src="{A}/selection.js?v={VERSION}" defer></script>' if 'class="panneau"' in corps else ''}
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


# ───────── Accueil : « Une nuit au village ». La nuit raconte la partie étape par étape, puis le jour se lève
def lien_mail(x): return x.replace("contact@tlstudio.app", '<a href="mailto:contact@tlstudio.app">contact@tlstudio.app</a>')
def faq(l):
    t = T[l]["faq"]; return f'<section class="faq"><div class="bloc"><h2>{e(t["titre"])}</h2><div class="questions">' + "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{lien_mail(e(r))}</p></details>' for i, (q, r) in enumerate(t["liste"])) + '</div></div></section>'
def guides(l):
    t = T[l]["guides"]; img = dict(regles="villager", roles="white_rabbit", blog="cursed_jester")
    return f'<section class="guides"><div class="bloc"><h2>{e(t["titre"])}</h2><div class="trois">' + "".join(f'<a href="{url(l, k)}"><img src="{A}/roles/{img[k]}.webp" width="720" height="720" alt="" loading="lazy"><b>{e(n)}</b><span>{e(p)}</span></a>' for k, n, p in t["liste"]) + '</div></div></section>'
def histoire(l):
    t = T[l]["histoire"]
    return (f'<section class="histoire" id="studio"><div class="bloc"><figure class="film"><video muted loop playsinline preload="none" poster="/assets/nightclaw/halloween-2026/lolly-poster.webp" width="720" height="1280" aria-label="{e(T[l]["alt"]["dessin"])}" data-src="/assets/nightclaw/halloween-2026/lolly-drawing-necromancer-720.mp4"></video><button type="button" aria-label="{e(t["film"])}" data-lire="{e(t["film"])}" data-pause="{e(t["pause"])}"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="lire" d="M7 4.5v15l13-7.5z"/><path class="stop" d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg></button><figcaption>{e(t["dessin"])}</figcaption></figure>'
            f'<div>{h2(t["titre"])}{paras(t["p"])}<ul class="equipe"><li><img src="{A}/img/aurelie.webp" width="256" height="300" alt="" loading="lazy"><span>{e(t["lolly"])}</span></li><li><img src="{A}/img/anthony.webp" width="194" height="300" alt="" loading="lazy"><span>{e(t["tito"])}</span></li></ul>'
            f'<p class="ecrire">{e(t["ecrire"])}<br><a href="mailto:contact@tlstudio.app">contact@tlstudio.app</a></p></div></div></section>')


def deux(s, sur=False):
    """Une phrase du slogan sur deux lignes, coupée au plus équilibré."""
    m = s.split(" "); k = min(range(1, len(m)), key=lambda k: max(len(" ".join(m[:k])), len(" ".join(m[k:]))))
    return " <br>".join(f'<span class="sur"><span>{e(x)}</span></span>' if sur else e(x) for x in (" ".join(m[:k]), " ".join(m[k:])))


def autour(l):
    """La table vue du dessus : le téléphone au centre, huit joueurs autour, le soupçon passe de l'un à l'autre."""
    t = T[l]["autour"]; qui = ("david", "ndja", "etan", "lolly", "paul", "nathalie", "sam", "nono")
    places = "".join(f'<img src="{A}/img/joueur-{n}.webp" width="220" height="220" alt="" loading="lazy">' for n in qui)
    places = "".join(f'<li style="left:{50 + 41 * math.cos(math.pi * (2 * i - 3) / 8):.1f}%;top:{50 + 41 * math.sin(math.pi * (2 * i - 3) / 8):.1f}%;--i:{i};--r:{(-5, 4, -3, 6)[i % 4]}deg">{p}</li>' for i, p in enumerate(places.replace("><", ">\n<").split("\n")))
    return f'<section class="autour"><div class="bloc"><div class="ronde" aria-hidden="true">{ecran("loups", l)}<ul>{places}</ul></div><div>{h2(t["titre"])}{paras(t["p"])}</div></div></section>'


def morts(l):
    """La Nécromancienne, juste après le jour : le village vient d'éliminer quelqu'un, et les morts jouent encore (Lolly, 30 déc. 2026)."""
    t = T[l]["morts"]
    return (f'<section class="morts">{onde(1)}<img class="decor" src="{A}/img/morts-1920.webp" srcset="{A}/img/morts-1200.webp 1200w, {A}/img/morts-1920.webp 1920w" sizes="(max-width:1000px) 190vw, 100vw" width="1920" height="1080" alt="{e(t["alt"])}" loading="lazy">'
            f'{ecran("morts", l)}<div class="bloc"><div>{h2(t["titre"])}{paras(t["p"])}<a class="bouton" href="{url(l, "role:necromancer")}">{e(t["lien"])}</a></div></div></section>')


def accueil(l):
    t = T[l]; alpha = [r for r in ROLES if r["alpha"]]; base = [r for r in ROLES if not r["alpha"]]; r_ = t["roles"]; et = t["etapes"]
    pas = "".join(f'<li>{ecran(k, l)}<div class="dire"><i class="num">{i}</i><b>{e(a)}</b><p>{e(b)}</p></div></li>' for i, (k, a, b) in enumerate(et["liste"], 1))
    a, b = t["slogan"]
    return f'''<section class="affiche">{calques(l)}<div class="bloc"><h1>{deux(a)}<br>{deux(b, True)} <small>{e(t["h1"])}</small></h1>{telecharger(l)}</div></section>
{autour(l)}
<section class="narrateur"><div class="bloc"><div>{h2(t["voix"]["titre"])}{paras(t["voix"]["p"])}<p class="choix">{e(t["voix"]["choix"])}</p></div><div><div class="duo">{voix(l, "mora")}{voix(l, "nyx")}</div><p class="sous-titre" aria-hidden="true"></p></div></div></section>
<div class="cycle"><div class="astres" aria-hidden="true"><img class="lune" src="{A}/img/lune.webp" width="709" height="709" alt=""></div>
<section class="nuit"><div class="bloc">{glisse(h2(et["titre"]), pas, l)}</div><img class="village" src="{A}/img/village.webp" width="1600" height="809" alt="" loading="lazy"></section>
<section class="jour">{onde(0)}<div class="bloc"><div class="lever"><img class="soleil" src="{A}/img/soleil.webp" width="710" height="710" alt="" loading="lazy"><div class="paire">{ecran("vote", l)}{ecran("fin", l)}</div></div><div><i class="num">{len(et["liste"]) + 1}</i>{h2(t["jour"]["titre"])}{paras(t["jour"]["p"])}</div></div></section></div>
{morts(l)}
<section class="galerie">{onde(1)}<div class="bloc"><div class="tete">{h2(r_["titre"])}<p>{e(r_["p"])}</p></div></div>
<div class="bloc base"><p><b>{e(r_["base"])}</b></p><ul>{"".join(f'<li>{vignette(r, l, "150px")}</li>' for r in base)}</ul></div>
<div class="bloc"><p class="puis">{e(r_["p2"])}</p></div>
<div class="bloc suite"><p><b>{e(r_["alpha"])}</b></p><div class="fleches"><button type="button" data-sens="-1" aria-label="{e(r_["retour"])}">‹</button><button type="button" data-sens="1" aria-label="{e(r_["defiler"])}">›</button></div></div>
<div class="defile" tabindex="0" role="region" aria-label="{e(r_["alpha"])}">{"".join(grande(r, l) for r in alpha)}</div>
<div class="bloc"><a class="bouton" href="{url(l, "roles")}">{e(r_["tous"])}</a></div></section>
{composer(l)}
<section class="partout"><div class="bloc">{h2(t["partout"]["titre"])}<dl>{"".join(f'<div><dt><i class="rond">{icone(i)}</i>{e(a)}</dt><dd>{e(b)}</dd></div>' for i, (a, b) in zip(("joueurs", "mobile", "no_wifi", "replay", "music"), t["partout"]["points"]))}</dl></div></section>
{faq(l)}{guides(l)}{histoire(l)}
<section class="fin"><img class="decor" src="{A}/img/nuit-1920.webp" width="1920" height="1080" alt="" loading="lazy"><div class="bloc">{h2(t["fin"]["titre"])}{telecharger(l)}</div></section>{magasins(l)}'''


# ───────── Pages suivantes : pour l'instant, leur place et leur sommaire
def maquette(l, cle):
    t = T[l]
    if cle.startswith("role:"):
        r = next(r for r in ROLES if r["id"] == cle[5:]); intro, pts = t["pages"]["role"]
        return (f'<section class="maquette fiche"><div class="bloc"><img src="{A}/roles/{r["id"]}.webp" width="720" height="720" alt="{e(nom(r, l))}"><div><p class="statut">{e(t["bientot"])}</p><h1>{e(nom(r, l))}</h1><p class="camp">{e(t["camp"][r["camp"]])}</p><p class="court">{e(r[l]["court"])}</p><p>{e(intro)}</p><ul>' + "".join(f"<li>{e(p)}</li>" for p in pts) + f'</ul><a class="bouton" href="{url(l, "roles")}">{e(t["roles"]["tous"])}</a></div></div></section>', f'{nom(r, l)} | {t["app"]}', r[l]["court"])
    h, intro, pts = t["pages"][cle]
    if cle == "roles":
        # Tous les rôles en grande carte avec leur description, les rôles de base comme les rôles Alpha (Lolly, 29 déc. 2026)
        loups = sum(r["camp"] != "villagers" for r in ROLES)
        filtre = f'<div class="filtre" role="group" aria-label="{e(t["filtre"][0])}">' + "".join(f'<button type="button" data-camp="{c}" aria-pressed="{str(not c).lower()}">{e(m)} <span>{n}</span></button>' for c, m, n in (("", t["filtre"][1], len(ROLES)), ("werewolves", t["filtre"][2], loups), ("villagers", t["filtre"][3], len(ROLES) - loups))) + "</div>"
        grille = filtre + "".join(f'<h2 class="groupe"><span>{e(t["roles"][g].split(" ", 1)[0])}</span> {e(t["roles"][g].split(" ", 1)[1])}</h2><div class="tapis grandes">' + "".join(grande(r, l, "(max-width:560px) 45vw, (max-width:900px) 46vw, 300px") for r in ROLES if r["alpha"] == a) + "</div>" for g, a in (("base", False), ("alpha", True)))
        return (f'<section class="maquette tous"><div class="bloc"><h1>{e(h)}</h1><p>{e(intro)}</p>{grille}<a class="bouton" href="{url(l, "accueil")}">{e(t["retour_accueil"])}</a></div></section>', f'{h} | {t["app"]}', intro)
    grille = "<ul>" + "".join(f"<li>{e(p)}</li>" for p in pts) + "</ul>"
    return (f'<section class="maquette"><div class="bloc"><p class="statut">{e(t["bientot"])}</p><h1>{e(h)}</h1><p>{e(intro)}</p>{grille}<a class="bouton" href="{url(l, "accueil")}">{e(t["retour_accueil"])}</a></div></section>', f'{h} | {t["app"]}', intro)


# ───────── Fiche de rôle et article : les modèles
def fil(l, *etapes):
    """Fil d'Ariane visible, et sa version pour Google."""
    ld = {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate(etapes, 1)]}
    return '<nav class="fil" aria-label="' + e(T[l]["fil"]) + '">' + "".join(f'<a href="{u}">{e(n)}</a>' for n, u in etapes[:-1]) + f'<span aria-current="page">{e(etapes[-1][0])}</span></nav>', ld


def table(l, roles):
    """Une composition en cartes, avec le nombre d'exemplaires."""
    r = {x["id"]: x for x in ROLES}
    return f'<ul class="table t{len(roles)}">' + "".join(f'<li>{vignette(r[i], l, "(max-width:760px) 30vw, 170px")}{f"<em>×{n}</em>" if n > 1 else ""}</li>' for i, n in roles) + "</ul>"


def questions(liste): return '<div class="questions">' + "".join(f'<details{" open" if i == 0 else ""}><summary>{e(q)}</summary><p>{e(x)}</p></details>' for i, (q, x) in enumerate(liste)) + "</div>"
def voisins(l, v, suite, texte):
    r = {x["id"]: x for x in ROLES}
    return f'<section class="voisins"><div class="bloc">{h2(v[0])}<div class="tapis grandes">{"".join(grande(r[i], l) for i in v[1])}</div><a class="bouton" href="{suite}">{e(texte)}</a></div></section>'
def final(l):
    t = T[l]; return f'<section class="fin"><img class="decor" src="{A}/img/nuit-1920.webp" width="1920" height="1080" alt="" loading="lazy"><div class="bloc">{h2(t["fin"]["titre"])}{telecharger(l)}</div></section>{magasins(l)}'


def fiche(l, r):
    t = T[l]; f = FICHES[(l, r["id"])]; nav, ld = fil(l, (t["menu"]["roles"], url(l, "roles")), (nom(r, l), url(l, "role:" + r["id"]))); g = f"{A}/roles/{r['id']}-grand"
    score = sum(POIDS[k] * n for k, n in f["compo"]["roles"]); assert abs(score) <= 3 and str(sum(n for _, n in f["compo"]["roles"])) in f["compo"]["titre"], (r["id"], score)   # la jauge de l'app la donne équilibrée, et le titre dit le bon nombre de joueurs
    pas = "".join(f'<li>{ecran(k, l, alt=f["alt"][k])}<div class="dire"><i class="num">{i}</i><b>{e(a)}</b><p>{e(b)}</p></div></li>' for i, (k, a, b) in enumerate(f["pas"], 1))
    corps = (f'<section class="affiche-role"><img class="decor" src="{g}-1600.webp" srcset="{g}-900.webp 900w, {g}-1600.webp 1600w" sizes="(max-width:760px) 100vw, 62vw" width="1600" height="1600" alt="{e(nom(r, l))}" fetchpriority="high"><div class="bloc">{nav}<h1 style="--n:{max(map(len, nom(r, l).replace("-", " ").split()))}">{e(nom(r, l))}</h1>'
             f'<p class="etiquettes"><span>{camp(r)}{e(t["camp"][r["camp"]])}</span>' + (f'<span class="est-alpha">{e(t["role_alpha"])}</span>' if r["alpha"] else "") + f'</p><p class="chapo">{e(f["intro"])}</p></div></section>'
             f'<section class="pouvoir"><div class="bloc">{glisse(h2(f["pouvoir"]), pas, l)}</div></section>'
             f'<section class="conseils">{onde(1)}<div class="bloc">' + "".join(f'<div><h2>{e(a)}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in b)}</ul></div>' for a, b in f["conseils"]) + '</div></section>'
             f'<section class="tablee"><div class="bloc">{h2(f["compo"]["titre"])}{paras(f["compo"]["p"])}{table(l, f["compo"]["roles"])}</div></section>'
             + (f'<section class="idee"><div class="bloc">{h2(f["idee"]["titre"])}{paras(f["idee"]["p"])}<p><a class="bouton" href="mailto:contact@tlstudio.app">{e(t["proposer"])}</a></p></div></section>' if "idee" in f else "") +
             f'<section class="faq"><div class="bloc"><h2>{e(t["questions"])}</h2>{questions(f["faq"])}</div></section>' + voisins(l, f["voisins"], url(l, "roles"), t["roles"]["tous"]) + final(l))
    return corps, f["ttl"], f["desc"], {"@context": "https://schema.org", "@graph": [ld]}


def image_article(a): return f"{A}/img/{a['image']}.webp" if a.get("table") else f"{A}/roles/{a['image']}.webp"   # "table" : des smileys autour de la table (couverture.py), et leur description


def tableau(tete, lignes): return '<div class="tableau"><table><thead><tr>' + "".join(f'<th scope="col">{e(x)}</th>' for x in tete) + "</tr></thead><tbody>" + "".join(f'<tr><th scope="row">{e(x[0])}</th>' + "".join(f"<td>{e(y)}</td>" for y in x[1:]) + "</tr>" for x in lignes) + "</tbody></table></div>"


def ordre(l, liste):
    """L'ordre de la nuit : chaque rôle avec son dessin, quand on l'appelle et ce qu'il fait."""
    r = {x["id"]: x for x in ROLES}
    return '<ol class="ordre">' + "".join(f'<li><a href="{url(l, "role:" + i)}"><img src="{A}/roles/{i}-360.webp" width="360" height="360" alt="" loading="lazy"><b>{e(nom(r[i], l))}</b></a><span class="quand">{e(q)}</span><p>{e(x)}</p></li>' for i, q, x in liste) + "</ol>"


def photo(k, legende, cls=""):
    w, h_ = Image.open(f"{RACINE}{A}/img/{k}.webp").size; return f'<figure class="photo {cls}"><img src="{A}/img/{k}.webp" width="{w}" height="{h_}" alt="{e(legende)}" loading="lazy"><figcaption>{e(legende)}</figcaption></figure>'


def lire(l, cles):
    """« À lire aussi » : liens vers d'autres articles et vers les règles."""
    return f'<aside class="a-lire"><b>{e(T[l]["lire_aussi"])}</b><ul>' + "".join(f'<li><a href="{url(l, k if k == "regles" else "article:" + k)}">{e((REGLES if k == "regles" else ARTICLES[k])["h1"].replace("|", " "))}</a></li>' for k in cles) + "</ul></aside>"


def article(cle):
    """Un article du blog, ou la page des règles (cle = "regles")."""
    regles = cle == "regles"; a = REGLES if regles else ARTICLES[cle]; l = a["l"]; t = T[l]; plat = a["h1"].replace("|", " "); u = url(l, cle if regles else "article:" + cle); h = ""
    nav, ld = fil(l, (t["menu"]["regles"], u)) if regles else fil(l, (t["menu"]["blog"], url(l, "blog")), (plat, u))
    for bloc in a["corps"]:
        k, v = bloc[0], bloc[1]
        if k == "h2": assert len(v.split("|")[-1]) <= 20, (cle, v); h += h2(v)   # plus long, le cadre rose déborde sur téléphone
        elif k == "p": h += f"<p>{e(v)}</p>"
        elif k == "roles": h += table(l, v)
        elif k == "compo":   # une composition proposée : équilibrée selon la jauge de l'app, et au bon nombre de joueurs
            score = sum(POIDS[i] * n for i, n in bloc[2]); assert abs(score) <= 3 and sum(n for _, n in bloc[2]) == v, (cle, bloc, score); h += table(l, bloc[2])
        elif k == "faq": h += questions(v)
        elif k == "liste": h += '<ol class="astuces">' + "".join(f"<li><b>{e(x)}</b> {e(y)}</li>" for x, y in v) + "</ol>"
        elif k == "tableau": h += tableau(v, bloc[2])
        elif k == "ordre": h += ordre(l, v)
        elif k == "pas": h += f'<ol class="pas{" deux" if len(v) == 2 else ""}">' + "".join(f'<li>{ecran(i, l, alt=bloc[2][i])}<div class="dire"><b>{e(x)}</b><p>{e(y)}</p></div></li>' for i, x, y in v) + "</ol>"
        elif k == "image": h += photo(v, bloc[2])
        elif k == "images": h += '<div class="photos">' + "".join(photo(*x) for x in v) + "</div>"
        elif k == "bouton": h += f'<p><a class="bouton" href="{v}">{e(bloc[2])}</a></p>'
        elif k == "lire": h += lire(l, v)
        elif k == "tours": h += '<ol class="tours">' + "".join(f'<li><b>{e(x)}</b><span class="jetons" role="img" aria-label="{e(t["restent"].format(n=n))}">{"<i class=loup></i>" + "<i></i>" * (n - 1) + "<i class=mort></i>" * (5 - n)}</span><span>{e(y)}</span></li>' for x, n, y in v) + "</ol>"
        else: raise ValueError(k)
    jour = datetime.date.fromisoformat(a["date"]); lisible = f"{jour.day}{"er" if l == "fr" and jour.day == 1 else ""} {t['mois'][jour.month - 1]} {jour.year}"
    corps = (f'<section class="affiche-article{" tablee-smileys" if a.get("table") else ""}"><img class="decor" src="{image_article(a)}" width="{1200 if a.get("table") else 720}" height="{1200 if a.get("table") else 720}" alt="{e(a.get("table", ""))}" fetchpriority="high"><div class="bloc">{nav}<h1 style="--n:{len(a["h1"].split("|")[-1])}">{titre(a["h1"])}</h1><p class="chapo">{e(a["chapo"])}</p>' + ("" if regles else f'<p class="date"><time datetime="{a["date"]}">{lisible}</time></p>') + '</div></section>'
             f'<article class="papier">{onde(0)}<div class="bloc">{h}</div></article>' + voisins(l, a["voisins"], url(l, "roles"), t["roles"]["tous"]) + final(l))
    return corps, a["ttl"], a["desc"], {"@context": "https://schema.org", "@graph": [ld, {"@type": "Article", "headline": plat, "description": a["desc"], "datePublished": a["date"], "dateModified": a["date"], "inLanguage": l, "image": SITE + image_article(a), "mainEntityOfPage": SITE + u,
        "author": {"@type": "Organization", "name": "T&L Studio", "url": SITE + "/"}, "publisher": {"@type": "Organization", "name": "T&L Studio", "logo": SITE + "/assets/icon.png"}}]}


def blog(l):
    t = T[l]; b = BLOG[l]
    return (f'<section class="maquette"><div class="bloc"><h1>{e(b["h1"])}</h1><p>{e(b["intro"])}</p><div class="trois">' + "".join(f'<a href="{url(l, "article:" + c)}"><img{" class=smileys" if a.get("table") else ""} src="{image_article(a)}" width="720" height="720" alt=""><b>{e(a["h1"].replace("|", " "))}</b><span>{e(a["court"])}</span></a>' for c, a in ARTICLES.items() if a["l"] == l) + '</div></div></section>', f'{b["h1"]} | {t["app"]}', b["intro"])


def contenu(l, c):
    if c == "accueil": s = T[l]["seo"]; return accueil(l), s["titre"], s["desc"], donnees(l)
    if c.startswith("article:"): return article(c[8:])
    if c == "regles" and l == "fr": return article(c)
    if c == "blog" and l in BLOG: return blog(l)
    if c.startswith("role:") and (l, c[5:]) in FICHES: return fiche(l, next(r for r in ROLES if r["id"] == c[5:]))
    return maquette(l, c)


CLES = ["accueil", "regles", "roles", "blog"] + ["role:" + r["id"] for r in ROLES] + ["article:" + c for c in ARTICLES]
PAGES = [(l, c) for l in LANGUES for c in CLES if existe(l, c)]
DOSSIERS = ("regles", "roles", "blog", "en", "es")   # entièrement construits : on les efface avant d'écrire
FIXES = (("/nightclaw/halloween-2026/", "2026-10-06"),)
if __name__ == "__main__":
    for l in LANGUES: json.dump({k: SELECTION[l][k] for k in ("roles", "fenetres", "compris", "fermer", "badge")}, open(f"{RACINE}{A}/roles/fiches-{l}.json", "w"), ensure_ascii=False)   # lu par selection.js
    for d in DOSSIERS: shutil.rmtree(f"{RACINE}/{d}", ignore_errors=True)
    jour = datetime.date.today().isoformat(); n = 0; carte_site = ""
    for l, c in PAGES:
            h = page(l, c, *contenu(l, c))
            p = f"{RACINE}{url(l, c)}index.html"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(h); n += 1
            if c in FINIES: carte_site += f"<url><loc>{SITE}{url(l, c)}</loc><lastmod>{jour}</lastmod>" + "".join(f'<xhtml:link rel="alternate" hreflang="{h_}" href="{SITE}{url(x, c)}"/>' for h_, x in [(x, x) for x in LANGUES if existe(x, c)] + [("x-default", "fr")]) + "</url>\n"
    carte_site += "".join(f"<url><loc>{SITE}{u}</loc><lastmod>{j}</lastmod></url>\n" for u, j in FIXES)
    open(f"{RACINE}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + carte_site + "</urlset>\n")
    print(n, "pages")
