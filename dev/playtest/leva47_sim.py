"""Simulação jogada da leva 47 (achados do Grok, dante T000210–T000223) numa CÓPIA da dante_silverhawk do
origin/mestre-grokbot (o workspace real não é tocado):

1. O jogador declara a rotina de treino (T000224, meta) e escolhe a 🚪 do T000223: voltar ao Solar com Edric e Bastien.
   O GM tenta `set location` (recusado: a ficha anda por op set ou travel), joga a viagem com travel e, na estrada, o
   Edric decide a mesada do herdeiro, gravada na ficha de domínio que a casa não tinha (T000225).
2. Quarenta dias passam (time advance): a rotina soma sozinha e o tick abre a estação nova.
3. O fechamento da primavera (T000227) paga a mesada e a conta como despesa.
4. A auditoria do T000211 real (os 🎲 em bloco no fim) e o oráculo de "quem vence" entre figurantes.

Rodar: python dev/playtest/leva47_sim.py   → transcript em dev/playtest/leva47/transcript.md
"""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

HERE = Path(__file__).resolve().parent / "leva47"
CID = "dante_silverhawk"
INPUT = ("🚪 Encerrar a conversa e partir com Edric e Bastien de volta ao Solar. Na estrada, perguntar ao pai como fica o "
         "dinheiro da casa agora que somos feudo da Coroa, e quanto é meu.")
WHO = {"pc_dante": ("espada", "terra", "vento", "barreira"), "npc_otto": ("vento",), "npc_mila": ("barreira",), "npc_hugo": ("espada",)}


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def sheet(root: Path, cid: str) -> dict:
    return json.loads((root / f"campaigns/{CID}/entities/characters/{cid}.json").read_text(encoding="utf-8"))


def hours(root: Path) -> list[str]:
    return [f"- {cid}: " + ", ".join(f"{a} {sheet(root, cid)['training'][a]['hours']}" for a in arts) for cid, arts in WHO.items()]


def pieces(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8").replace("{DIR}", HERE.as_posix())


def main() -> None:
    root = sandbox("leva47")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    tar = subprocess.run(["git", "archive", "origin/mestre-grokbot", f"campaigns/{CID}"], cwd=REPO, capture_output=True)
    tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(root, filter="data")
    head = subprocess.run(["git", "rev-parse", "--short", "origin/mestre-grokbot"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    md = ["# Leva 47: simulação jogada (achados do Grok, dante T000210–T000223)", "",
          f"Cópia da dante do `origin/mestre-grokbot` em `{head}` (T000223, fim da manhã do dia 39, mureta do coliseu de Ars).", "",
          "## 1. Rotina declarada e a volta ao Solar", "", "Horas antes:", "", *hours(root), "",
          f"Dinheiro do Dante antes: {sheet(root, 'pc_dante')['money']['copper']} cobres.", "", "```",
          engine(root, "turn", "new", CID, "--type", "meta.config"),
          engine(root, "turn", "add", CID, stdin=pieces("T000224_pecas.txt")),
          engine(root, "apply", CID, "T000224"), "```", "", f"> O jogador (opção 5 do T000223): {INPUT}", "", "```",
          engine(root, "turn", "new", CID, "--input", INPUT),
          "$ turn add (o GM tenta mover o grupo pelo campo do turno)",
          engine(root, "turn", "add", CID, "set location loc_solar_silverhawk"),
          "$ turn add (o lote da viagem)",
          engine(root, "turn", "add", CID, stdin=pieces("T000225_pecas.txt")),
          engine(root, "apply", CID, "T000225"), "```", "", "### A narração", "",
          (HERE / "T000225_narrativa.md").read_text(encoding="utf-8"), "", "Horas depois dos doze dias de estrada:", "",
          *hours(root), "", "## 2. Quarenta dias no Solar (time advance)", "", "```",
          engine(root, "time", "advance", CID, "--days", "40"), "```", "", "Horas depois:", "", *hours(root), "",
          "## 3. O fechamento da primavera paga a mesada", "", "```",
          engine(root, "turn", "new", CID, "--type", "world.domain"),
          engine(root, "domain", CID, "dom_silverhawk", "--season", "--turn", "T000227"),
          engine(root, "turn", "add", CID, stdin=pieces("T000227_pecas.txt")),
          engine(root, "apply", CID, "T000227"), "```", "",
          f"Dinheiro do Dante depois: {sheet(root, 'pc_dante')['money']['copper']} cobres.", "",
          "## 4. Os outros dois achados no histórico real", "", "Auditoria do T000211 (o 🎲 da persuasão e o do treino no fim):", "",
          "```", engine(root, "narration", CID, "--turn", "T000211"), "```", "",
          "O oráculo de quem vence o duelo entre dois figurantes (T000214):", "", "```",
          engine(root, "oracle", CID, "--likelihood", "provavel", "--question", "o favorito vence o desafiante na areia?",
                 "--why", "o oráculo do T000213 fez o favorito o melhor espadachim dos dois"), "```", "",
          "## 5. O que a simulação pegou", "",
          "- **Ruído do engine:** a primeira versão dava um TRAINING_ROUTINE por pessoa e arte (7 linhas num dia de estrada) e "
          "um TRAINING_WEEK_DUE por arte a cada apply; os dois viraram uma linha só antes de entregar.",
          "- **Erros do GM de teste, pegos pelo engine:** a chegada ao meio-dia com o rótulo 'fim da tarde' (TIME_LABEL_CLOCK; "
          "refeito com travel --hours 5) e o Edric decidindo sem o que lembra (NPC_MEMORY_IGNORED; refeito com --uses).",
          "- **Erro do GM de teste, pego na revisão:** a opção 1 punha espada de treino na mão do Dante, que luta sem arma "
          "(régua 📏); refeita com a espada de Reishi.",
          "- **Custo esperado:** 40 dias de rotina são 120 h por arte, 6 semanas devidas em 7 artes: sete engine train antes "
          "de seguir. É o relógio de treino trabalhando, não regra nova.",
          "- **Limite anterior, fora desta leva:** domínio criado no meio da estação fecha primeiro a estação corrente (aqui o "
          "Verão); a primavera parcial fica fora da conta."]
    (HERE / "transcript.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"transcript: {HERE / 'transcript.md'}")


if __name__ == "__main__":
    main()
