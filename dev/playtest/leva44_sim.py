"""Simulação jogada da leva 44 (achado do Grok Bot 'arco do GM inflado', dante_silverhawk T000001–T000208) em CÓPIAS
ISOLADAS (o workspace real não é tocado):

1. dante_silverhawk no T000164 (f002d30): o Daniel pede 'pode avançar até algo que me pare' (T000165).
   A. como o Grok gravou: 50 min e para na Greta interrogando o Hugo, menu de cinco reações → SKIP_SHORT.
   B. pela regra nova: montagem até a manhã, a iniciativa de Greta vira evento (com o check do Hugo), para no
      compromisso que o PC já tinha (o gabinete à primeira hora) e o menu traz uma saída → sem aviso.
2. O turn new nos pontos em que o replay acha 🏠 (T000192, 2c483f7) e 🚪 (T000199, 96362f3).
3. A dante de hoje (b0ff936): o THREAD_STALE do lacre verde, com o fio inferido pelas pessoas dos fatos.
4. A klein de hoje (disco vivo, T000226): o turn new não traz 🏠 nem 🚪 (ruído).

Rodar: python dev/playtest/leva44_sim.py   → transcript em dev/playtest/leva44/transcript.md
"""
from __future__ import annotations

import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

OUT = REPO / "dev" / "playtest" / "leva44"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []
D = "dante_silverhawk"


def run(root: Path, *args: str) -> str:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "RPG_ROOT": str(root)}
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", env=env)
    return (r.stdout + r.stderr).strip()


def show(title: str, text: str) -> None:
    LOG.append(f"### {title}\n\n```\n{text}\n```\n")


def pick(out: str, *marks: str) -> str:
    keep, on = [], False
    for ln in out.splitlines():
        if ln.startswith(marks):
            on = True
        elif not ln.startswith(" "):
            on = False
        if on:
            keep.append(ln)
    return "\n".join(keep) or "(nenhum)"


def from_git(root: Path, rev: str, path: str) -> None:
    tar = subprocess.run(["git", "archive", rev, path], cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(tar)).extractall(root)


def last_turn(camp: Path) -> str:
    return sorted(p.stem for p in (camp / "turns").glob("T*.json"))[-1]


def add(root: Path, cid: str, pieces: list[str]) -> str:
    f = root / "lote.txt"
    f.write_text("\n".join(pieces), encoding="utf-8")
    return run(root, "turn", "add", cid, f"@{f}")


def dante_at(rev: str, name: str) -> tuple[Path, Path]:
    root = sandbox(name)
    from_git(root, rev, f"campaigns/{D}")
    return root, root / "campaigns" / D


def numbered(menu: list[str]) -> str:
    return "\n".join(f"{i}. {o}" for i, o in enumerate(menu + ["Outra ação (descreva)"], 1))


SAID = "Ir até a arcada e abraçar a mãe ali, na sombra, longe dos degraus. Mãe como está? Demiurgus pode avançar até algo que me pare."
grok = json.loads(subprocess.run(["git", "show", f"4e7a43b:campaigns/{D}/turns/T000165.json"], cwd=REPO, capture_output=True,
                                 check=True).stdout.decode("utf-8"))
LOG.append("# Leva 44: simulação jogada (arco do GM, reagir não é escolher)\n\n"
           f"## 1. dante_silverhawk no T000164 (f002d30)\n\n> O Daniel, no T000165: {SAID}\n")

