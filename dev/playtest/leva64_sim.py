"""Simulação jogada da leva 64 (recado nº 13 do Designer: o tom adulto nos pontos de uso) numa CÓPIA da dante_silbern
tirada do estado vivo do checkout principal (só leitura; o workspace real não é tocado):

A. A retomada mostra a linha 🔞 (tom, cenas sem cada tema, quem o carrega em Ars) e o validate cobra o corpo vestido de
   quem está em cena (BUILD_MISSING: Lina e Mira).
B. O jogador escolhe a opção 2 do menu em aberto. O GM tenta o theme_skip do T000054, palavra por palavra: recusado
   (THEME_SKIP_NO_CARRIER, com a linha de Asura do cânone). Ele grava quem carrega o tema em Ars (Udo, NPC do lugar, com
   ficha e vontade) e põe um quadro de fundo na prosa, sem gancho nem opção: o contador zera e a cena segue.
C. Noutra cópia: o skip num world.tick (como o T000054) é recusado (THEME_SKIP_NO_SCENE); com quem carregue o tema
   gravado longe dali, o mesmo skip numa cena passa e adia o tema skip_rearm cenas, em vez de zerar.

Rodar: python dev/playtest/leva64_sim.py   → transcript em dev/playtest/leva64/transcript.md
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
from driver import REPO, character, sandbox  # noqa: E402

HERE = Path(__file__).resolve().parent / "leva64"
CID = "dante_silbern"
LIVE = Path(subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=REPO, capture_output=True,
                           text=True).stdout.strip()).parent  # o checkout principal, onde a mesa joga
SKIP54 = ("Nenhuma pessoa em cena tem plano ou conhecimento estabelecido que traga o tema; conversa recém-iniciada na taverna "
          "não justifica inserção arbitrária.")
SCENE = [
    'event social "Dante conta que chegou ao Candeeiro pela luz e pergunta a Mira pela estrada; ela fala do eixo quebrado e '
    'devolve a pergunta" --importance 2 --actors pc_dante,npc_mira_candeeiro --witnesses npc_lina_candeeiro',
    "set time.advance_minutes 10",
    "set intent.summary 'Dante fala da chegada ao Candeeiro e pergunta pela viagem de Mira'",
    "set scene.situation 'Mira contou a estrada (o eixo quebrado, a peça molhada) e perguntou quem é Dante e por que veio sozinho'",
    "set scene.last_image 'O rastro de água do balde de Udo seca nas tábuas; Mira espera a resposta de Dante'",
    'menu "Dizer a Mira que veio com dois companheiros que dormem na guilda" "Perguntar por que ela acha que deveria vigiá-lo" '
    '"Perguntar se o dono da carroça vai precisar de escolta de volta" "Oferecer a próxima caneca a ela" '
    '"Perguntar a Lina se a cozinha ainda serve alguma coisa"',
]


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def copy(name: str) -> Path:
    root = sandbox(name)
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    shutil.copytree(LIVE / "campaigns" / CID, root / "campaigns" / CID)
    return root


def counters(root: Path) -> dict:
    return json.loads((root / f"campaigns/{CID}/agent_state/world.json").read_text(encoding="utf-8")).get("turns_since_theme")


def pick(out: str, *marks: str) -> str:
    return "\n".join(ln for ln in out.splitlines() if any(m in ln for m in marks))


def udo_files() -> tuple[str, str]:
    sheet = character("npc_udo", name="Udo", location="loc_taverna_candeeiro", birth=(431, "inverno", 1))
    sheet["profile"].update({
        "appearance": "Rapaz humano magro de dezenove anos, cabelo cor de palha cortado rente, mãos rachadas de água fria; "
                      "no pulso esquerdo, a tira de couro tingido de quem serve por dívida",
        "build": "magro e comprido, ombros estreitos, braços de veias saltadas de carregar balde",
        "background": "Serve na cozinha do Candeeiro pela dívida impagável do pai, vendida ao corretor da rua da guilda, que o "
                      "aluga às tavernas da rua (cânone cult_escravidao: Asura, serviçal com dívida impagável)",
        "wants": "fechar o mês sem falta, para o corretor não o vender a uma casa nobre",
        "social_category": "comum"})
    state = {"npc": "npc_udo", "goals": [{"id": "G1", "text": "pagar a dívida impagável do pai antes que o corretor o venda a "
                                          "uma casa nobre", "priority": 3, "status": "active"}],
             "intentions": ["terminar a água da cozinha antes de Lina fechar"], "mood": "cansado", "next_initiative": None,
             "last_decision": None, "reflections": []}
    a, b = HERE / "npc_udo.json", HERE / "npc_udo_state.json"
    a.write_text(json.dumps(sheet, ensure_ascii=False, indent=2), encoding="utf-8")
    b.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    return a.as_posix(), b.as_posix()


def main() -> None:
    log: list[str] = ["# Simulação da leva 64: o tom adulto nos pontos de uso (recado nº 13 do Designer)", "",
                      f"Cópia da `{CID}` tirada do estado vivo de `{LIVE.name}` (só leitura), engine do worktree da leva.", ""]

    # A. retomada
    root = copy("leva64a")
    recap = engine(root, "recap", CID)
    val = json.loads(engine(root, "validate", CID, "--json"))
    log += ["## A. Retomada", "", "```", pick(recap, "⚙️ CONFIG", "🔞"), "```", "",
            "Validate da cópia, só os avisos novos desta leva:", "", "```",
            *[f"{w['code']}: {w['message']}" for w in val["warnings"] if w["code"] == "BUILD_MISSING"], "```", ""]

    # B. a opção 2, o skip do T000054 recusado, o carregador gravado e o quadro de fundo
    new = engine(root, "turn", "new", CID, "--option", "2", "--type", "social.talk")
    tid = sorted(p.stem for p in (root / f"campaigns/{CID}/turns").glob("T*.json"))[-1]
    refused = engine(root, "turn", "add", CID, stdin="\n".join(
        [*SCENE, f"set narrative --from '{(HERE / 'T000055b_narr.md').as_posix()}'",
         f"set theme_skip.slavery '{SKIP54}'"]) + "\n")
    sheet, state = udo_files()
    good = engine(root, "turn", "add", CID, stdin="\n".join(
        [*SCENE, f"op create npc_udo --from '{sheet}'", f"op create agent_state/npc_udo --from '{state}'",
         "fact 'Em Ars, quem paga dívida impagável servindo usa no pulso uma tira de couro tingido, posta pelo corretor' "
         "--about loc_ars --domain world",
         "set mentions '[\"pc_dante\", \"npc_mira_candeeiro\", \"npc_lina_candeeiro\", \"npc_udo\", \"npc_aden\"]'",
         f"set narrative --from '{(HERE / 'T000055_narr.md').as_posix()}'"]) + "\n")
    before = counters(root)
    applied = engine(root, "apply", CID, tid)
    after = counters(root)
    log += ["## B. Opção 2: o skip do T000054 recusado, o carregador gravado, o quadro de fundo", "",
            f"`turn new --option 2`: {pick(new, 'T0') or new[:200]}", "",
            "Lote 1, o mesmo skip do T000054, palavra por palavra, numa cena:", "", "```", refused, "```", "",
            "Lote 2: o GM grava Udo (ficha com `build` e `agent_state` com o que ele quer) e o costume do lugar como fato, "
            "e põe um quadro de fundo na prosa: uma frase do que Dante vê, sem gancho, sem fala dirigida a ele, sem opção no menu.",
            "", "```", pick(good, "✅", "❌", "⚠️", "pendente") or good[:600], "```", "",
            f"Apply ({tid}):", "", "```", applied, "```", "",
            f"Contadores antes do apply: {before} → depois: {after}", "",
            "A narração aplicada:", "", (HERE / "T000055_narr.md").read_text(encoding="utf-8"), "",
            "Recap depois:", "", "```", pick(engine(root, "recap", CID), "🔞"), "```", ""]

    # C. o skip fora de cena e o skip com carregador longe
    root = copy("leva64c")
    engine(root, "turn", "new", CID, "--type", "meta.ledger", "--input", "OOC: registrar quem carrega a escravidão")
    meta = sorted(p.stem for p in (root / f"campaigns/{CID}/turns").glob("T*.json"))[-1]
    offscene = engine(root, "turn", "add", CID, stdin=f"set theme_skip.slavery '{SKIP54}'\n")
    far = engine(root, "turn", "add", CID, stdin="fact 'Em Millishion, o mercado de escravos funciona dentro da cidade, "
                                                 "ilegal na doutrina (cânone cult_escravidao)' --about loc_millishion --domain world\n"
                                                 "set resolution 'fato do mundo pelo cânone'\n")
    meta_applied = engine(root, "apply", CID, meta)
    engine(root, "turn", "new", CID, "--option", "2", "--type", "social.talk")
    tid = sorted(p.stem for p in (root / f"campaigns/{CID}/turns").glob("T*.json"))[-1]
    skip_ok = engine(root, "turn", "add", CID, stdin="\n".join(
        [*SCENE[:-2], 'menu "Dizer a Mira que veio com dois companheiros que dormem na guilda" '
                      '"Perguntar por que ela segurou a roda sozinha" "Perguntar se o dono da carroça vai precisar de escolta '
                      'de volta" "Oferecer a próxima caneca a ela" "Perguntar a Lina se a cozinha ainda serve alguma coisa"',
         "set scene.last_image 'Mira espera a resposta de Dante'",
         f"set narrative --from '{(HERE / 'T000055b_narr.md').as_posix()}'", f"set theme_skip.slavery '{SKIP54}'"]) + "\n")
    before = counters(root)
    applied = engine(root, "apply", CID, tid)
    log += ["## C. Outra cópia: o skip fora de cena e o skip com quem carregue o tema longe dali", "",
            "O skip num turno meta, como o T000054 (que era um `world.tick` e sumiu calado):", "", "```", offscene, "```", "",
            "O GM grava um fato do cânone em Millishion (alguém carrega o tema, longe de Ars) e aplica o turno meta:", "",
            "```", pick(meta_applied, "✅", "❌") or meta_applied[:300], "```", "",
            f"O mesmo skip numa cena ({tid}):", "", "```", pick(skip_ok, "✅", "❌", "⚠️") or skip_ok[:400], "```", "",
            "```", pick(applied, "✅", "❌", "⚠️", "🌑"), "```", "",
            f"Contadores antes: {before} → depois: {counters(root)} (a escravidão foi a {int(before['slavery']) + 1} e o skip a "
            f"segurou em after_scenes − skip_rearm; a tragédia, sem ninguém que a carregue, volta a avisar a cada skip_rearm cenas)",
            ""]
    (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
