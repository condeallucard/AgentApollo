"""Monta uma mesa descartável por creation.setup; não usa campanha do autor."""
from pathlib import Path
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
from support import SandboxCase, PC, START_DAY, setup_fields
from engine.newcamp import new_campaign
from engine.campaign import Campaign


class Setup(SandboxCase):
    with_campaign = False
    strict_rolls = review_wants = review_bonds = roll_temperament = True


def main():
    dest = ROOT / ".tmp-mestre-piloto"
    if dest.exists():
        raise SystemExit("A mesa já existe; não sobrescrever o episódio.")
    case = Setup()
    case.setUp()
    try:
        new_campaign("piloto_mestre", pc=PC, title="A estrada e o celeiro", pool_lines=100)
        c = Campaign.open("piloto_mestre")
        fields = setup_fields()
        fields["player_input"] = "Sessão zero do piloto: Ana chega à Vila do Vau."
        people = {
            PC: ("Ana", "aventureira", "curiosa e prática", "frases curtas e perguntas diretas"),
            "npc_bruno": ("Bruno", "ferreiro", "cuidadoso com a vila e com o próprio dinheiro", "grave e pausada; fala do trabalho"),
            "npc_carla": ("Carla", "patrulheira", "leal à vila, orgulhosa do ofício, não promete o que não pode cumprir", "seca, concreta, sem bajulação"),
            "npc_davi": ("Davi", "mercador", "reservado sobre os próprios negócios", "mansa, com perguntas antes de responder"),
        }
        for op in fields["state_changes"]:
            rel, value = op.get("file", ""), op.get("value")
            if rel == "world/locations/loc_vila.json":
                value["name"] = "Vila do Vau"
            if rel.startswith("entities/characters/") and isinstance(value, dict):
                name, job, personality, voice = people[value["id"]]
                prof = value["profile"]
                prof.update(name=name, occupation=job, personality=personality, voice=voice,
                            appearance="Cabelo castanho preso, olhos cinzentos, queixo quadrado.",
                            marks=["queixo quadrado", "braços longos e ombros estreitos"],
                            outfit="Túnica de linho cru, calças de lã castanha e botas de couro.",
                            topics=["o trabalho antes da feira", "a estrada de Ars"],
                            stance={"admira": "quem cumpre a palavra", "nao_suporta": "quem promete segurança sem conhecer o perigo"})
                for key in ("guard_line", "fetish", "desire_line"):
                    prof.pop(key, None)
        fields["state_changes"].append({"by": "world", "op": "create", "file": "agent_state/npc_carla.json", "value": {
            "npc": "npc_carla", "goals": [{"id": "G1", "text": "Cumprir a patrulha do vau ao amanhecer e proteger a feira.", "priority": 3, "status": "active"}],
            "plan": None, "intentions": ["conferir os guardas para a patrulha"], "mood": "concentrada",
            "next_initiative": {"day": START_DAY + 1, "at": "manhã"}, "reflections": [], "last_decision": None,
        }})
        fields["menu"] = {"options": ["Perguntar a Bruno pelo serviço do celeiro", "Conversar com Carla sobre a estrada", "Consultar o quadro de trabalhos"], "free": "4. Outra ação (descreva)"}
        fields["scene"].update(situation="Bruno abre a forja; Carla confere a patrulha junto ao poço. A feira é em dois dias.")
        fields["narrative"] = "O ferro bate na bigorna junto à praça. Bruno, de vinte anos e 1,64 m, abre a forja; Carla, de vinte anos e 1,80 m, confere a patrulha ao lado do poço."
        case.play(c, **fields)
        # Só a cópia do fixture, nunca o workspace das mesas reais.
        shutil.copytree(case.root, dest)
        print(json.dumps({"sandbox": str(dest), "campaign": "piloto_mestre", "start_day": START_DAY}, ensure_ascii=False))
    finally:
        case.tearDown()
        case.doCleanups()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
