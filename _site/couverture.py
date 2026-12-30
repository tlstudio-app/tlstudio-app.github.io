"""Couverture d'un article : des smileys autour de la table (idée de Lolly, 30 déc. 2026) -> assets/site/img/<nom>.webp, fond transparent.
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
TABLES = {   # dans l'ordre autour de la table, en partant du haut : (personnage, expression)
    "cinq": [("witch", "neutre"), ("villager", "accuse"), ("seer", "neutre"), ("wolf", "neutre"), ("villager", "gene")],
    "cinq-bande": [("bande_lolly", "neutre"), ("bande_david", "accuse"), ("bande_etan", "neutre"), ("bande_sam", "mefiance"), ("bande_momo", "gene")]}


def table(joueurs):
    im = Image.new("RGBA", (N, N)); cx, cy, rx, ry = 800, 850, 560, 500
    lune = Image.open("work/drive/marketing/decor/lune.png").convert("RGBA").resize((1420, 1420), Image.LANCZOS); im.alpha_composite(lune, (90, 90))
    ombre = Image.new("RGBA", (N, N)); ImageDraw.Draw(ombre).ellipse([cx - rx + 60, cy - ry + 100, cx + rx - 60, cy + ry], fill=(0, 0, 0, 150)); im.alpha_composite(ombre.filter(ImageFilter.GaussianBlur(28)))
    d2 = Image.new("RGBA", (2 * N, 2 * N)); ImageDraw.Draw(d2).ellipse([2 * (cx - rx + 60), 2 * (cy - ry + 60), 2 * (cx + rx - 60), 2 * (cy + ry - 60)], fill=(24, 8, 14, 255), outline=(70, 40, 50, 255), width=18)
    im.alpha_composite(d2.resize((N, N), Image.LANCZOS))
    phone(im, Image.new("RGBA", (430, 932), (58, 14, 30)), cx, cy, 200)
    pc(rounded(Image.open(f"{ICI}/../assets/icon.png").convert("RGBA").resize((132, 132), Image.LANCZOS), 29), im, cx, cy)
    places = [(cy + ry * math.sin(math.radians(-90 + 360 / len(joueurs) * i)), cx + rx * math.cos(math.radians(-90 + 360 / len(joueurs) * i)), *j) for i, j in enumerate(joueurs)]
    for y, x, qui, humeur in sorted(places): persos2.put(im, qui, humeur, x, y, 262)
    return im


table(TABLES[sys.argv[1]]).resize((1200, 1200), Image.LANCZOS).save(SORTIE, quality=84, method=6)
