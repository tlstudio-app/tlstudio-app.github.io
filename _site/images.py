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
    p = ouvrir(f"{DRIVE}/decor/night_claw_paysage.png").convert("RGB"); W, H = p.size
    for w in (1280, 1920, 2560): ecrire(p, f"img/nuit-{w}", w, 78)
    m = p.crop((int(W * .47), 0, W, int(H * .92)))            # cadrage téléphone : le loup et la lune
    for w in (640, 1080): ecrire(m, f"img/nuit-mobile-{w}", w, 78)
    og = p.crop((0, int(H * .04), W, int(H * .04) + int(W * 630 / 1200))).resize((1200, 630), Image.LANCZOS); og.save(f"{OUT}/img/partage.jpg", quality=84)
    for n in ("lune", "soleil"):
        i = ouvrir(f"{DRIVE}/decor/{n}.png"); ecrire(i.crop(i.getbbox()), f"img/{n}", 560)
    v = ouvrir(f"{DRIVE}/decor/village.png"); ecrire(v.crop(v.getbbox()), "img/village", 1600)
    j = ouvrir(f"{DRIVE}/decor/jour.png"); J = j.width
    ecrire(j, "img/jour", 1600, 76)
    ecrire(ouvrir(f"{APP}/assets/backgrounds/verso.webp"), "img/verso", 440)
    ecrire(ouvrir(f"{APP}/assets/avatars/nyx_portrait.webp"), "img/nyx", 720, 78)
    i = ouvrir(f"{DRIVE}/roles/plein-ecran/mora.png"); ecrire(i.crop((0, 0, i.width, int(i.width * 1.33))), "img/mora", 720, 78)
    for a in ("aurelie", "anthony"): ecrire(ouvrir(f"{APP}/assets/avatars/team_{a}.webp"), f"img/{a}", 256, 88)
    for r in json.load(open(f"{ICI}/roles.json")):
        i = ouvrir(f"{APP}/assets/roles/card/{r['id']}.webp").convert("RGB")
        ecrire(i, f"roles/{r['id']}", 720, 78); ecrire(i, f"roles/{r['id']}-360", 360, 78)
d = ouvrir(f"{ICI}/sources/entete-deux-loups.webp").convert("RGB"); d = d.crop((0, 0, d.width, 1000))   # entête C, image donnée par Lolly (2000 px)
for w in (1200, 2000): ecrire(d, f"img/entete-{w}", w, 82)
ECRANS = {"joueurs": "nombre-de-joueurs", "loups": "prankster_elf_partie_loups-ouvrez-les-yeux", "devorer": "white_wolf_devorer-etan", "vote": "vote_villageois_20s_selfies",
              "carte": "white_rabbit_carte", "fin": "fin_village-gagne_lutin", "roles": "store_selection-roles"}


def langue(l):
    for k, n in ECRANS.items(): ecrire(ouvrir(f"{DRIVE}/captures/{l}/{n}.png").convert("RGB"), f"ecrans/{k}-{l}", 560, 80)
    for b in ("app_store", "google_play"):
        i = ouvrir(f"{DRIVE}/ui/{l}/badge_{b}.png"); i = i.convert("RGBA"); i = i.crop(i.getchannel("A").point(lambda x: 255 * (x > 40)).getbbox())
        i = i.resize((round(i.width * 132 / i.height), 132), Image.LANCZOS); ecrire(i, f"img/{b}-{l}", 900, 90)
    for v in ("mora", "nyx"):
        d = f"{APP}/assets/audio/game-master/{v}/{l}/onboarding_story0"
        shutil.copy(d + ".mp3", f"{OUT}/voix/{v}-{l}.mp3"); shutil.copy(d + ".envelope.json", f"{OUT}/voix/{v}-{l}.json")


with ProcessPoolExecutor() as ex: list(ex.map(langue, ("fr", "en", "es")))
U = "U+0020-007E,U+00A0-00FF,U+0152-0153,U+0178,U+2013-2014,U+2018-201D,U+2022,U+2026,U+202F,U+20AC,U+2192,U+00D7"
for f, n in (("B612-Regular", "b612"), ("B612-Bold", "b612-gras"), ("BowlbyOneSC-Regular", "bowlby-sc"), ("BowlbyOne-Regular", "bowlby")):
    subprocess.run(["pyftsubset", f"{APP}/assets/fonts/{f}.ttf", f"--unicodes={U}", "--flavor=woff2", "--layout-features=*", f"--output-file={OUT}/polices/{n}.woff2"], check=True)