# ---------------------------------------------------------------- 1A. como o Grok gravou
root, camp = dante_at("f002d30", "leva44a")
out = run(root, "turn", "new", D, "--input", SAID, "--type", "social")
show("turn new (o que o GM via antes de narrar)", pick(out, "🧭", "🏠", "🚪", "🎲"))
tid = last_turn(camp)
narr_a = "\n".join(ln for ln in grok["narrative"].splitlines() if not ln.startswith(("🎲", "⚙️")))  # sem a rolagem do Hugo
(root / "narr_a.md").write_text(narr_a, encoding="utf-8")
menu_a = [ln.split(". ", 1)[1] for ln in grok["narrative"].splitlines() if re.match(r"^[1-5]\. ", ln)]
pieces = [
    'event social "Na arcada do Solar, Dante abraça Isolde; ela conta de Greta, Clara e Leon e diz que viu Hugo diferente" '
    '--actors pc_dante,npc_isolde --location loc_solar_silverhawk --importance 4',
    'event social "No quarto de Hugo, à noite, Greta interroga o filho; Hugo guarda o segredo, mas Greta lê que ele jurou algo '
    'grande a Dante" --actors npc_greta,npc_hugo --location loc_solar_silverhawk --offscreen --importance 5',
    'npc npc_greta "No quarto de Hugo, faz perguntas pequenas e olha mãos e pulso" --initiative --motive i1',
    'know pc_dante "Pelo sangue, senti a angústia de Hugo enquanto Greta o interrogava no quarto dele" --about npc_hugo '
    '--source deduced --confidence high',
    'set time.advance_minutes 50',
    "set scene.present '[\"pc_dante\"]'",
    'set scene.time_label "noite do dia 23, quarto de Dante"',
    'set scene.situation "Na ala de Hugo, Greta interroga o filho; Dante sente pelo sangue a angústia de Hugo"',
    f"set narrative --from {(root / 'narr_a.md').as_posix()}",
    "menu " + " ".join(shlex.quote(o) for o in menu_a),
]
show("A. turn add com o turno do Grok (50 min, para na Greta)", pick(add(root, D, pieces), "📝", "⚠️", "  - SKIP", "❌", "✅"))
show("A. apply", pick(run(root, "apply", D, tid), "✅", "❌", "⚠️", "  - SKIP"))

# ---------------------------------------------------------------- 1B. a regra nova
root, camp = dante_at("f002d30", "leva44b")
out = run(root, "turn", "new", D, "--input", SAID, "--type", "social")
header = next((ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("🧭")), "")
tid = last_turn(camp)
roll = run(root, "check", D, "--actor", "npc_hugo", "--skill", "enganacao", "--dc", "vs:npc_greta", "--turn", tid,
           "--purpose", "esconder da mãe o que jurou ao irmão")
show("B. check do Hugo contra a Intuição de Greta (no meio da montagem; quem age é o NPC)", roll)
line = "\n".join(ln for ln in roll.splitlines() if ln.startswith(("🎲", "⚙️")))  # as duas linhas vão na prosa
held = "sucesso" in roll.lower() and "falha" not in line.lower()
greta = ("Hugo respondeu a tudo do jeito que um filho responde à mãe, sem pressa, e não deixou escapar nada. Greta foi embora "
         "com as perguntas que trouxe." if held else
         "Hugo não disse uma palavra sobre o sangue nem sobre o Rei. Mas Greta saiu daquele quarto sabendo, com toda a clareza, "
         "que o filho tinha jurado alguma coisa ao irmão, e que a coisa era grande demais para ele.")
MENU = ["Pelo sangue, perguntar a Hugo como foi a noite, antes de descer",
        "Descer direto ao gabinete do pai, à primeira hora, com a guia",
        "Passar na cozinha e ver Bastien com Otto antes de qualquer conversa",
        "Procurar Greta antes do gabinete e dizer a ela, de frente, o que pode ser dito",
        "Sair a cavalo até a ponte de Vila Alva ao nascer do sol, deixando Bastien com Otto e o gabinete para a volta"]
