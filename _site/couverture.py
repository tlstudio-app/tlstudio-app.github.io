"""Couvertures des articles et des règles : des smileys autour de la table (idée de Lolly, 30 déc. 2026) -> assets/site/img/<nom>.webp, fond transparent.
Les personnages viennent du moteur des vidéos (night-claw-marketing, brand book section 8), jamais redessinés ici.
    python3 _site/couverture.py cinq            (un second argument écrit l'image ailleurs, pour un essai)"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); MOTEUR = os.path.abspath(f"{ICI}/../../night-claw-marketing"); sys.path.insert(0, MOTEUR)
from PIL import Image, ImageDraw, ImageFilter
SORTIE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else f"{ICI}/../assets/site/img/{sys.argv[1]}.webp"
os.chdir(MOTEUR)
from engine import bande2d, persos2
from engine.draw import pc, phone, rounded

N = 1600
B = "bande_"   # la bande : des joueurs. Sinon, les personnages des rôles.
TABLES = {   # centre, taille des smileys, puis dans l'ordre autour de la table, en partant du haut : (personnage, expression)
    "cinq": ("telephone", 262, [("witch", "neutre"), ("villager", "accuse"), ("seer", "neutre"), ("wolf", "neutre"), ("villager", "gene")]),
    "regles": ("telephone", 214, [("seer", "endormi"), ("wolf", "neutre"), ("villager", "endormi"), ("hunter", "endormi"), ("witch", "endormi"), ("wolf", "neutre"), ("villager", "endormi"), ("cupid", "endormi")]),
    "sans-mj": ("voix", 236, [(B + "lolly", "neutre"), (B + "david", "malice"), (B + "etan", "neutre"), (B + "sam", "mefiance"), (B + "margot", "joie"), (B + "jo", "neutre")]),
    "sans-cartes": ("feu", 236, [(B + "capucine", "neutre"), (B + "etan", "joie"), (B + "momo", "gene"), (B + "lolly", "neutre"), (B + "david", "mefiance"), (B + "margot", "neutre")]),
    "compos": ("telephone", 206, [("necromancer", "neutre"), ("villager", "gene"), ("wolf", "neutre"), ("white_rabbit", "neutre"), ("hunter", "accuse"), ("red_riding_hood", "neutre"), ("wolf", "malice"), ("villager", "neutre")]),
    "reperer": ("telephone", 236, [("villager", "mefiance"), ("villager", "accuse"), ("villager", "mefiance"), ("wolf", "gene"), ("villager", "accuse"), ("villager", "mefiance")]),
    "sans-voyante": ("telephone", 206, [("necromancer", "neutre"), ("villager", "reflexion"), ("wolf", "neutre"), ("little_girl", "neutre"), ("villager", "gene"), ("wolf", "malice"), ("protector", "neutre"), ("inquisitor", "neutre")]),
    "mentir": ("telephone", 220, [("wolf", "malice"), ("villager", "accuse"), ("villager", "gene"), ("wolf", "neutre"), ("villager", "mefiance"), ("villager", "accuse"), ("villager", "reflexion")]),
    "debutants": ("telephone", 236, [(B + "jo", "reflexion"), (B + "capucine", "joie"), (B + "momo", "espoir"), (B + "etan", "reflexion"), (B + "margot", "neutre"), (B + "sam", "joie")]),
    "famille": ("voix", 236, [(B + "mamie", "malice"), (B + "david", "neutre"), (B + "mimi", "malice"), (B + "lou", "espoir"), (B + "lolly", "mefiance"), (B + "etan", "joie")]),
    "mort": ("telephone", 220, [("necromancer", "neutre"), ("villager", "mort"), ("villager", "endormi"), ("wolf", "endormi"), ("seer", "mort"), ("villager", "endormi"), ("villager", "mort")]),
    "grande-table": ("telephone", 164, [(B + "lolly", "neutre"), ("wolf", "neutre"), (B + "david", "accuse"), ("cupid", "neutre"), (B + "mimi", "joie"), ("villager", "gene"), (B + "etan", "mefiance"), ("seer", "neutre"), (B + "jo", "malice"), ("hunter", "neutre"), (B + "momo", "joie"), ("wolf", "malice"), (B + "margot", "reflexion"), ("witch", "neutre")]),
    "soiree": ("voix", 220, [(B + "margot", "joie"), (B + "sam", "malice"), (B + "lolly", "joie"), (B + "momo", "triomphe"), (B + "jo", "neutre"), (B + "david", "joie"), (B + "capucine", "malice")]),
    "halloween": ("telephone", 220, [("necromancer", "neutre"), (B + "david", "mefiance"), ("wolf", "neutre"), (B + "capucine", "joie"), (B + "momo", "gene"), ("villager", "mort"), (B + "lolly", "malice")]),
    "mafia": ("telephone", 206, [("seer", "neutre"), ("wolf", "regard_d"), ("villager", "neutre"), ("hunter", "accuse"), ("villager", "mefiance"), ("protector", "neutre"), ("wolf", "regard_g"), ("villager", "gene")])}


def feu(im, cx, cy):
    """Le feu de camp de la vidéo « Julien au camping », tel quel."""
    v = f"{MOTEUR}/videos/2026_11_16_camping-feu-de-bois"; sys.path.insert(0, v); import importlib.util as u
    m = u.spec_from_file_location("camping", v + "/scenes.py"); mod = u.module_from_spec(m); m.loader.exec_module(mod); mod.fire(im, .35, cx, cy + 120, 1.25)


def table(centre, taille, joueurs):
    im = Image.new("RGBA", (N, N)); cx, cy, rx, ry = 800, 850, 560, 500
    lune = Image.open("work/drive/marketing/decor/lune.png").convert("RGBA").resize((1420, 1420), Image.LANCZOS); im.alpha_composite(lune, (90, 90))
    ombre = Image.new("RGBA", (N, N)); ImageDraw.Draw(ombre).ellipse([cx - rx + 60, cy - ry + 100, cx + rx - 60, cy + ry], fill=(0, 0, 0, 150)); im.alpha_composite(ombre.filter(ImageFilter.GaussianBlur(28)))
    d2 = Image.new("RGBA", (2 * N, 2 * N)); ImageDraw.Draw(d2).ellipse([2 * (cx - rx + 60), 2 * (cy - ry + 60), 2 * (cx + rx - 60), 2 * (cy + ry - 60)], fill=(24, 8, 14, 255), outline=(70, 40, 50, 255), width=18)
    im.alpha_composite(d2.resize((N, N), Image.LANCZOS))
    if centre == "feu": feu(im, cx, cy)
    else:
        if centre == "voix":   # le téléphone parle : ondes vertes, la couleur du son (brand book)
            o = Image.new("RGBA", (2 * N, 2 * N)); dd = ImageDraw.Draw(o)
            for k, a in ((250, 210), (310, 120)): dd.ellipse([2 * (cx - k), 2 * (cy - k), 2 * (cx + k), 2 * (cy + k)], outline=(63, 254, 182, a), width=14)
            im.alpha_composite(o.resize((N, N), Image.LANCZOS))
        phone(im, Image.new("RGBA", (430, 932), (58, 14, 30)), cx, cy, 200)
        pc(rounded(Image.open(f"{ICI}/../assets/icon.png").convert("RGBA").resize((132, 132), Image.LANCZOS), 29), im, cx, cy)
    places = [(cy + ry * math.sin(math.radians(-90 + 360 / len(joueurs) * i)), cx + rx * math.cos(math.radians(-90 + 360 / len(joueurs) * i)), *j) for i, j in enumerate(joueurs)]
    for y, x, qui, humeur in sorted(places): persos2.put(im, qui, humeur, x, y, taille)
    return im


def halloween(im):
    """Le décor d'Halloween de l'app : toile, chauves-souris, citrouilles allumées."""
    for f, w, x, y in (("cobweb", 620, 60, 40), ("bat_1", 190, 1240, 150), ("bat_3", 130, 1400, 330), ("pumpkin_1_glow", 420, 0, 1120), ("pumpkin_1", 214, 103, 1223), ("pumpkin_3_glow", 370, 1230, 1120), ("pumpkin_3", 166, 1332, 1222)):
        a = Image.open(f"{ICI}/../../night-claw-app/assets/backgrounds/halloween/{f}.webp").convert("RGBA"); im.alpha_composite(a.resize((w, round(a.height * w / a.width)), Image.LANCZOS), (x, y))
    return im


def naissance():
    """Le Lapin Blanc : le croquis d'Aurélie (rush du 18 nov. 2026), et par-dessus sa carte terminée."""
    im = Image.new("RGBA", (N, N)); lune = Image.open("work/drive/marketing/decor/lune.png").convert("RGBA").resize((1420, 1420), Image.LANCZOS); im.alpha_composite(lune, (90, 90))
    for f, w, x, y, r in ((f"{ICI}/../assets/site/img/croquis-lapin.webp", 860, 560, 640, -6), (f"{ICI}/../assets/site/roles/white_rabbit.webp", 760, 1060, 1010, 6)):
        a = Image.open(f).convert("RGBA"); c = min(a.size); a = a.crop(((a.width - c) // 2, 0, (a.width + c) // 2, c)).resize((w, w), Image.LANCZOS)
        k = Image.new("RGBA", (w + 44, w + 44)); ImageDraw.Draw(k).rounded_rectangle([0, 0, w + 43, w + 43], 60, fill=(255, 246, 231, 255)); a = rounded(a, 44); k.alpha_composite(a, (22, 22))
        k = k.rotate(r, resample=Image.BICUBIC, expand=True); o = Image.new("RGBA", (N, N)); s = Image.new("RGBA", k.size, (0, 0, 0, 255)); s.putalpha(k.split()[3].point(lambda v: int(v * .5)))
        o.alpha_composite(s, (max(0, x - k.width // 2), max(0, y - k.height // 2 + 24))); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(22))); im.alpha_composite(k, (max(0, x - k.width // 2), max(0, y - k.height // 2)))
    return im


(naissance() if sys.argv[1] == "naissance" else (halloween if sys.argv[1] == "halloween" else lambda i: i)(table(*TABLES[sys.argv[1]]))).resize((1200, 1200), Image.LANCZOS).save(SORTIE, quality=84, method=6)
