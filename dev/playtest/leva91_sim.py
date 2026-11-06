"""Simulação jogada da leva 91 (recado nº 26 do Designer: o mundo anda sem o PC empurrar) numa CÓPIA da dante_silbern
tirada do estado vivo do checkout principal (só leitura; o workspace real não é tocado):

M. O OOC: o quarto do Dante (private_to [pc_dante]) e um quarto para Gerard e Pernida na casa da Berta; seeks no G3 dos dois.
A. 15 turnos de jogo no dia 19: o turn new seguinte traz o 🚪 com o corte e o que vence (os relógios da realeza, o cartão A).
B. Gerard e Pernida voltam do labirinto: a iniciativa em cena traz o objetivo de cada um, e o G3 da Pernida, a busca.
C. O Dante sobe ao quarto; o Gerard entra atrás sem motivo (SCENE_PRIVATE) e depois bate, pelo G1 (sem aviso).
   O quarto de casal: um quarto de hóspedes com private_to [pc_dante, npc_vera_casa] (só na cópia): ela entra sem aviso.
D. Um salto de 7 dias: o tick lista FAME_DRAW em Ars (como Quincy), com os rumores R0003–R0005; o GM rola o oráculo e,
   com SIM, o 1d6 de quem vem.

Rodar: python dev/playtest/leva91_sim.py   → transcript em dev/playtest/leva91/transcript.md
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import sandbox  # noqa: E402

HERE = Path(__file__).resolve().parent / "leva91"
CID = "dante_silbern"
LIVE = Path(subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=Path(__file__).resolve().parent,
                           capture_output=True, text=True).stdout.strip()).parent
WHY = "recado nº 26 do Designer (autor 2026-11-06): quarto privado e busca dos companheiros"
MENU = "menu 'Mexer a panela' 'Provar o caldo' 'Pôr a mesa' 'Abrir o vinho' 'Esperar o grupo na porta'\n"


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


ROWS = {1: ("voluntário ou aprendiz", "R0004", "Quer aprender a lutar com os Quincy: soube que Gerard dobrou Rolf em duas trocas"),
        2: ("contratante", "R0005", "Quer contratar o rei dos Quincy para o quarto andar do labirinto oeste"),
        3: ("desesperado que pede ajuda", "R0003", "Quer chuva para o campo do pai, seco desde o inverno"),
        4: ("rival curioso ou desafiante", "R0004", "Quer medir a própria espada contra quem dobrou o Rei do Norte"),
        5: ("pretendente ou proposta de casa", "R0003", "Quer conhecer o homem que faz chover com uma palavra"),
        6: ("mercador ou oportunista", "R0005", "Quer comprar o que sobrou da mantícora antes da guilda")}


def visitor(root: Path, run, new, rolled: str) -> None:
    """Com SIM: a pessoa nasce com ficha mínima, sabe o rumor que ouviu (via R…) e decide por si (fame.draw.rule).
    A linha de cada resultado cabe num rumor de Ars (ROWS): quem vem pelo duelo não vem pela cura."""
    n = int(re.findall(r"\d+", rolled.split("=")[-1])[0])
    row, rid, want = ROWS[n]
    rumor = next(r for r in json.loads((root / f"campaigns/{CID}/world/rumors.json").read_text(encoding="utf-8"))["rumors"] if r["id"] == rid)
    sheet = json.loads((root / f"campaigns/{CID}/entities/characters/npc_hans.json").read_text(encoding="utf-8"))
    sheet.update({"id": "npc_lena", "location": "loc_casa_berta_ars", "faction_ids": []})
    sheet["profile"].update({"name": "Lena", "sex": "f", "birth": {"year": 426, "season": "verao", "day": 3},
                             "appearance": "24 anos, alta e magra, cabelo castanho preso num lenço, botas de estrada gastas, mãos de quem trabalha",
                             "build": "Alta e magra, ombros estreitos e mãos calejadas.", "wants": want, "wound": "Nenhuma que diga em voz alta",
                             "personality": "Direta e teimosa", "voice": "Fala pouco e olha nos olhos",
                             "background": f"Veio pelo que ouviu em Ars ({rid})", "topics": [want], "unique": "Aperta o lenço quando espera resposta"})
    (root / "lena.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
    state = {"npc": "npc_lena", "goals": [{"id": "G1", "text": want, "priority": 4, "status": "active"}], "plan": None,
             "intentions": [f"Bater à porta dos Quincy na casa da Berta ({row})"], "mood": "decidida", "next_initiative": None,
             "last_decision": None, "reflections": []}
    (root / "lena_state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    (root / "n.txt").write_text("Alguém bate à porta da casa da Berta. Uma mulher de lenço na cabeça pergunta pelo rei dos Quincy.\n\n"
                                "Ela espera na soleira, a mão no nó do lenço.", encoding="utf-8")
    (root / "k.txt").write_text(rumor["statement"].replace("'", "’"), encoding="utf-8")
    tv = new("Alguém bate à porta da casa da Berta", "social.talk")
    why = f"fame.draw: {row} (1d6 = {n}), ouviu {rid}"
    run(f"E1. Lena nasce com ficha mínima e sabe o {rid}; chega à porta ({row})", "turn", "add", CID, stdin=(
        f"op create npc_lena --from lena.json --reason '{why}' --by world\n"
        f"op create agent_state/npc_lena --from lena_state.json --reason '{why}' --by world\n"
        f"know npc_lena '{rumor['statement'].replace(chr(39), '’')}' --source rumor --via {rid} --about pc_dante\n"
        "op set pc_dante location loc_casa_berta_ars --reason 'desce para atender a porta' --by world\n"
        "set scene.location loc_casa_berta_ars\nset scene.present pc_dante,npc_lena\n"))
    run("E2. Ela decide por si, pelo que ouviu", "turn", "add", CID, stdin=(
        f"npc npc_lena '{want}; pergunta pelo rei dos Quincy e espera a resposta' --uses @k0 --motive G1 --checked\n"
        f"event social 'Lena bate à porta da casa da Berta e pergunta pelo rei dos Quincy ({row})' --importance 3 "
        "--actors npc_lena --witnesses pc_dante --location loc_casa_berta_ars\n"
        "set intent.summary 'Alguém bate à porta da casa da Berta'\nset time.advance_minutes 5\nset narrative --from n.txt\n"
        "menu 'Abrir e ouvir' 'Perguntar o nome' 'Chamar Gerard' 'Mandar voltar amanhã' 'Perguntar quem contou'\n"))
    run("E3. apply", "apply", CID, tv)


def main() -> None:
    root = sandbox("leva91")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    shutil.copytree(LIVE / "campaigns" / CID, root / "campaigns" / CID)
    log = ["# Leva 91: o mundo anda sem o PC empurrar (simulação numa cópia da dante_silbern)", ""]

    def run(title: str, *args: str, stdin: str | None = None, keep=None) -> str:
        out = engine(root, *args, stdin=stdin)
        shown = out if keep is None else "\n".join(line for line in out.splitlines() if keep(line))
        log.extend([f"## {title}", "", "```", f"$ engine {' '.join(args)}", *([stdin.strip(), "---"] if stdin else []), shown, "```", ""])
        HERE.mkdir(exist_ok=True)
        (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
        return out

    def new(text: str, kind: str) -> str:
        return json.loads(engine(root, "turn", "new", CID, "--input", text, "--type", kind, "--json"))["data"]["turn"]

    def scene_turn(text: str, pieces: str, title: str | None = None, keep=None) -> str:
        tid = new(text, "social.talk")
        (root / "n.txt").write_text(f"{text}. O caldo ferve na cozinha da casa da Berta.", encoding="utf-8")
        batches = [pieces] if isinstance(pieces, str) else list(pieces)  # quem entra na cena e decide: dois lotes
        batches[-1] += f"set intent.summary '{text}'\nset narrative --from n.txt\n" + MENU
        out = "\n".join(engine(root, "turn", "add", CID, stdin=b) for b in batches)
        pieces = "".join(batches)
        res = engine(root, "apply", CID, tid)
        if title:
            log.extend([f"## {title}", "", "```", pieces.strip(), "---", out if keep is None else
                        "\n".join(x for x in out.splitlines() if keep(x)), "---", res, "```", ""])
        if "❌" in res or "recusad" in res:
            log.extend(["```", out, res, "```"])
            (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
            raise SystemExit(f"{tid} recusado: {res}")
        return res

    # ---------------------------------------------------------------- M. o OOC
    tm = new("OOC: quarto privado do Dante, quartos de Gerard e Pernida, busca dos companheiros (recado nº 26)", "meta.migracao")
    room = lambda rid, name, priv: (f"op create {rid} '" + json.dumps(  # noqa: E731
        {"id": rid, "name": name, "kind": "edificio", "parent": "loc_casa_berta_ars", "private_to": priv}, ensure_ascii=False)
        + f"' --reason '{WHY}' --by world\n")
    seek = lambda npc, what: (f"op set agent_state/{npc} goals[id=G3].seeks '" + json.dumps(  # noqa: E731
        {"what": what, "where": "loc_ars"}, ensure_ascii=False) + f"' --reason '{WHY}' --by world\n")
    run("M1. O OOC: três quartos na casa da Berta e o seeks do G3", "turn", "add", CID, stdin=(
        room("loc_quarto_dante", "Quarto do Dante, casa da Berta", ["pc_dante"])
        + room("loc_quarto_gerard", "Quarto do Gerard, casa da Berta", ["npc_gerard"])
        + room("loc_quarto_pernida", "Quarto da Pernida, casa da Berta", ["npc_pernida"])
        + seek("npc_gerard", "adultos voluntários com potencial para crescer, ajudar e melhorar (combate)")
        + seek("npc_pernida", "adultos voluntários com potencial, incluindo ofícios e habilidades além do combate")
        + "set intent.summary 'Migração do recado nº 26: quartos na casa da Berta e a busca dos companheiros'\n"))
    run("M2. apply", "apply", CID, tm)

    # ---------------------------------------------------------------- A. o dia longo
    streak = lambda: json.loads(engine(root, "turn", "new", CID, "--input", "sonda", "--json"))["data"]["same_day"]  # noqa: E731
    n = streak()
    engine(root, "turn", "discard", CID, new("sonda", "social.talk"))
    log += [f"Turnos de jogo já no dia 19 antes da corrida: {n}", ""]
    for i in range(15 - n):
        scene_turn(f"Dante cozinha, passo {i + 1}", "set time.advance_minutes 5\n")
    run("A. O 16º turno do dia 19: o 🚪 pede o corte e diz o que vence", "turn", "new", CID, "--input", "Dante prova o caldo",
        keep=lambda line: line.startswith(("📝", "🚪", "🏠")))
    engine(root, "turn", "discard", CID, json.loads(engine(root, "turn", "new", CID, "--input", "Dante prova o caldo", "--json"))["data"]["turn"])

    # ---------------------------------------------------------------- B. a iniciativa em cena traz o objetivo
    present = json.loads((root / f"campaigns/{CID}/scene.json").read_text(encoding="utf-8")).get("present", [])
    scene_turn("Gerard e Pernida voltam do labirinto para o jantar", [
        "op set npc_gerard location loc_casa_berta_ars --reason 'volta do labirinto para o jantar' --by world\n"
        "op set npc_pernida location loc_casa_berta_ars --reason 'volta do labirinto para o jantar' --by world\n"
        f"set scene.present {','.join(present + ['npc_gerard', 'npc_pernida'])}\n",
        "event travel 'Gerard e Pernida voltam do labirinto à casa da Berta para o jantar' --importance 2 "
        "--actors npc_gerard,npc_pernida --witnesses pc_dante --location loc_casa_berta_ars\n"
        "npc npc_gerard 'Entra com Hoffnung ao ombro e anuncia o golem vencido' --motive G1 --checked\n"
        "npc npc_pernida 'Entra atrás e pergunta o que cheira tão bem' --motive G1 --checked\n"
        "set time.advance_minutes 20\n"], title="B1. Os dois voltam e entram na cena (dois lotes: a entrada, depois a decisão)")
    run("B2. O recap: a iniciativa em cena traz o objetivo (e a busca do G3 da Pernida)", "recap", CID,
        keep=lambda line: "Iniciativa vencida" in line or " — lance:" in line)

    # ---------------------------------------------------------------- C. o quarto privado
    scene_turn("Dante sobe ao quarto e o Gerard vai atrás", (
        "op set pc_dante location loc_quarto_dante --reason 'sobe ao quarto' --by world\n"
        "set scene.location loc_quarto_dante\nset scene.present pc_dante,npc_gerard\nset time.advance_minutes 5\n"),
        title="C1. Gerard entra no quarto do Dante sem decisão com motivo: SCENE_PRIVATE", keep=lambda x: "SCENE_PRIVATE" in x)
    scene_turn("Dante fica sozinho no quarto", "set scene.present pc_dante\nset time.advance_minutes 5\n")
    scene_turn("Gerard bate na porta do quarto", [
        "set scene.present pc_dante,npc_gerard\n",
        "npc npc_gerard 'Bate na porta do quarto do rei e espera: quer contar o golem antes do jantar' --motive G1 --checked\n"
        "set time.advance_minutes 5\n"], title="C2. Gerard bate, pelo G1 (o 1º lote avisa antes da decisão; o apply, depois dela, sai limpo)",
        keep=lambda x: "SCENE_PRIVATE" in x)
    tq = new("OOC: quarto de hóspedes de casal (só na cópia da simulação)", "meta.migracao")
    engine(root, "turn", "add", CID, stdin=room("loc_quarto_hospedes", "Quarto de hóspedes, casa da Berta", ["pc_dante", "npc_vera_casa"])
           + "set intent.summary 'quarto de casal da simulação'\n")
    engine(root, "apply", CID, tq)
    scene_turn("Dante leva Vera ao quarto de hóspedes", (
        "op set pc_dante location loc_quarto_hospedes --reason 'leva Vera ao quarto de hóspedes' --by world\n"
        "set scene.location loc_quarto_hospedes\nset scene.present pc_dante,npc_vera_casa\nset time.advance_minutes 5\n"),
        title="C3. Quarto de casal: quem está em private_to entra sem aviso", keep=lambda x: "SCENE_PRIVATE" in x)

    # ---------------------------------------------------------------- D. a fama atrai gente
    yes = None
    for week in range(1, 5):  # semana a semana, enquanto a janela dos rumores de Ars está aberta
        out = run(f"D{week}a. Mais 7 dias: o tick", "time", "advance", CID, "--days", "7",
                  keep=lambda line: "FAME_DRAW" in line or "⏰" in line)
        draw = next((line for line in out.splitlines() if "FAME_DRAW" in line), "")
        m = re.search(r'--likelihood (\w+) --question "([^"]+)" --why "([^"]+)"', draw)
        if not m:
            log.extend([f"(semana {week}: sem FAME_DRAW, a janela dos rumores fechou)", ""])
            break
        o = run(f"D{week}b. O GM rola o oráculo na faixa que o engine deu", "oracle", CID, "--likelihood", m.group(1),
                "--question", m.group(2), "--why", m.group(3))
        if "→ SIM" in o:
            yes = run(f"D{week}c. SIM: o 1d6 de quem vem (rules/social.json#fame.draw.who)", "roll", "--campaign", CID, "--why",
                      "fame.draw.who", "1d6")
            break
    if yes:
        visitor(root, run, new, yes)
    run("V. validate depois", "validate", CID, keep=lambda line: "SCENE_PRIVATE" in line or line.startswith(("✅", "❌")))
    print("\n".join(log))


if __name__ == "__main__":
    main()
