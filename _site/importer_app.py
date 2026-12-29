"""Noms, descriptions et ordre des rôles, tirés de l'app -> _site/roles.json"""
import json, os, re, unicodedata
APP = os.environ.get("NC_APP", os.path.join(os.path.dirname(__file__), "../../night-claw-app"))
BASE = ["werewolf", "villager", "seer", "witch", "hunter", "cupid", "little_girl", "thief"]
ALPHA = ["prankster_elf", "elder", "cursed_jester", "necromancer", "white_wolf", "inquisitor", "white_rabbit", "red_riding_hood", "rabid_wolf", "protector"]


def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


loc = {l: json.load(open(f"{APP}/src/locales/{l}.json"))["roles"] for l in ("fr", "en", "es")}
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
