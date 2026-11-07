"""Replay do POWER_NAME_UNSAID na dante: o poder de cada cast de herança inferido pela forma (o cast de antes não o
gravava), o gesto do OOC do recado nº 34 aplicado à ficha em memória.
Uso: python3 -X utf8 dev/playtest/leva103/replay103.py campaigns/dante_silbern (da raiz do worktree)."""
import glob, json, sys
sys.path.insert(0, ".")
from engine.campaign import Campaign
from engine import magic
GESTO = {"Sankt Bogen": "grita o nome; cai calmo ao lado da flecha", "Kirchenlied: Sankt Zwinger": "diz 'Kirchenlied…' e o nome; braços abertos",
         "Sankt Altar": "uma mão só; fecha os dedos como quem agarra", "Heilig Pfeil": "um dedo aponta; sem arco",
         "Auswählen": "diz só o nome", "Blut Vene Anhaben": "não recua; defende e agarra na mesma batida"}
def infer(forma):
    f = forma.lower()
    for k, n in (("schatten", "Schatten"), ("sombra", "Schatten"), ("pilares", "Qual Kreis"), ("arco de luz", "Sankt Bogen"), ("degraus de luz", "Solidificação")):
        if k in f: return n
    return None
import copy
from pathlib import Path
CAMP = Path(sys.argv[1])
c = Campaign(CAMP)
orig = c.character
def patched(cid):
    ch = copy.deepcopy(orig(cid))
    for p in ((ch or {}).get("abilities") or {}).get("heritage") or []:
        if p.get("name") in GESTO and isinstance(p.get("assinatura"), dict):
            p["assinatura"]["gesto"] = GESTO[p["name"]]
    return ch
c.character = patched
tot = ref = 0
for f in sorted(glob.glob(str(CAMP / "turns/T*.json"))):
    t = json.load(open(f, encoding="utf-8"))
    for rec in t.get("casts") or []:
        if rec.get("discipline") != "heranca": continue
        rec = dict(rec, heritage_power=infer(rec.get("forma") or ""))
        tot += 1
        why = magic.power_name_unsaid(c, rec, t.get("narrative") or "")
        ref += bool(why)
        print(Path(f).stem, rec["heritage_power"], rec.get("chant"), "→", "POWER_NAME_UNSAID: " + why if why else "passa")
print(f"dante: {tot} casts de herança, {ref} recusas")
