"""Images, polices et voix du site -> assets/site/ (sources : app + Drive déjà rapatrié par night-claw-marketing/scripts/drive_get.py)"""
import io, json, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageCms
ICI = os.path.dirname(os.path.abspath(__file__))
APP = os.environ.get("NC_APP", f"{ICI}/../../night-claw-app")
DRIVE = os.environ.get("NC_DRIVE", f"{ICI}/../../night-claw-marketing/work/drive/marketing")
OUT = f"{ICI}/../assets/site"
Image.MAX_IMAGE_PIXELS = None


def ouvrir(p):
    i = Image.open(p); icc = i.info.get("icc_profile"); a = "A" in i.getbands() or "transparency" in i.info
    i = i.convert("RGBA" if a else "RGB")
    if icc:
        src = ImageCms.ImageCmsProfile(io.BytesIO(icc)); dst = ImageCms.createProfile("sRGB")
        rgb = ImageCms.profileToProfile(i.convert("RGB"), src, dst)
        if a: rgb.putalpha(i.getchannel("A"))
        i = rgb
    return i


def ecrire(i, nom, w, q=80):
    if i.width > w: i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
    i.info.clear(); i.save(f"{OUT}/{nom}.webp", quality=q, method=6); return i.size


if "--tout" not in sys.argv and os.path.exists(f"{OUT}/img/partage.jpg"): print("décors déjà faits (--tout pour les refaire)")
else:
    ecrire(ouvrir(f"{DRIVE}/decor/night_claw_paysage.png").convert("RGB"), "img/nuit-1920", 1920, 78)      # bas de page
    ecrire(ouvrir(f"{APP}/assets/backgrounds/player_night.webp").convert("RGB"), "img/ecran-nuit", 780, 76)      # fond de l'écran « Sélection des rôles »
    ecrire(ouvrir(f"{APP}/assets/backgrounds/night.webp").convert("RGB"), "img/ecran-fiche", 780, 76)      # fond de la fiche d'un rôle dans cet écran
    ecrire(ouvrir(f"{APP}/assets/backgrounds/new_role.webp").convert("RGB"), "img/nouveau-role", 240, 82)      # carte « Un rôle te ferait plaisir ? »
    shutil.copy(f"{APP}/assets/backgrounds/blood.svg", f"{OUT}/img/sang.svg")      # taches derrière les cartes
    for n in ("lune", "soleil"):
        i = ouvrir(f"{DRIVE}/decor/{n}.png"); ecrire(i.crop(i.getbbox()), f"img/{n}", 900)
    for w in (1200, 1920): ecrire(ouvrir(f"{DRIVE}/roles/plein-ecran/necromancer_paysage.png").convert("RGB"), f"img/morts-{w}", w, 80)      # « Même mort, on joue encore »
    v = ouvrir(f"{DRIVE}/decor/village.png"); ecrire(v.crop(v.getbbox()), "img/village", 1600)
    # Mora et Nyx : cadrage de la carte « Qui mène la partie ? » de l'app (narratorVoices.ts, cardCrop : largeur, gauche, haut, sur une carte de 289 x 408)
    for n, p, w, x, y in (("mora", "backgrounds/onboarding_story0", 320, 15, 180), ("nyx", "avatars/nyx_portrait", 447, 84, 185)):
        i = ouvrir(f"{APP}/assets/{p}.webp").convert("RGB"); k = i.width / w
        ecrire(i.crop([round(z * k) for z in (x, y, x + 289, y + 408)]), f"img/{n}", 867, 80)
    for a in ("aurelie", "anthony"): ecrire(ouvrir(f"{APP}/assets/avatars/team_{a}.webp"), f"img/{a}", 256, 88)
    for r in json.load(open(f"{ICI}/roles.json")):
        i = ouvrir(f"{APP}/assets/roles/card/{r['id']}.webp").convert("RGB")
        ecrire(i, f"roles/{r['id']}", 720, 78); ecrire(i, f"roles/{r['id']}-360", 360, 78)
d = ouvrir(f"{ICI}/sources/entete-deux-loups.webp").convert("RGB"); d = d.crop((0, 0, d.width, 1000))   # entête, image donnée par Lolly (2000 px)
# L'entête en 5 calques, donnés par Lolly (30 déc. 2026) : chacun défile à sa vitesse
for n in ("ciel", "lune", "loups", "taches", "village"):
    c = ouvrir(f"{ICI}/sources/entete-{n}.webp").crop((0, 0, 2000, 1000))
    for w in (1200, 2000): ecrire(c, f"img/entete-{n}-{w}", w, 82)
d.crop((0, 0, 2000, 1050)).resize((1200, 630), Image.LANCZOS).save(f"{OUT}/img/partage.jpg", quality=84)
# QR code des ordinateurs : notre lien /nightclaw/, qui envoie vers le store du téléphone (`pip install segno`)
import segno
segno.make("https://tlstudio.app/nightclaw/?utm_source=site&utm_medium=qr", error="m", micro=False).save(f"{OUT}/img/qr-app.svg", border=0, dark="#1c2d37", light=None, xmldecl=False, svgclass=None, lineclass=None, omitsize=True)
for r in ("white_rabbit",):   # grand dessin carré de Lolly (Drive), pour l'entête de la fiche
    g = f"{DRIVE}/roles/grand/{r}.png"
    if os.path.exists(g):
        for w in (900, 1600): ecrire(ouvrir(g).convert("RGB"), f"roles/{r}-grand-{w}", w, 80)
