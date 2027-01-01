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
    ecrire(Image.open(f"{ICI}/../assets/nightclaw/halloween-2026/event-main-1920.webp").convert("RGB"), "img/halloween-dessin", 1440, 82)      # article « Halloween »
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
for r in (x["id"] for x in json.load(open(f"{ICI}/roles.json"))):   # dessin carré de Lolly pour l'entête de la fiche : le grand du Drive s'il est là, sinon celui de l'app (1536 px)
    g = f"{DRIVE}/roles/grand/{r}.png"
    if not os.path.exists(g): g = f"{APP}/assets/roles/{r}.webp"
    if r != "white_rabbit" or "grand/" in g:
        for w in (900, 1600): ecrire(ouvrir(g).convert("RGB"), f"roles/{r}-grand-{w}", w, 80)
ECRANS = {"sorciere": "witch_guerir-sam", "joueurs": "nombre-de-joueurs", "loups": "prankster_elf_partie_loups-ouvrez-les-yeux", "vote": "vote_villageois_20s_selfies",
              "carte": "white_rabbit_carte", "fin": "fin_village-gagne_lutin", "morts": "necromancer_temps-restant-20s"}
ECRANS_FR = {"lapin-montre": "white_rabbit_declencher-vote", "lapin-tir": "hunter_tirer-lolly", "lapin-fin": "fin_chasseur-gagne",
             "villageois-mort": "prankster_elf_partie_j1_mort-paul", "villageois-vote": "prankster_elf_partie_j1_vote", "villageois-bucher": "prankster_elf_partie_j1_david-loup", "loups-fin": "fin_loups-gagnent",
             "loups-ferment": "werewolf_fermez-les-yeux", "jour-leve": "jour-se-leve_reveillez-vous", "personne-mort": "jour_pas-de-mort", "voyante-ouvre": "seer_ouvre-les-yeux",
             "voyante-grille": "seer_grille-paul-selectionne", "voyante-loup": "seer_paul-est-loup-garou", "sorciere-ouvre": "witch_ouvre-les-yeux", "sorciere-sam": "witch_guerir-sam",
             "sorciere-poison": "witch_empoisonner", "sorciere-paul": "witch_grille-paul-selectionne", "chasseur-carte": "hunter_carte", "chasseur-mort": "jour_1-mort_chasseur",
             "chasseur-tir": "hunter_tirer-paul", "chasseur-balle": "hunter_1-mort-par-balle", "cupidon-ouvre": "cupid_ouvre-les-yeux", "cupidon-reveil": "cupid_amoureux-reveillez-vous",
             "cupidon-david": "cupid_les-amoureux_david-voit-lolly", "cupidon-fin": "fin_amoureux-gagnent", "voleur-carte": "thief-voyante_carte", "voleur-ouvre": "thief-voyante_ouvre-les-yeux",
             "voleur-choix": "thief-voyante_choix", "voleur-loup": "thief-voyante_devenu-loup", "protecteur-ouvre": "protector_ouvre-les-yeux", "protecteur-grille": "protector_grille",
             "protecteur-ferme": "protector_ferme-les-yeux", "enrage-ouvre": "rabid_wolf_ouvre-les-yeux", "enrage-david": "rabid_wolf_infecter_david", "enrage-reveil": "rabid_wolf_infectes-reveillez-vous",
             "enrage-infecte": "rabid_wolf_infecte_david", "chaperon-chasseur": "red_riding_hood_chasseur-ajoute", "inquisiteur-ouvre": "inquisitor_ouvre-les-yeux", "inquisiteur-etan": "inquisitor_designe_etan",
             "inquisiteur-cachot": "inquisitor_mise-au-cachot_etan", "inquisiteur-ame": "inquisitor_ame-sombre_etan", "blanc-ouvre": "white_wolf_ouvre-les-yeux", "blanc-etan": "white_wolf_devorer-etan",
             "blanc-morts": "jour_2-morts_loup-blanc", "village": "accueil", "village-halloween": "accueil_halloween_v1-7-8", "necro-carte": "necromancer_carte", "necro-ouvre": "necromancer_ouvrez-les-yeux", "necro-5": "necromancer_temps-restant-5s", "necro-ferme": "necromancer_fermez-les-yeux",
             "bouffon-vote": "vote_villageois_bucher_etan", "ancien-vote": "vote_villageois_bucher_etan-ancien",
             "ancien-bucher": "vote_mise-au-bucher_etan-ancien", "ancien-pouvoirs": "elder_pouvoirs-perdus_compris", "lutin-depose": "prankster_elf_deposer_etan-choisi", "lutin-exploser": "prankster_elf_nuit3_exploser",
             "lutin-boum": "prankster_elf_explosion_b", "lutin-morts": "prankster_elf_partie_j3_morts"}   # pages encore en français seulement
             "villager": "day_vote", "werewolf": "night_werewolf_intro_first", "seer": "night_seer_intro", "witch": "night_witch_intro",
             "hunter": "day_hunter_action", "cupid": "night_cupid_intro", "little_girl": "night_littlegirl_intro", "thief": "night_thief_intro",
             "protector": "night_protector_intro_first", "rabid_wolf": "night_rabid_wolf_intro", "inquisitor": "night_inquisitor_intro_monitor", "white_wolf": "night_white_wolf_intro_first",
             "necromancer": "night_necromancer_intro_first", "elder": "day_elder_powers_lost", "prankster_elf": "night_prankster_elf_intro_first"}

