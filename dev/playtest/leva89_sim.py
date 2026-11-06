"""Simulação jogada da leva 89 (achado dante_silbern T000150: chefe 2+ ranks abaixo vai em rodadas com menu) numa CÓPIA da
dante_silbern tirada do estado vivo do checkout principal (só leitura; o workspace real não é tocado):

A. O `scale` de Dante (espada imperial) contra um A sem ficha: o narrativo diz que fauna cai de passagem e chefe vai em
   rodadas (--chefe); com --chefe, a linha das rodadas.
B. Rodada 1: o GM cria a guardiã com monster.boss, o `attack` mostra o 🔁; a tática dela (o voo) a tira do golpe, que
   chega e deixa marca; menu. Rodada 2: o jogador escolhe o golpe que fecha; ela cai.

Rodar: python dev/playtest/leva89_sim.py   → transcript em dev/playtest/leva89/transcript.md
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

HERE = Path(__file__).resolve().parent / "leva89"
CID = "dante_silbern"
LIVE = Path(subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=REPO, capture_output=True,
                           text=True).stdout.strip()).parent
BOSS = {
    "id": "npc_manticora_sim", "kind": "npc", "status": "alive",
    "profile": {"name": "Mantícora guardiã do segundo andar", "race": None,
                "appearance": "Corpo de leão do tamanho de uma carroça, asas de couro, cauda de espinhos negros; juba suja de sangue velho",
                "personality": "Guardiã territorial, esperta: foge para o alto quando apanha", "voice": "Rugido rouco",
                "wants": "Defender o covil e a cria"},
    "monster": {"guild_rank": "A", "species": "manticora_labirinto", "attack": 13, "damage": "5d10+5", "boss": True,
                "stats_reason": "guardiã A do topo da faixa, já matou um grupo (simulação da leva 89)"},
    "stats": {"attributes": {"FOR": 20, "AGI": 16, "VIT": 20, "INT": 6, "CON": 12, "CAR": 6}, "hp": {"current": 280, "max": 280},
              "mana": {"current": 0, "max": 0}, "ac": 19, "physical_milestones": 0},
    "abilities": {"disciplines": {}, "sword": {"school": None, "rank": None}, "touki": None, "traits": [], "techniques": [],
                  "silent_casting": [], "languages": []},
    "inventory": {"carried": [], "equipped": {}}, "money": {"copper": 0}, "location": "loc_guilda_ars",
    "conditions": [], "injuries": [],
}
R1 = """A mantícora vem pelo chão da câmara, baixa, a cauda erguida atrás da juba. Dante não espera: a espada sai num arco curto, e o fio pega o flanco no instante em que as asas abrem.

O couro abre do ombro à costela. Sangue escuro respinga a pedra.

Ela não fica para o segundo corte. Um bater de asas, e o corpo de leão sobe para a abóbada, entre as estalactites, onde a luz da tocha mal chega. De lá vem o rugido rouco, e a cauda estala: três espinhos negros cravam no chão a um palmo das botas de Dante.

Lá no alto, atrás dela, uma coisa menor se mexe no ninho de ossos.

1. Saltar atrás dela até a abóbada e cortar a asa
2. Derrubar as estalactites com Terra e trazê-la ao chão
3. Esperar o próximo mergulho e cortar na descida
4. Mirar o ninho para forçá-la a descer
5. Chamar a atenção dela e afastá-la da saída
6. Outra ação (descreva)"""
R2 = """Dante pisa na rocha, e a abóbada responde: Terra corre pelas pedras do teto, e as estalactites em volta da mantícora se soltam juntas.

Ela despenca com elas. Uma asa bate contra a pedra, a outra não abre mais.

Ainda no ar, Dante já está embaixo. O corte sobe limpo, da garganta ao peito, e a mantícora chega ao chão morta, com a juba sobre os espinhos que ela mesma cravou.

No alto, no ninho de ossos, a coisa menor guincha e se encolhe.

