"""Simulação jogada da leva 38 (achados do Grok Bot, dante_silverhawk T000107–T000110) numa CÓPIA ISOLADA da klein_caelwyn,
no menu em aberto do dia 18: o recap com o teto das iniciativas, a auditoria da narração antes do apply, o menu posto pelo
apply e o `drop` de um pedaço errado. O Dev é o GM pelos mesmos comandos do SESSÃO (turn new → turn add → apply).

Rodar: python dev/playtest/leva38_sim.py   → transcript em dev/playtest/leva38/transcript.md (o workspace real não é tocado)
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

root = sandbox("leva38")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
OUT = REPO / "dev" / "playtest" / "leva38"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []


def run(*args: str, stdin: str | None = None) -> str:
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return (r.stdout + r.stderr).strip()


def show(title: str, text: str) -> None:
    LOG.append(f"### {title}\n\n```\n{text}\n```\n")


def gm_lines(text: str) -> str:
    """Do engine, o que o GM lê para decidir (sem as réguas do PC, que não mudaram)."""
    return "\n".join(ln for ln in text.splitlines() if not ln.startswith(("   CON", "   CAR", "   AGI", "   FOR", "   desloc", "   a sério",
                                                                          "   o corpo", "   estilo", "📏", "🌌", "🎭", "📌")))


def narr_file(name: str, text: str) -> str:
    """A narração vai por arquivo (`set narrative --from`), como no SESSÃO: o lote é uma linha por pedaço."""
    f = root / f"{name}.md"
    f.write_text(text, encoding="utf-8")
    return f"set narrative --from {f.as_posix()}"


def last_turn() -> str:
    return sorted(p.stem for p in (root / "campaigns" / C / "turns").glob("T*.json"))[-1]


def narrative(tid: str) -> str:
    import json
    return json.loads((root / "campaigns" / C / "turns" / f"{tid}.json").read_text(encoding="utf-8"))["narrative"]


recap = run("recap", C)
show("recap: a iniciativa vencida com o teto de 3 fora de cena", "\n".join(ln for ln in recap.splitlines()
                                                                            if "Iniciativa" in ln or " — lance:" in ln or "esperam" in ln))

# ---------------------------------------------------------------- turno 1: opção 3 do menu em aberto
LOG.append("## Turno 1 — o jogador escolhe a opção 3\n\n> 3. Ao pajem, sem pressa, sentando na cama: \"A mesma coisa da porta "
           "leste, é? Quantos guardas a porta norte tem?\"\n")
show("turn new", run("turn", "new", C, "--input", "3", "--type", "social.talk").splitlines()[0])
MENU1 = ['Pegar dois doces de mel e descer com o pajem pela escada de serviço: "Um pra você, um pra mim. O meu é maior."',
         'A Osric: "Se a casa perguntar, eu fui ver o nascer do sol. É verdade, eu vou ver no caminho."',
         'Ao pajem: "O conde está na porta ou na torre? Me leva pelo caminho que ele usa."',
         'Deixar um bilhete curto para Seraphine embaixo do guardanapo e ir.',
         'Ao Apeiron, em pensamento: "Termômetro, é? Você sabia que ia esfriar."']
draft = """Klein senta na beira da cama sem pressa nenhuma, um pé ainda descalço, e ergue a ponta do guardanapo para conferir que os doces continuam lá.

— A mesma coisa da porta leste, é? — Ele olha o pajem por cima do ombro. — Quantos guardas a porta norte tem?

O menino aperta a costura da libré. npc_osric pigarreia no corredor.

