"""Simulação jogada da leva 50 (os [DEV] do Grok, dante T000239–T000284, e o recado nº 3 do Designer) numa CÓPIA da
dante_silverhawk do origin/mestre-grokbot (o workspace real não é tocado):

1. Retomada depois de um resumo do chat: o recap diz de que turno é o menu e que a sessão passou do teto.
2. O jogador escolhe a opção 1 do T000284: `turn new --option 1` copia a fala exata. O primeiro lote vem sem importância
   (recusado), o segundo estoura o dinheiro (recusa de estado, sem os avisos crônicos), o terceiro passa; a cena ganha a
   última imagem e o rótulo de hora pelo relógio.
3. O jogador pede o salto até a partida para Heizen: 2 dias sem trajetória, finanças nem fama (SKIP_FLOWS).
4. `knows` da Mila filtrado.

Rodar: python dev/playtest/leva50_sim.py   → transcript em dev/playtest/leva50/transcript.md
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

HERE = Path(__file__).resolve().parent / "leva50"
CID = "dante_silverhawk"
MENU = ('menu "Dizer: \\"— Fico até a sombra chegar na pedra.\\"" "Perguntar o que a costureira vai contar para a vila" '
        '"Voltar com ela a Vila Alva para o almoço" "Ir ao Solar ver os cavalos que Otto separou para Heizen" '
        '"Pular até a manhã da partida para Heizen"')
EVENT = ('event social "Debaixo das macieiras, Dante diz a Mila que ela é bonita e que ninguém mais vai dizer que não; ela ri, '
         'vermelha, diz que a costureira vai contar à vila e pede que ele fique até a sombra chegar na pedra" '
         '--actors pc_dante,npc_mila --witnesses npc_mila')


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def lines_with(out: str, *marks: str) -> str:
    return "\n".join(ln for ln in out.splitlines() if ln.lstrip().startswith(marks))


def scene(root: Path) -> str:
    s = json.loads((root / f"campaigns/{CID}/scene.json").read_text(encoding="utf-8"))
    return "\n".join(f"- `{k}`: {json.dumps(s.get(k), ensure_ascii=False)}" for k in ("time_label", "situation", "last_image"))\
        + f"\n- `recent` (a última): {json.dumps((s.get('recent') or [''])[-1], ensure_ascii=False)}"


def main() -> None:
    root = sandbox("leva50")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    tar = subprocess.run(["git", "archive", "origin/mestre-grokbot", f"campaigns/{CID}"], cwd=REPO, capture_output=True)
    tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(root, filter="data")
    head = subprocess.run(["git", "rev-parse", "--short", "origin/mestre-grokbot"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    narr = (HERE / "T000285_narr.md").as_posix()
    recap = engine(root, "recap", CID)
    new = engine(root, "turn", "new", CID, "--option", "1", "--type", "social.talk")
    pin = json.loads((root / f"campaigns/{CID}/turns/T000285.json").read_text(encoding="utf-8"))["player_input"]
    bad_importance = engine(root, "turn", "add", CID, stdin=EVENT + "\n")
    broke = engine(root, "turn", "add", CID, stdin=EVENT + " --importance 6\nop inc pc_dante money.copper -9999999 --reason teste\n")
    good = engine(root, "turn", "add", CID, stdin="\n".join([
        EVENT + " --importance 6", "set time.advance_minutes 15",
        "set intent.summary 'Dante diz a Mila que ela é bonita'", f"set narrative --from '{narr}'", MENU]) + "\n")
    applied = engine(root, "apply", CID, "T000285")
    after = scene(root)
    skip_new = engine(root, "turn", "new", CID, "--option", "5", "--type", "time.skip")
    skip = engine(root, "turn", "add", CID, stdin="\n".join([
        "set time.advance_minutes 2880",
        'event travel "Dois dias no Solar: Otto separa os cavalos para Heizen e Mila treina sozinha atrás do celeiro" '
        "--actors npc_otto,npc_mila --location loc_solar_silverhawk --offscreen --importance 3",
        "set scene.location loc_solar_silverhawk", "set scene.present pc_dante,npc_otto,npc_aden",
        "set scene.situation 'Manhã do dia 58, pátio do Solar: Otto apertou a última cilha e espera Dante para a estrada de Heizen'",
        f"set narrative --from '{(HERE / 'T000286_narr.md').as_posix()}'",
        'menu "Partir agora" "Despedir-se de Mila" "Passar no gabinete de Edric" "Conferir as provisões com Otto" "Esperar Aden"']) + "\n")
    knows = engine(root, "knows", CID, "npc_mila", "--about", "cicatriz", "--last", "3")
    full = len(engine(root, "knows", CID, "npc_mila").splitlines())
    md = ["# Leva 50: simulação jogada (os [DEV] do Grok, dante T000239–T000284)", "",
          f"Cópia da dante do `origin/mestre-grokbot` em `{head}` (T000284, meio-dia do dia 56, macieiras do rio).", "",
          "## 1. Retomada (as linhas novas do recap)", "", "```", lines_with(recap, "⚠️ MENU", "⏳"), "```", "",
          "## 2. T000285: a opção 1", "", "`turn new --option 1` (linhas do topo e a da sessão):", "", "```",
          lines_with(new, "📝", "⏳"), "```", "", f"`player_input` gravado: «{pin}»", "",
          "Lote sem `--importance`:", "", "```", bad_importance, "```", "",
          "Lote que estoura o dinheiro (recusa de estado; antes vinham junto os 10 avisos crônicos da dante):", "", "```",
          broke, "```", "", "Lote certo e apply:", "", "```", lines_with(good, "✅", "⚠️", "❌", "🧭", "🎨"), applied, "```", "",
          "A cena depois do apply (o GM não gravou `last_image` nem `time_label`):", "", after, "", "### A narração", "",
          (HERE / "T000285_narr.md").read_text(encoding="utf-8"),
          "## 3. T000286: o salto até a partida (opção 5)", "", "```", lines_with(skip_new, "📝"),
          lines_with(skip, "✅", "⚠️", "❌"), "```", "",
          "## 4. O saber da Mila filtrado", "", f"Sem filtro: {full} linhas. Com `--about cicatriz --last 3`:", "", "```", knows, "```", "",
          "## 5. O que a simulação pegou", "",
          "- **Defeito meu, corrigido antes de entregar:** a primeira `last_image` automática pegou a última fala da Mila "
          "(«— Fica mais um pouco, meu senhor…»): o filtro de fala deixava passar o parágrafo com fala e narração. Agora é o "
          "último parágrafo que não abre com travessão nem aspas; nos 16 últimos turnos da dante, todos dão uma imagem do lugar.",
          "- **O rótulo de hora** saiu de «manhã do dia 56» (às 12:15, passava pela folga) para «meio-dia do dia 56» assim que "
          "o relógio andou; a `situation` que o Grok tinha gravado já abria com «Meio-dia» e ficou.",
          "- **A recusa de estado** mostra só o erro do lote: os 10 avisos crônicos da dante (UNUSED_TRAIT ×8, "
          "CASUAL_FEATS_MISSING, FEW_THREADS) ficam no `validate`.",
          "- **O ⏳ da sessão** sai sempre no recap e, no `turn new`, no 1º turno acima do teto e de 10 em 10 (a dante está no "
          "190º: este `turn new` não o mostrou, o recap sim).",
          "- **SKIP_FLOWS** nomeia as 7 trajetórias da dante; o skip da simulação também deixou o PC com a ficha em Vila Alva "
          "(SCENE_LOCATION_MISMATCH, aviso que já existia: no jogo, o salto com mudança de lugar vai pela peça `travel`)."]
    (HERE / "transcript.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"transcript: {HERE / 'transcript.md'}")


if __name__ == "__main__":
    main()
