"""Ajoute à l'aperçu les premières versions de l'accueil (A et B) à côté de l'actuelle (C), pour comparer.  python3 _site/avant.py <dossier de l'aperçu>
Elles sont reconstruites depuis l'historique git ; seuls les fichiers qui ont changé depuis sont copiés, dans avant/."""
import filecmp, glob, os, re, shutil, subprocess, sys, tempfile
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SORTIE = os.path.abspath(sys.argv[1]); COMMIT = "b37c57a"
with tempfile.TemporaryDirectory() as t:
    os.makedirs(f"{t}/site"); subprocess.run(f"git -C '{RACINE}' archive {COMMIT} | tar x -C '{t}/site'", shell=True, check=True)
    subprocess.run([sys.executable, f"{t}/site/_site/apercu.py", f"{t}/a"], check=True)
    fichiers = [os.path.relpath(f, f"{t}/a") for f in glob.glob(f"{t}/a/assets/**/*.*", recursive=True)]
    # les voix ont seulement gagné des sous-titres : on garde les nouvelles
    propres = {f for f in fichiers if "/voix/" not in f and not (os.path.exists(f"{SORTIE}/{f}") and filecmp.cmp(f"{t}/a/{f}", f"{SORTIE}/{f}", False))}
    shutil.rmtree(f"{SORTIE}/avant", ignore_errors=True); shutil.copytree(f"{t}/a/pages", f"{SORTIE}/avant/pages")
    for f in propres: os.makedirs(os.path.dirname(f"{SORTIE}/avant/{f}"), exist_ok=True); shutil.copy(f"{t}/a/{f}", f"{SORTIE}/avant/{f}")
    for p in glob.glob(f"{SORTIE}/avant/pages/*.json"):
        h = open(p).read(); open(p, "w").write(re.sub(r"\.\./(assets/[\w./-]+)", lambda m: m[0] if m[1] in propres else "../" + m[0], h))
    for p in glob.glob(f"{SORTIE}/avant/assets/site/*.css"):
        h = open(p).read(); open(p, "w").write(h.replace("url(polices/", "url(../../../assets/site/polices/"))
    # C, la direction choisie, ouvre l'accueil actuel : l'ancien C prêtait à confusion
    barre = open(f"{t}/a/index.html").read()
    for a, b in (('"pages/page.html#"+nom', '(nom.slice(0,2)==="c-"?"../pages/page.html#"+nom.slice(2):"pages/page.html#"+nom)'), (" : La nuit, étape par étape", " : la version actuelle")):
        assert a in barre, a; barre = barre.replace(a, b)
    open(f"{SORTIE}/avant/index.html", "w").write(barre.replace("url(assets/", "url(../assets/").replace("</style>", ".barre{justify-content:center}.note,.vue,.barre details{display:none!important}</style>", 1))
p = f"{SORTIE}/index.html"; h = open(p).read(); open(p, "w").write(h.replace('id="avant" hidden', 'id="avant"'))
print(len(propres), "fichiers propres aux anciennes versions")
