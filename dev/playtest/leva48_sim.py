"""Simulação jogada da leva 48 (achados do Grok, dante t272 e t287) numa CÓPIA da dante_silverhawk do
origin/mestre-grokbot (o workspace real não é tocado):

1. O jogador escolhe a opção 2 do T000235 (ficar no Solar enquanto Edric vai ao Monte). O 🫂 marca 🔎 quem tem o que quer
   sem conferência com a história; o GM decide pelo Edric sem conferir (recusado: NPC_WANTS_UNCHECKED), confere (o plano do G2
   cumprido sai, as intenções viram as de agora) e joga o turno. O menu OFERECE um turno composto (pode, decisão do autor).
2. O jogador escolhe o composto: três ações de baixo risco numa resposta, que para no jantar. Otto e Mila tinham a ordem do
   dia 25 (G3) ainda ativa no dia 43: a conferência a fecha. O Edric, conferido no T000236, decide sem marcar de novo.

Rodar: python dev/playtest/leva48_sim.py   → transcript em dev/playtest/leva48/transcript.md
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

HERE = Path(__file__).resolve().parent / "leva48"
CID = "dante_silverhawk"
INPUT1 = "2. Ficar no Solar com a casa enquanto Edric vai ao Monte"
INPUT2 = ("1. Passar a tarde de uma vez: ver o treino de Otto, Mila e Hugo no pátio, sentar com Bastien no livro do feudo e "
          "descer para o jantar da casa")


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def hug(out: str) -> str:
    """Só o bloco 🫂 do turn new, sem as linhas de laço e de lembrança em comum."""
    lines = out.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("🫂"))
    end = next((i for i, ln in enumerate(lines[start + 1:], start + 1) if not ln.startswith(" ")), len(lines))
    return "\n".join(ln for ln in lines[start:end] if not ln.strip().startswith(("entre eles", "lembram juntos")))


def pieces(name: str) -> str:
    return (HERE / name).read_text(encoding="utf-8").replace("{DIR}", HERE.as_posix())


def told(root: Path, tid: str) -> str:
    t = json.loads((root / f"campaigns/{CID}/turns/{tid}.json").read_text(encoding="utf-8"))
    return t.get("narrative") or "(sem narração)"


def wants(root: Path, npc: str) -> str:
    st = json.loads((root / f"campaigns/{CID}/agent_state/{npc}.json").read_text(encoding="utf-8"))
    goals = ", ".join(f"{g['id']} {g['status']}" for g in st.get("goals") or [])
    return f"- {npc}: {goals} · plano: {'nenhum' if not st.get('plan') else st['plan'].get('goal')} · conferido no dia absoluto {st.get('wants_checked')}"


def main() -> None:
    root = sandbox("leva48")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    tar = subprocess.run(["git", "archive", "origin/mestre-grokbot", f"campaigns/{CID}"], cwd=REPO, capture_output=True)
    tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(root, filter="data")
    head = subprocess.run(["git", "rev-parse", "--short", "origin/mestre-grokbot"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    md = ["# Leva 48: simulação jogada (achados do Grok, dante t272 e t287)", "",
          f"Cópia da dante do `origin/mestre-grokbot` em `{head}` (T000235, meio-dia do dia 43, gabinete do visconde).", "",
          f"## 1. T000236: ficar no Solar (conferência antes de decidir)", "", f"> O jogador: {INPUT1}", "",
          "O 🫂 do `turn new` (sem os laços):", "", "```", hug(engine(root, "turn", "new", CID, "--input", INPUT1)), "```", "",
          "O GM decide pelo Edric sem conferir o que ele quer:", "", "```",
          engine(root, "turn", "add", CID, stdin=pieces("T000236_pecas.txt").replace(" --checked", "")), "```", "",
          "O GM confere: o G1 (casamento) segue aberto, é ele que leva o Edric ao Monte; o plano era do G2, que a história "
          "cumpriu no dia 19, e sai; a intenção 'saber se Dante vai junto' foi respondida agora e troca. Lote de novo, com "
          "`--checked`:", "", "```",
          engine(root, "turn", "add", CID, stdin=pieces("T000236_pecas.txt")),
          engine(root, "apply", CID, "T000236"), "```", "", wants(root, "npc_edric"), "", "### A narração", "",
          told(root, "T000236"), "",
          "## 2. T000237: o turno composto que o menu ofereceu", "", f"> O jogador: {INPUT2}", "",
          "O 🫂 do `turn new` (o Edric, conferido hoje, já não tem 🔎):", "", "```",
          hug(engine(root, "turn", "new", CID, "--input", INPUT2)), "```", "", "```",
          engine(root, "turn", "add", CID, stdin=pieces("T000237_pecas.txt")),
          engine(root, "apply", CID, "T000237"), "```", "",
          *(wants(root, n) for n in ("npc_otto", "npc_mila", "npc_hugo", "npc_bastien")), "", "### A narração", "",
          told(root, "T000237"), "", "## 3. O que a simulação pegou", "",
          "- **Defeito meu, corrigido antes de entregar:** a primeira linha 🔎 repetia as intenções que o 'quer:' já mostra e "
          "listava os eventos mais importantes desde a última conferência; para quem nunca foi conferido, isso trazia coisa "
          "do dia 2 (Otto, Greta) e pesava o bloco com 11 NPCs. Agora ela mostra cada objetivo com há quanto tempo ele moveu "
          "uma decisão: a ordem do dia 25 de Otto e Mila aparece com 17 e 18 dias.",
          "- **Primeira vez é rajada:** sem conferência gravada, todo NPC da cena sai marcado 🔎 (11 aqui). Depois da primeira, "
          "só volta a cada 3 dias de jogo, e só recusa quem decide no turno (Leon, Clara, Ivo, Isolde, Greta e Aden ficaram "
          "marcados sem custo nenhum, porque não decidiram).",
          "- **O que a conferência achou de verdade na dante:** o plano do Edric ainda era o do G2 cumprido no dia 19; Otto e "
          "Mila ainda guardavam o portão para a manhã do dia 26; Hugo ainda queria 'estar com a mãe quando ela entrar'. "
          "Fora da simulação, o GM da dante vê no 🫂 a Greta ('receber o sangue de Dante hoje à noite', de 1 dia atrás) e o "
          "Aden ('dizer quando o criado de Ansgar estiver perto', de 17 dias), e o 📅 ainda traz o prazo do contrato em "
          "Wishiru (SCH0004), que a história parece ter cumprido no dia 19.",
          "- **Turno composto:** o GM ofereceu no menu e só compôs quando o jogador escolheu; as três ações saíram em "
          "mini-cenas com fala de cada NPC e o turno parou no jantar, com o pedido da tranca e o de Otto no menu.",
          "- **Avisos que ficaram:** NPC_TIE_UNRECORDED de Hugo para Otto (laço que a dante nunca gravou, anterior a esta "
          "leva) e MENU_APPENDED (a narração da simulação vem sem o menu de propósito)."]
    (HERE / "transcript.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"transcript: {HERE / 'transcript.md'}")


if __name__ == "__main__":
    main()
