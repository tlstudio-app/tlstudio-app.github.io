"""Fabrique l'aperçu navigable à partir des pages construites.  python3 _site/apercu.py <dossier> [plan.html]
Aucune page n'est réécrite ici : on relit _directions/, on rend les adresses relatives et on pose une barre au-dessus.
Le plan des pages reste hors de ce dépôt public : on donne son chemin en second argument."""
import json, os, re, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); sys.path.insert(0, ICI)
from construire import CLES, LANGUES, url
SORTIE = os.path.abspath(sys.argv[1]); PLAN = sys.argv[2] if len(sys.argv) > 2 else None
if os.path.exists(SORTIE) and os.listdir(SORTIE) and not os.path.exists(f"{SORTIE}/pages"): sys.exit("Ce dossier contient autre chose qu'un aperçu.")
shutil.rmtree(SORTIE, ignore_errors=True); os.makedirs(f"{SORTIE}/pages")

nom = lambda l, c: f"{l}-{c.replace(':', '-')}"
ADRESSES = {url(l, c): nom(l, c) for l in LANGUES for c in CLES}
SITE = "https://tlstudio.app"

# Ce que le vrai navigateur fait tout seul, et que l'aperçu doit simuler
SIMULE = '''<script>(function(){var n=/nav=(\\w\\w)/.exec(location.hash);if(n){Object.defineProperty(navigator,"languages",{get:function(){return [n[1]]}})}
document.addEventListener("click",function(x){var a=x.target.closest&&x.target.closest("a[data-page],.tirage a");if(!a||a.getAttribute("href").indexOf(".html")<0)return;x.preventDefault();parent.postMessage({page:a.getAttribute("href").replace(".html","").slice(2)},"*")})})()</script>'''


def transformer(h, d):
    def lien(m):
        u = m[1]
        if u in ADRESSES: return f'href="{d}-{ADRESSES[u]}.html" data-page'
        if u.startswith("/assets/"): return f'href="..{u}"'
        if u.startswith("/"): u = SITE + u
        return f'href="{u}" target="_blank" rel="noopener"' if u.startswith("http") else m[0]
    tete, corps = h.split("</head>")
    tete = re.sub(r'<link rel="(canonical|alternate|icon|apple-touch-icon)"[^>]*>|<script type="application/ld\+json">.*?</script>', "", tete)
    tete = tete.replace('interne=document.referrer.indexOf(location.origin+"/")===0', 'interne=location.hash.indexOf("entree")<0').replace('location.replace("/"+c+"/")', 'parent.postMessage({page:c+"-accueil",retour:1},"*")')
    jeu = lambda m: m[1] + json.dumps([[*r[:3], f"{d}-{ADRESSES[r[3]]}.html"] for r in json.loads(m[2])], ensure_ascii=False) + m[3]
    corps = re.sub(r'(<script type="application/json" class="jeu">)(.*?)(</script>)', jeu, corps, flags=re.S)
    h = re.sub(r'href="([^"]*)"', lien, tete + SIMULE + "</head>" + corps).replace(' rel="noopener" rel="noopener"', ' rel="noopener"')
    return re.sub(r'(["\s])/assets/', r"\1../assets/", h)


# Un fichier par direction et par langue, que page.html ouvre à la demande : peu de fichiers à renvoyer à chaque retour
utiles = set()
for d in "abc":
    for l in LANGUES:
        lot = {}
        for c in CLES:
            h = transformer(open(f"{RACINE}/_directions/{d}{url(l, c)}index.html").read(), d)
            utiles |= set(re.findall(r"\.\./(assets/[\w./-]+\.\w+)", h)) | {x + s for x in re.findall(r'data-voix="\.\./([^"]+)"', h) for s in (".mp3", ".json")}
            lot[f"{d}-{nom(l, c)}"] = h
        json.dump(lot, open(f"{SORTIE}/pages/{d}-{l}.json", "w"), ensure_ascii=False)
open(f"{SORTIE}/pages/page.html", "w").write('''<!doctype html><meta charset="utf-8"><title>Page</title><script>
var n=location.hash.slice(1).split("&")[0];fetch(n.slice(0,4)+".json").then(function(r){return r.json()}).then(function(p){document.open();document.write(p[n]);document.close()})
</script>''')
utiles |= {f"assets/site/polices/{f}" for f in os.listdir(f"{RACINE}/assets/site/polices")}
for u in sorted(utiles):
    os.makedirs(os.path.dirname(f"{SORTIE}/{u}"), exist_ok=True); shutil.copy(f"{RACINE}/{u}", f"{SORTIE}/{u}")
if PLAN: open(f"{SORTIE}/pages/plan.html", "w").write(open(PLAN).read())
barre = open(f"{ICI}/apercu.html").read()
open(f"{SORTIE}/index.html", "w").write(barre if PLAN else re.sub(r"<button[^>]*id=\"plan\".*?</button>", "", barre))
n = sum(len(f) for _, _, f in os.walk(SORTIE)); print(n, "fichiers", "(trop : 256 au maximum par envoi)" if n > 256 else "")