ECRANS = {"sorciere": "witch_guerir-sam", "joueurs": "nombre-de-joueurs", "loups": "prankster_elf_partie_loups-ouvrez-les-yeux", "vote": "vote_villageois_20s_selfies",
              "carte": "white_rabbit_carte", "fin": "fin_village-gagne_lutin", "morts": "necromancer_temps-restant-20s"}
ECRANS_FR = {"lapin-montre": "white_rabbit_declencher-vote", "lapin-tir": "hunter_tirer-lolly", "lapin-fin": "fin_chasseur-gagne"}   # pages encore en français seulement
VOIX_FR = {"lapin": "night_white_rabbit_intro_first"}

PAR_LANGUE = {("fr", "carte"): "cursed_jester_carte"}   # Lolly, 29 déc. 2026 ; le Bouffon Maudit n'a pas encore de capture EN ni ES

SOUS_TITRES = json.load(open(f"{ICI}/sous_titres.json"))   # par phrase : [seconde, mot], relevés par reconnaissance vocale sur les prises de l'app


def selfies():
    """Les joueurs autour du téléphone (accueil) : leurs selfies, pris sur les captures de l'app (1206 px de large)."""
    CHASSEUR, VOTE = "hunter_tirer-lolly", "vote_villageois_20s_selfies"
    for n, c, x, y in (("david", CHASSEUR, 73, 292), ("etan", CHASSEUR, 442, 735), ("nono", CHASSEUR, 812, 735), ("paul", CHASSEUR, 73, 1179), ("sam", CHASSEUR, 442, 1179),
                       ("lolly", VOTE, 812, 622), ("nathalie", VOTE, 73, 1066)):
        ecrire(ouvrir(f"{DRIVE}/captures/fr/{c}.png").convert("RGB").crop((x + 6, y + 6, x + 315, y + 315)), f"img/joueur-{n}", 220, 82)
    ecrire(ouvrir(f"{DRIVE}/captures/fr/{VOTE}.png").convert("RGB").crop((448, 630, 670, 852)), "img/joueur-ndja", 220, 82)   # cadrée sans l'étoile du Chef du village


def langue(l):
    ecrire(ouvrir(f"{ICI}/sources/devorer-{l}.webp").convert("RGB"), f"ecrans/devorer-{l}", 560, 82)   # captures données par Lolly (30 déc. 2026)
    for k, n in {**ECRANS, **(ECRANS_FR if l == "fr" else {})}.items():
        if (l, k) != ("fr", "sorciere"): ecrire(ouvrir(f"{DRIVE}/captures/{l}/{PAR_LANGUE.get((l, k), n)}.png").convert("RGB"), f"ecrans/{k}-{l}", 560, 80)
    if l == "fr": ecrire(ouvrir(f"{ICI}/sources/sorciere-fr.webp").convert("RGB"), "ecrans/sorciere-fr", 560, 82)   # donnée par Lolly (30 déc. 2026)
    for b in ("app_store", "google_play"):
        i = ouvrir(f"{DRIVE}/ui/{l}/badge_{b}.png"); i = i.convert("RGBA"); i = i.crop(i.getchannel("A").point(lambda x: 255 * (x > 40)).getbbox())
        i = i.resize((round(i.width * 132 / i.height), 132), Image.LANCZOS); ecrire(i, f"img/{b}-{l}", 900, 90)
    for v in ("mora", "nyx"):
        for suite, prise in (("", "night_village_sleep"), *((f"-{k}", p) for k, p in (VOIX_FR if l == "fr" else {}).items())):
            d = f"{APP}/assets/audio/game-master/{v}/{l}/{prise}"; n = f"{v}{suite}-{l}"
            shutil.copy(d + ".mp3", f"{OUT}/voix/{n}.mp3"); json.dump({**json.load(open(d + ".envelope.json")), "phrases": SOUS_TITRES[n]}, open(f"{OUT}/voix/{n}.json", "w"), ensure_ascii=False, separators=(",", ":"))


with ProcessPoolExecutor() as ex: list(ex.map(langue, ("fr", "en", "es")))
U = "U+0020-007E,U+00A0-00FF,U+0152-0153,U+0178,U+2013-2014,U+2018-201D,U+2022,U+2026,U+202F,U+20AC,U+2192,U+00D7"
selfies()
for f, n in (("B612-Regular", "b612"), ("B612-Bold", "b612-gras"), ("BowlbyOneSC-Regular", "bowlby-sc"), ("BowlbyOne-Regular", "bowlby")):
    subprocess.run(["pyftsubset", f"{APP}/assets/fonts/{f}.ttf", f"--unicodes={U}", "--flavor=woff2", "--layout-features=*", f"--output-file={OUT}/polices/{n}.woff2"], check=True)