PAR_LANGUE = {("fr", "carte"): "cursed_jester_carte"}   # Lolly, 29 déc. 2026 ; le Bouffon Maudit n'a pas encore de capture EN ni ES

SOUS_TITRES = json.load(open(f"{ICI}/sous_titres.json"))   # par phrase : [seconde, mot], relevés par reconnaissance vocale sur les prises de l'app


def voix(d, n):
    """Une prise de l'app, ses barres et ses sous-titres. L'app n'a pas mesuré toutes ses prises (day_vote…) : son propre outil le fait alors sur la copie."""
    mp3 = f"{OUT}/voix/{n}.mp3"; b = d + ".envelope.json"; shutil.copy(d + ".mp3", mp3)
    if not os.path.exists(b): b = mp3[:-4] + ".envelope.json"; subprocess.run(["node", f"{APP}/scripts/generate-voice-envelope.mjs", mp3], check=True, stdout=subprocess.DEVNULL)
    barres = json.load(open(b))
    if b.startswith(OUT): os.remove(b)
    json.dump({**barres, "phrases": SOUS_TITRES[n]}, open(f"{OUT}/voix/{n}.json", "w"), ensure_ascii=False, separators=(",", ":"))


CADRE = 34   # épaisseur du cadre gris des captures de 1712 px


def capture(p):
    """Une capture, sans le cadre gris de téléphone que portent les anciennes (1712 px de large) : le site dessine déjà le sien."""
    i = ouvrir(p).convert("RGB"); return i.crop((CADRE, CADRE, i.width - CADRE, i.height - CADRE)) if i.width == 1712 else i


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
        if (l, k) != ("fr", "sorciere"): ecrire(capture(f"{DRIVE}/captures/{l}/{PAR_LANGUE.get((l, k), n)}.png"), f"ecrans/{k}-{l}", 560, 80)
    if l == "fr":
        for k in ("sorciere", "bouffon-carte", "bouffon-bucher", "bouffon-fin"): ecrire(ouvrir(f"{ICI}/sources/{k}-fr.webp").convert("RGB"), f"ecrans/{k}-fr", 560, 82)   # sorciere : donnée par Lolly (30 déc. 2026) ; bouffon : bouffon.py
    for b in ("app_store", "google_play"):
        i = ouvrir(f"{DRIVE}/ui/{l}/badge_{b}.png"); i = i.convert("RGBA"); i = i.crop(i.getchannel("A").point(lambda x: 255 * (x > 40)).getbbox())
        i = i.resize((round(i.width * 132 / i.height), 132), Image.LANCZOS); ecrire(i, f"img/{b}-{l}", 900, 90)
    for v in ("mora", "nyx"):
        voix(f"{APP}/assets/audio/game-master/{v}/{l}/night_village_sleep", f"{v}-{l}")


with ProcessPoolExecutor() as ex: list(ex.map(langue, ("fr", "en", "es")))
U = "U+0020-007E,U+00A0-00FF,U+0152-0153,U+0178,U+2013-2014,U+2018-201D,U+2022,U+2026,U+202F,U+20AC,U+2192,U+00D7"
selfies()
for f, n in (("B612-Regular", "b612"), ("B612-Bold", "b612-gras"), ("BowlbyOneSC-Regular", "bowlby-sc"), ("BowlbyOne-Regular", "bowlby")):
    subprocess.run(["pyftsubset", f"{APP}/assets/fonts/{f}.ttf", f"--unicodes={U}", "--flavor=woff2", "--layout-features=*", f"--output-file={OUT}/polices/{n}.woff2"], check=True)
