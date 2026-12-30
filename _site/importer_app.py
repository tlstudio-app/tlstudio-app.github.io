"""Noms, descriptions et ordre des rôles, tirés de l'app -> _site/roles.json"""
import json, os, re, unicodedata
APP = os.environ.get("NC_APP", os.path.join(os.path.dirname(__file__), "../../night-claw-app"))
BASE = ["werewolf", "villager", "seer", "witch", "hunter", "cupid", "little_girl", "thief"]
ALPHA = ["prankster_elf", "elder", "cursed_jester", "necromancer", "white_wolf", "inquisitor", "white_rabbit", "red_riding_hood", "rabid_wolf", "protector"]


def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


tout = {l: json.load(open(f"{APP}/src/locales/{l}.json")) for l in ("fr", "en", "es")}
loc = {l: tout[l]["roles"] for l in tout}
conf = {}


def walk(o):
    if isinstance(o, dict):
        if "camp" in o and "id" in o: conf[o["id"]] = o
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)


walk(json.load(open(f"{APP}/src/data/configs.json")))
out = []
for r in BASE + ALPHA:
    assert conf[r]["premium"] == (r in ALPHA), r
    out.append({"id": r, "alpha": r in ALPHA, "camp": conf[r]["camp"],
                **{l: {"nom": loc[l][r]["label"], "slug": slug(loc[l][r]["label"]), "court": loc[l][r]["shortDescription"], "carte": loc[l][r]["revealDescription"]} for l in loc}})
json.dump(out, open(os.path.join(os.path.dirname(__file__), "roles.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "rôles")

# Écran « Sélection des rôles » : fiches complètes, fenêtres et carte « Proposer un rôle », dans l'ordre de l'app -> _site/selection.json
SECONDES = re.search(r"necromancer: \{.*?countdownSeconds: (\d+)", open(f"{APP}/src/constants/appConfig.ts").read(), re.S)[1]
grille = [r["id"] for r in json.load(open(f"{APP}/src/data/configs.json"))["game"]["roles"]["list"] if r["id"] in BASE + ALPHA]
grille.sort(key=lambda i: i != "werewolf")
ecran = {}
for l, t in tout.items():
    g = t["gameConfig"]; modale = lambda n: [g["modal" + n]["title"], g["modal" + n]["message"]]
    ecran[l] = {"roles": [{"id": i, "nom": loc[l][i]["label"], "dit": loc[l][i]["description"].replace("{{necromancerSeconds}}", SECONDES), "merci": loc[l][i].get("credit", ""), "alpha": i in ALPHA} for i in grille],
                "fenetres": {"thief": modale("Thief"), "bloque": modale("HunterLockedMultiple"),
                             **{f"{r}_{k}": modale(n + s) for r, n in (("red_riding_hood", "RedRidingHood"), ("white_rabbit", "WhiteRabbit")) for k, s in (("ajoute", "HunterAdded"), ("plein", "NoRoom"), ("bloque", "HunterLocked"))}},
                "compris": t["common"]["understood"], "fermer": t["common"]["close"], "badge": g["alphaPackBadge"], "voir": g["roleGrid"]["info"], "supprimer": g["roleGrid"]["removeZone"], "proposer": g["proposeRole"]}
assert "{{" not in json.dumps([x["roles"] for x in ecran.values()])
json.dump(ecran, open(os.path.join(os.path.dirname(__file__), "selection.json"), "w"), ensure_ascii=False, indent=1)