NARR = f"""{header}

Dante atravessou o pátio sem pressa e entrou na sombra da arcada, onde a luz das tochas não chegava. Abraçou a mãe ali, longe dos degraus.

Isolde batia-lhe no peito. Ficou um instante com o rosto encostado nos botões de prata do casaco branco, as duas mãos nas costas dele, conferindo o filho osso por osso.

— Mãe, como está?

— Agora, bem. — O riso saiu meio choro. — Antes, mal dormi. — Olhou para a porta por onde Hugo tinha entrado, e a voz baixou. — Teu irmão desceu do cavalo de um jeito diferente. Não te pergunto nada. Só vi.

Beijou-lhe os dedos e foi para a ala de trás sem olhar para trás.

A casa se apagou janela por janela. Na ala de Hugo ficou uma luz debaixo da porta e duas vozes baixas: Greta perguntando coisas pequenas, a estrada, a comida, o casaco branco que ele mandou costurar, e olhando as mãos do filho, o pulso.

{line}

{greta}

Pelo sangue, a angústia de Hugo chegou ao quarto de Dante já deitado: não era medo, era o aperto de quem guarda alguma coisa da mãe. Ficou um tempo e foi baixando. Perto da meia-noite a luz debaixo da porta se apagou, e o irmão dormiu.

A madrugada passou sem nada que pedisse o Rei. Antes do sol, a casa acordou pelo barulho de sempre: a lenha estalando na cozinha, a bomba do poço, os cavalos batendo casco na baia. Lá embaixo, o gabinete de Edric abre à primeira hora, como o pai marcou, com Hugo e a guia.

{numbered(MENU)}"""
(root / "narr_b.md").write_text(NARR, encoding="utf-8")
pieces = [
    'event social "Na arcada do Solar, Dante abraça Isolde; ela diz que mal dormiu e que viu Hugo diferente, sem perguntar" '
    '--actors pc_dante,npc_isolde --location loc_solar_silverhawk --importance 4',
    'event social "No quarto de Hugo, à noite, Greta pergunta da estrada e do casaco branco e olha mãos e pulso do filho" '
    '--actors npc_greta,npc_hugo --location loc_solar_silverhawk --offscreen --importance 5',
    'npc npc_isolde "Abraça o filho na arcada, diz que mal dormiu e que viu Hugo diferente; não pergunta e vai para a ala de trás" '
    '--uses K0858,K1252',
    'npc npc_greta "Vai ao quarto de Hugo e faz perguntas pequenas, olhando mãos e pulso" --initiative --motive i1',
    'know pc_dante "Pelo sangue, senti a angústia de Hugo enquanto Greta o interrogava; baixou perto da meia-noite" '
    '--about npc_hugo --source deduced --confidence high',
    'npc npc_hugo "Responde à mãe sobre a estrada e o casaco; não diz nada do sangue nem do Rei"',
    f'set time.advance_minutes {1440 - int(grok["clock_before"]["minute"]) + 360}',
    "set scene.present '[\"pc_dante\"]'",
    'set scene.time_label "alvorada do dia 24, quarto de Dante no Solar"',
    'set scene.situation "Alvorada do dia 24: Greta interrogou Hugo à noite; o gabinete de Edric abre à primeira hora com Dante, '
    'Hugo e a guia; Bastien na cozinha com Otto"',
    'set scene.last_image "A luz apagada debaixo da porta de Hugo e o barulho da bomba do poço antes do sol"',
    f"set narrative --from {(root / 'narr_b.md').as_posix()}",
    "menu " + " ".join(shlex.quote(o) for o in MENU),
]
show("B. turn add (montagem até a alvorada, a iniciativa de Greta como evento)", pick(add(root, D, pieces), "📝", "⚠️", "  - ", "❌", "✅"))
show("B. apply", pick(run(root, "apply", D, tid), "✅", "❌", "⚠️", "  - "))
LOG.append("### B. A narração que o jogador lê\n\n" + NARR + "\n")

# ---------------------------------------------------------------- 2. onde o 🏠 e o 🚪 disparam
LOG.append("## 2. O turn new onde o replay acha 🏠 e 🚪\n")
for rev, name, label in (("2c483f7", "leva44c", "T000193 (2c483f7, depois do T000192): o 🏠"),
                         ("96362f3", "leva44d", "T000200 (96362f3, depois do T000199): o 🚪")):
    root, camp = dante_at(rev, name)
    show(f"turn new do {label}", pick(run(root, "turn", "new", D, "--input", "(próxima ação)", "--type", "social"), "🏠 Teto", "🚪"))

# ---------------------------------------------------------------- 3. o lacre verde
root, camp = dante_at("b0ff936", "leva44e")
LOG.append("## 3. dante_silverhawk hoje (b0ff936, T000208)\n")
show("validate: o THREAD_STALE do lacre verde, com o fio inferido (antes: cego)",
     "\n".join(ln for ln in run(root, "validate", D).splitlines() if "THREAD_STALE" in ln or ln.startswith(("✅", "❌"))))

# ---------------------------------------------------------------- 4. klein: sem ruído
root = sandbox("leva44k")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
LOG.append("## 4. klein_caelwyn hoje (T000226, cópia do disco vivo)\n")
out = run(root, "turn", "new", "klein_caelwyn", "--input", "5", "--type", "social.talk")
show("turn new: nem 🏠 nem 🚪", pick(out, "🏠 Teto", "🚪"))

(OUT / "transcript.md").write_text("\n".join(LOG), encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
