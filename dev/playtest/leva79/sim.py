"""Leva 79 (recado nº 21 do Designer): 3 adultas novas numa cópia da dante com o dado do corpo forçado em NÃO.
Mostra a linha 💗 que o Mestre recebe e grava o build que o Mestre escreve a partir dela."""
import json, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from driver import REPO, sandbox, character  # noqa: E402

root = sandbox("leva79", base=sys.argv[1] if len(sys.argv) > 1 else None)
shutil.copytree(REPO / "campaigns" / "dante_silbern", root / "campaigns" / "dante_silbern")
sys.path.insert(0, str(root))
from engine import dice as dice_mod  # noqa: E402
from engine import turns as turns_mod  # noqa: E402
from engine.apply import apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

C = "dante_silbern"
loc = json.loads((root / "campaigns" / C / "scene.json").read_text(encoding="utf-8"))["location"]
# o build que o Mestre escreve depois de ler a linha 💗 de cada uma (três corpos diferentes, nenhum no extremo)
women = [("npc_sim_greta", "race_humano", "alta e larga de ombros, seios grandes e pesados sob o avental, quadris fortes de quem carrega balde"),
         ("npc_sim_lys", "race_elfo", "esguia e longa, seios pequenos e firmes, braços finos de arqueira"),
         ("npc_sim_bruna", "race_bestial", "baixa e compacta, busto cheio e médio, coxas grossas de corredora, cauda curta e listrada")]
old = dice_mod.default_rng
dice_mod.default_rng = lambda sides: 60  # 60 em 1d100: NÃO na humana (30%) e na elfa e na bestial (50%)
out = []
try:
    for cid, race, build in women:
        tid, _ = turns_mod.new_turn(Campaign.open(C), "", "creation.npc")
        sheet = character(cid, race=race, birth=(420, "verao", 3), location=loc)
        sheet["profile"].update(name=cid.split("_")[-1].capitalize(), sex="f", appearance="trinta anos, gente da cidade")
        res = turns_mod.add_pieces(Campaign.open(C), [["op", "create", cid, json.dumps(sheet)]])
        line = "\n".join(res["desire"])
        turns_mod.add_pieces(Campaign.open(C), [["op", "set", cid, "profile.build", build]])
        ok = apply_turn(Campaign.open(C), tid)["ok"]
        match = json.loads((root / "campaigns" / C / "entities/characters" / f"{cid}.json").read_text(encoding="utf-8"))["profile"]["desire_match"]
        out.append(f"### {cid} ({race}) · {tid} apply {'✅' if ok else '❌'} · desire_match: {match}\n\n```\n{line}\n```\n\n"
                   f"Build escrito pelo Mestre a partir da linha: {build}\n")
finally:
    dice_mod.default_rng = old
print("\n".join(out))