1. Subir até o ninho e ver a cria
2. Revistar os restos do grupo que desceu antes
3. Cortar os espinhos e a cauda como prova para a guilda
4. Descansar um instante e checar a câmara
5. Voltar à escada e avisar Rolf e Frida
6. Outra ação (descreva)"""


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def main() -> None:
    root = sandbox("leva89")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    shutil.copytree(LIVE / "campaigns" / CID, root / "campaigns" / CID)
    (root / "boss.json").write_text(json.dumps(BOSS, ensure_ascii=False), encoding="utf-8")
    (root / "r1.txt").write_text(R1, encoding="utf-8")
    (root / "r2.txt").write_text(R2, encoding="utf-8")
    log = ["# Leva 89: chefe em rodadas (simulação numa cópia da dante_silbern)", ""]

    def run(title: str, *args: str, stdin: str | None = None) -> str:
        out = engine(root, *args, stdin=stdin)
        log.extend([f"## {title}", "", "```", f"$ engine {' '.join(args)}", *( [stdin.strip(), "---"] if stdin else []), out, "```", ""])
        return out

    run("A1. Escala contra um A sem ficha (fauna ou chefe?)", "scale", CID, "--actor", "pc_dante", "--rank-of", "espada",
        "--vs-rank", "A")
    run("A2. Mesmo alvo, guardião: --chefe", "scale", CID, "--actor", "pc_dante", "--rank-of", "espada", "--vs-rank", "A",
        "--chefe")
    t1 = json.loads(engine(root, "turn", "new", CID, "--input", "Enfrentar a guardiã do segundo andar", "--type",
                           "quest.dungeon", "--json"))["data"]["turn"]
    run("B1. Rodada 1: criar a guardiã", "turn", "add", CID, stdin="op create npc_manticora_sim --from boss.json --by world\nset scene.present "
        + ",".join(json.loads((root / f"campaigns/{CID}/scene.json").read_text(encoding="utf-8"))["present"] + ["npc_manticora_sim"]) + "\n")
    run("B2. Rodada 1: o golpe (attack; a ficha do Dante não tem espada no inventário, então desarmado)", "attack", CID, "--attacker", "pc_dante", "--target", "npc_manticora_sim", "--weapon",
        "desarmado", "--turn", t1)
    run("B3. Rodada 1: lote e narração", "turn", "add", CID, stdin=(
        "op inc npc_manticora_sim stats.hp.current -60 --reason 'escala: golpe imperial que chega e deixa marca; o voo a tira do resto' --by rules\n"
        "event combat 'Dante corta o flanco da mantícora guardiã; ela foge para a abóbada e crava espinhos perto dele' "
        "--importance 4 --actors pc_dante,npc_manticora_sim\n"
        "set time.advance_minutes 1\n"
        "set intent.summary 'Rodada 1 contra a guardiã do segundo andar'\n"
        "set resolution 'Escala: espada imperial contra A, chefe (monster.boss) = rodadas, sem dado (ranks.json#scale_resolution.boss_rounds). "
        "O golpe chega e abre o flanco; a tática dela (voo à abóbada, espinhos) a tira do resto.'\n"
        "set scene.situation 'A mantícora ferida está na abóbada, entre as estalactites, junto a um ninho com uma cria'\n"
        "set narrative --from r1.txt\n"
        "menu 'Saltar atrás dela até a abóbada e cortar a asa' 'Derrubar as estalactites com Terra e trazê-la ao chão' "
        "'Esperar o próximo mergulho e cortar na descida' 'Mirar o ninho para forçá-la a descer' 'Chamar a atenção dela e afastá-la da saída'\n"))
    run("B4. Rodada 1: apply", "apply", CID, t1)
    t2 = json.loads(engine(root, "turn", "new", CID, "--input", "Opção 2: derrubar as estalactites com Terra e trazê-la ao chão",
                           "--type", "quest.dungeon", "--json"))["data"]["turn"]
    run("C1. Rodada 2: o golpe que fecha", "attack", CID, "--attacker", "pc_dante", "--target", "npc_manticora_sim", "--weapon",
        "desarmado", "--turn", t2)
    run("C2. Rodada 2: lote, narração e apply", "turn", "add", CID, stdin=(
        "op set npc_manticora_sim stats.hp.current 0 --reason 'escala: o golpe que fecha, escolhido pelo jogador' --by rules\n"
        "op set npc_manticora_sim status dead --reason 'morta por Dante na rodada 2' --by rules\n"
        "event combat 'Dante derruba as estalactites com Terra e mata a mantícora guardiã na queda' --importance 6 "
        "--actors pc_dante,npc_manticora_sim\n"
        "set time.advance_minutes 1\n"
        "set intent.summary 'Rodada 2: a escolha do jogador fecha a luta'\n"
        "set resolution 'Escala: chefe em rodadas; o jogador escolheu o golpe que fecha (opção 2).'\n"
        "set scene.situation 'A guardiã está morta no chão da câmara; a cria guincha no ninho da abóbada'\n"
        "set narrative --from r2.txt\n"
        "menu 'Subir até o ninho e ver a cria' 'Revistar os restos do grupo que desceu antes' "
        "'Cortar os espinhos e a cauda como prova para a guilda' 'Descansar um instante e checar a câmara' 'Voltar à escada e avisar Rolf e Frida'\n"))
    run("C3. Rodada 2: apply", "apply", CID, t2)
    loc = {"id": "loc_taverna_sim", "name": "Taverna de Ars", "kind": "taverna", "parent": "loc_ars", "fauna_band": None}
    (root / "loc.json").write_text(json.dumps(loc, ensure_ascii=False), encoding="utf-8")
    (root / "r3.txt").write_text("Rolf aponta uma porta de tábuas com um javali pintado em cima.\n\n— Ali a cerveja é honesta.\n\n"
                                 "1. Entrar\n2. Seguir para a guilda\n3. Perguntar o nome da casa\n4. Pagar uma rodada a Rolf\n"
                                 "5. Olhar a rua\n6. Outra ação (descreva)", encoding="utf-8")
    t3 = json.loads(engine(root, "turn", "new", CID, "--input", "Procurar uma taverna perto da guilda", "--type", "social.talk",
                           "--json"))["data"]["turn"]
    run("D1. Local novo só com tipo + cidade (LOC_GENERIC_NAME)", "turn", "add", CID, stdin=(
        "op create loc_taverna_sim --from loc.json --by world\n"
        "set intent.summary 'Rolf mostra uma taverna perto da guilda'\nset time.advance_minutes 10\nset narrative --from r3.txt\n"
        "menu 'Entrar' 'Seguir para a guilda' 'Perguntar o nome da casa' 'Pagar uma rodada a Rolf' 'Olhar a rua'\n"))
    run("D2. O Mestre dá o nome próprio no mesmo lote: o aviso some", "turn", "add", CID,
        stdin="op set loc_taverna_sim name 'Taverna do Javali' --by world\n")
    run("D3. apply", "apply", CID, t3)
    HERE.mkdir(exist_ok=True)
    (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
