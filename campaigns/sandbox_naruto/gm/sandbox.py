"""Mesa-sandbox do Naruto pelo caminho do jogo (Demiurgus, prova final do goal). Uso: python sandbox.py <worktree> <raiz>.

Cria a raiz (cópia do worktree sem campanhas), abre sandbox_naruto no universo naruto e aplica os turnos pelo apply
real; para no primeiro turno recusado e mostra os erros.
"""
import json
import os
import shutil
import sys
from pathlib import Path

WT, ROOT = Path(sys.argv[1]), Path(sys.argv[2])
if not ROOT.exists():
    shutil.copytree(WT, ROOT, ignore=shutil.ignore_patterns(".git", "campaigns", "__pycache__", "source"))
    shutil.copytree(WT / "campaigns" / "_template", ROOT / "campaigns" / "_template")
    shutil.copytree(WT / "universes" / "naruto" / "source", ROOT / "universes" / "naruto" / "source")
os.environ["RPG_ROOT"] = str(ROOT)
sys.path.insert(0, str(WT))
from engine import turns as T  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402
from engine.newcamp import new_campaign  # noqa: E402

CID, PC = "sandbox_naruto", "pc_shin"
if not (ROOT / "campaigns" / CID).exists():
    new_campaign(CID, universe="naruto", preset=None, pc=PC)


def turn(fields: dict, label: str) -> bool:
    c = Campaign.open(CID)
    tid, _ = T.new_turn(c, fields.pop("player_input"), "")
    rel = f"turns/{tid}.json"
    t = c.load_copy(rel)
    for k, v in fields.items():
        t[k] = v
    c.write_now(rel, t)
    try:
        res = apply_turn(Campaign.open(CID), tid)
        print(f"✅ {label} {tid}", [w["code"] for w in res.get("warnings", [])][:12])
        return True
    except ValidationFailed as e:
        print(f"❌ {label} {tid}")
        for x in e.report.errors[:15]:
            print("   ", x["code"], x["message"][:220])
        T.discard_turn(Campaign.open(CID), tid)
        return False


exec(Path(__file__).with_name("sandbox_turns.py").read_text(encoding="utf-8"))
