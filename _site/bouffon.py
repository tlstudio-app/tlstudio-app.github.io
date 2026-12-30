"""Écrans du Bouffon Maudit avec de vraies personnes (Lolly, 30 déc. 2026 : « des vrais gens et pas de la 3D »). Sa partie n'a été capturée qu'avec la bande en 3D :
on y remet, au même endroit et sans rien redessiner, les photos d'autres captures de l'app. Etan est le Bouffon du début à la fin. À remplacer par de vraies captures dès que la partie est rejouée
avec les vrais selfies. Usage : python3 _site/bouffon.py <werewolf_carte.png où l'on lit « Etan tu es », Drive, 27 déc. 2026>"""
import os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)); D = f"{ICI}/../../night-claw-marketing/work/drive/marketing/captures/fr/"
CREME = np.array([255, 246, 231])
lire = lambda p: np.asarray(Image.open(p).convert("RGB")).astype(float)
def garder(a, n): Image.fromarray(a.clip(0, 255).round().astype(np.uint8)).save(f"{ICI}/sources/bouffon-{n}-fr.webp", quality=95, method=6)


def photo(a, x, y):
    """La photo dont (x, y) est un point : tout ce que son cadre crème entoure."""
    libre = (np.abs(a - CREME).max(2) > 60).astype(np.uint8); _, lab = cv2.connectedComponents(libre, connectivity=4)
    m = np.zeros_like(libre); z = lab == lab[y, x]; m[z] = 1; assert 5000 < z.sum() < 40000, (x, y, z.sum())
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); return cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0


def boite(z): y, x = np.nonzero(z); return x.min(), y.min()


def voile(clair, voilee, z, dx, dy):
    """Le bas de l'écran s'efface dans le rouge : pour chaque ligne, ce que l'app fait des couleurs (gain et ajout), mesuré sur une même photo vue nette et voilée."""
    g = {}
    for y in np.unique(np.nonzero(z)[0]):
        x = np.nonzero(z[y])[0]; n, v = clair[y + dy, x + dx], voilee[y, x]
        if len(x) < 40: continue
        ok = v.min(1) < 150   # sans les lettres de la date, écrites par-dessus
        if ok.sum() > 30: g[y] = [np.polyfit(n[ok, c], v[ok, c], 1) for c in range(3)]
    return g


if __name__ == "__main__":
    # 1. « Etan tu es » au-dessus de sa carte
    carte, etan = lire(D + "cursed_jester_carte.png"), lire(sys.argv[1]); carte[585:665, 380:830] = etan[585:665, 380:830]; garder(carte, "carte")
    # 2. Le bûcher : la carte du Bouffon à la place de celle de l'Ancien
    momo, bucher = lire(D + "vote_mise-au-bucher_momo.png"), lire(D + "vote_mise-au-bucher_etan-ancien.png"); m = np.zeros(momo.shape[:2], np.uint8)
    m = np.asarray(ImageDraw.Draw(q := Image.new("L", m.shape[::-1])).rounded_rectangle([508, 1200, 1061, 1753], 80, fill=1) or q); garder(np.where(m[..., None] > 0, momo, bucher), "bucher")
    # 3. La fin : le gagnant, puis les sept autres
    fin, vill, amour, chas = (lire(D + f"fin_{n}.png") for n in ("bouffon-gagne", "villageois-gagnent_lutin", "amoureux-gagnent", "chasseur-gagne")); r = fin.copy()
    def poser(z, src, dx, dy): yy, xx = np.nonzero(z); r[yy, xx] = src[yy + dy, xx + dx]
    def decaler(z, dx, dy): return np.roll(np.roll(z, dy, 0), dx, 1)
    for x in (240, 400, 560, 712, 900): poser(decaler(photo(vill, x, 1331), 0, 409), vill, 0, -409)
    place = decaler(photo(chas, 603, 1190), 0, 108); ici = photo(amour, 750, 1890); (a, b), (c, d) = boite(place), boite(ici); dx, dy = c - a, d - b; print("Etan :", dx, dy)
    # Etan : sa photo est déjà un peu voilée dans cette capture ; Nathalie, sa voisine, donne la mesure pour retrouver sa couleur
    ref = photo(amour, 590, 1890); vn = photo(vill, 900, 1331); (e, f), (g_, h) = boite(ref), boite(vn); g = voile(vill, amour, ref, g_ - e, h - f); net = amour.copy()
    for y, k in g.items():
        for c_ in range(3): net[y, :, c_] = (amour[y, :, c_] - k[c_][1]) / max(k[c_][0], .3)
    poser(place, net, dx, dy)
    # La rangée du bas, déjà à demi effacée, et la date : Paul reste, Lolly prend la place d'Etan
    r[2005:2240] = vill[2005:2240]
    seule = photo(vill, 603, 1709); g1, g2 = decaler(seule, -78, 409), decaler(seule, 78, 409)   # Lolly, seule sur sa ligne : mêmes cadres, 78 px à gauche et à droite
    gauche = g1 & ~(cv2.dilate(g2.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0)
    (a, b), (c, d) = boite(g2), boite(photo(chas, 900, 1600)); g = voile(chas, vill, g2, c - a, d - b)   # Paul, net chez le Chasseur, voilé ici
    for y in np.unique(np.nonzero(gauche)[0]):
        k = g.get(y, g[min(g, key=lambda q: abs(q - y))]); k = np.array(k); x = np.nonzero(gauche[y])[0]; v = vill[y, x]
        lettre = np.clip((v.min(1, keepdims=True) - 110) / 110, 0, 1); r[y, x] = (vill[y - 409, x + 78] * k[:, 0] + k[:, 1]) * (1 - lettre) + v * lettre
    garder(r, "fin")
