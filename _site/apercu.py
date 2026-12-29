"""Fabrique l'aperçu navigable à partir des pages construites.  python3 _site/apercu.py <dossier> [plan.html]
Aucune page n'est réécrite ici : on les relit, on rend les adresses relatives et on pose une barre au-dessus.
Le plan des pages reste hors de ce dépôt public : on donne son chemin en second argument."""
import hashlib, json, os, re, shutil, sys
from datetime import datetime
from zoneinfo import ZoneInfo
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); sys.path.insert(0, ICI)
from construire import LANGUES, PAGES, url
SORTIE = os.path.abspath(sys.argv[1]); PLAN = sys.argv[2] if len(sys.argv) > 2 else None
if os.path.exists(SORTIE) and os.listdir(SORTIE) and not os.path.exists(f"{SORTIE}/pages"): sys.exit("Ce dossier contient autre chose qu'un aperçu.")
shutil.rmtree(SORTIE, ignore_errors=True); os.makedirs(f"{SORTIE}/pages")

nom = lambda l, c: f"{l}-{c.replace(':', '-')}"
ADRESSES = {url(l, c): nom(l, c) for l, c in PAGES}
SITE = "https://tlstudio.app"

# Ce que le vrai navigateur fait tout seul, et que l'aperçu doit simuler
SIMULE = '''<script>(function(){/* aperçu seulement : montrer les mouvements même si l'ordinateur demande de les réduire ; le vrai site respecte ce réglage */var mm=window.matchMedia.bind(window);window.reduit=mm("(prefers-reduced-motion: reduce)").matches;window.matchMedia=function(q){return /reduced-motion/.test(q)?mm(/reduce\\)/.test(q)?"not all":"all"):mm(q)};var n=/nav=(\\w\\w)/.exec(location.hash);if(n){Object.defineProperty(navigator,"languages",{get:function(){return [n[1]]}})}
document.addEventListener("click",function(x){var a=x.target.closest&&x.target.closest("a[data-page]");if(!a||a.getAttribute("href").indexOf(".html")<0)return;x.preventDefault();parent.postMessage({page:a.getAttribute("href").replace(".html","")},"*")})})()</script>'''


def transformer(h):
    def lien(m):
        u = m[1]
        if u in ADRESSES: return f'href="{ADRESSES[u]}.html" data-page'
        if u.startswith("/assets/"): return f'href="..{u}"'
        if u.startswith("/"): u = SITE + u
        return f'href="{u}" target="_blank" rel="noopener"' if u.startswith("http") else m[0]
    tete, corps = h.split("</head>")
    tete = re.sub(r'<link rel="(canonical|alternate|icon|apple-touch-icon)"[^>]*>|<script type="application/ld\+json">.*?</script>', "", tete)
    tete = tete.replace('interne=document.referrer.indexOf(location.origin+"/")===0', 'interne=location.hash.indexOf("entree")<0').replace('location.replace("/"+c+"/")', 'parent.postMessage({page:c+"-accueil",retour:1},"*")')
    h = re.sub(r'href="([^"]*)"', lien, tete + SIMULE + "</head>" + corps).replace(' rel="noopener" rel="noopener"', ' rel="noopener"')
    # Le numéro de version suit le contenu : sinon le navigateur de Lolly garde l'ancien CSS ou l'ancien JS
    h = re.sub(r'/(assets/[\w./-]+\.(?:css|js))\?v=\w+', lambda m: f"/{m[1]}?v={hashlib.md5(open(f'{RACINE}/{m[1]}', 'rb').read()).hexdigest()[:8]}", h)
    return re.sub(r'(["\s])/assets/', r"\1../assets/", h)


# Un fichier par langue, que page.html ouvre à la demande : peu de fichiers à renvoyer à chaque retour
utiles = set()
for l in LANGUES:
    lot = {}
    for c in [c for x, c in PAGES if x == l]:
        h = transformer(open(f"{RACINE}{url(l, c)}index.html").read())
        utiles |= set(re.findall(r"\.\./(assets/[\w./-]+\.\w+)", h)) | {x + s for x in re.findall(r'data-voix="\.\./([^"]+)"', h) for s in (".mp3", ".json")}
        lot[nom(l, c)] = h
    json.dump(lot, open(f"{SORTIE}/pages/{l}.json", "w"), ensure_ascii=False)
open(f"{SORTIE}/pages/page.html", "w").write('''<!doctype html><meta charset="utf-8"><title>Page</title><script>
var n=location.hash.slice(1).split("&")[0];fetch(n.slice(0,2)+".json"+location.search,{cache:"no-cache"}).then(function(r){return r.json()}).then(function(p){document.open();document.write(p[n]);document.close()})
</script>''')
utiles |= {f"assets/site/{u}" for c in ("commun", "accueil") for u in re.findall(r"url\((img/[\w./-]+)\)", open(f"{RACINE}/assets/site/{c}.css").read())}
utiles |= {f"assets/site/polices/{f}" for f in os.listdir(f"{RACINE}/assets/site/polices")}
for u in sorted(utiles):
    os.makedirs(os.path.dirname(f"{SORTIE}/{u}"), exist_ok=True); shutil.copy(f"{RACINE}/{u}", f"{SORTIE}/{u}")
    if u.endswith(".css"):  # même chose que SIMULE pour les règles CSS : l'aperçu montre tous les mouvements
        c = open(f"{SORTIE}/{u}").read().replace("(prefers-reduced-motion:reduce)", "not all").replace("(prefers-reduced-motion:no-preference)", "all"); open(f"{SORTIE}/{u}", "w").write(c)
if PLAN: open(f"{SORTIE}/pages/plan.html", "w").write(open(PLAN).read())
# Toute la chaîne porte l'empreinte du contenu (page.html, puis le .json, puis CSS et JS) : rien d'ancien ne reste affiché. L'heure est écrite dans la barre pour que Lolly dise ce qu'elle voit.
empreinte = hashlib.md5(b"".join(open(f"{SORTIE}/pages/{f}", "rb").read() for f in sorted(os.listdir(f"{SORTIE}/pages")))).hexdigest()[:8]
barre = open(f"{ICI}/apercu.html").read().replace("EMPREINTE", empreinte).replace("VERSION_APERCU", datetime.now(ZoneInfo("Europe/Paris")).strftime("%H h %M"))
open(f"{SORTIE}/index.html", "w").write(barre if PLAN else re.sub(r"<button[^>]*id=\"plan\".*?</button>", "", barre))
n = sum(len(f) for _, _, f in os.walk(SORTIE)); print(n, "fichiers", "(trop : 256 au maximum par envoi)" if n > 256 else "")
