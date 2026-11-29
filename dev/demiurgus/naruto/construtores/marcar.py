"""Marca peças da triagem (python marcar.py <json {id: texto | {estado, ...}}>), no formato da triagem.json."""
import json
import sys
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "triagem.json"
d = json.loads(PATH.read_text(encoding="utf-8"))
P = {x["id"]: x for x in d["pecas"]}
spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
for pid, val in spec.items():
    if pid == "_pendencias":
        d["pendencias_do_goal"] = val
        continue
    if isinstance(val, dict):
        for k, v in val.items():
            P[pid][k] = v
    else:
        P[pid]["estado"] = "feito"
        P[pid]["feito"] = val
PATH.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print("marcadas", len(spec))