— Não sei contar os de lá, senhor. Eu fico na antecâmara. O conde só mandou dizer isso, e que fosse antes da troca."""
p1 = [f'event social "Klein pergunta ao pajem pela porta norte; o menino só sabe o recado" --witnesses npc_osric',
      "set resolution 'o pajem não sabe quantos guardas há; repete o recado'", "set time.advance_minutes 5",
      "set scene.situation 'Amanhecer do dia 18 no quarto de Klein; o pajem do palácio no batente, Osric no corredor'",
      "menu " + " ".join(f"'{o}'" for o in MENU1), narr_file("t1_rascunho", draft)]
out = run("turn", "add", C, stdin="\n".join(p1))
show("turn add (primeiro rascunho, com um id na prosa e sem o menu no texto)", gm_lines(out))
fixed = draft.replace("npc_osric pigarreia", "Osric pigarreia")
out = run("turn", "add", C, stdin=narr_file("t1", fixed))
show("turn add (o GM corrige a prosa antes do selo)", gm_lines(out))
t1 = last_turn()
show("apply", run("apply", C, t1))
LOG.append("**Narração gravada (o apply pôs o menu no fim):**\n\n" + narrative(t1) + "\n")

# ---------------------------------------------------------------- turno 2: opção 1, com um pedaço errado tirado pelo drop
LOG.append("## Turno 2 — o jogador escolhe a opção 1\n\n> 1. Pegar dois doces de mel e descer com o pajem pela escada de "
           "serviço: \"Um pra você, um pra mim. O meu é maior.\"\n")
show("turn new", run("turn", "new", C, "--input", "1", "--type", "travel.local").splitlines()[0])
p2 = ['event travel "Klein desce com o pajem pela escada de serviço, dois doces de mel na mão" --witnesses npc_osric',
      'event social "Osric anuncia a visita do conde" --witnesses npc_osric',  # o pedaço errado: Osric não anuncia nada
      'rumor "O herdeiro saiu antes do sol com o pajem do palácio" --origin loc_solar_caelwyn --event @1']
out = run("turn", "add", C, stdin="\n".join(p2))
show("turn add (o GM vê pelo @n que o evento @1 está errado e que o rumor o cita)", gm_lines(out))
out = run("turn", "add", C, stdin="set rumors[0].about_event @0\ndrop events[1]")
show("turn add: set com índice e drop (o rumor volta a citar o @0)", gm_lines(out))
MENU2 = ['Ir pela rua dos curtumes, a mais curta, comendo o doce no caminho.',
         'Perguntar ao pajem o nome dele e se o conde costuma acordar tão cedo.',
         'Subir no telhado da casa vizinha e olhar a porta norte de longe com os Seis Olhos antes de chegar.',
         'Dar a volta pelo mercado de peixe para chegar pelo lado que o conde não espera.',
         'Andar devagar e deixar o pajem guiar, sem perguntar nada.']
narr2 = """Klein levanta os dois doces pelo guardanapo, um em cada mão, e passa pelo menino na porta.

— Um pra você, um pra mim. — Ele examina os dois contra a luz cinza da janela e fica com o da esquerda. — O meu é maior.

O pajem hesita, pega o doce com as duas mãos como se fosse uma carta selada, e segue atrás dele pela escada de serviço. Osric fica no patamar, com a boca de quem tem uma objeção pronta e decidiu guardá-la para depois.

No pátio, o portão ainda está entreaberto do jeito que o menino deixou. A cidade alta acorda devagar lá em cima, e o Palácio de Prata é só um contorno claro contra o céu."""
out = run("turn", "add", C, stdin="\n".join(["set resolution 'saem pelo pátio a caminho do palácio'", "set time.advance_minutes 10",
                                             "set scene.situation 'Alvorada do dia 18; Klein e o pajem saem pelo pátio do solar a caminho do Palácio de Prata'",
                                             "menu " + " ".join(f"'{o}'" for o in MENU2), narr_file("t2", narr2)]))
show("turn add (narração limpa, sem o menu no texto)", gm_lines(out))
t2 = last_turn()
show("apply", run("apply", C, t2))
LOG.append("**Narração gravada:**\n\n" + narrative(t2) + "\n")
show("validate", run("validate", C))

(OUT / "transcript.md").write_text("# Simulação jogada da leva 38 (cópia da klein_caelwyn)\n\n" + "\n".join(LOG), encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
