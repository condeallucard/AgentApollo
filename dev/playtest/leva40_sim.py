"""Simulação jogada da leva 40 (achados do Grok Bot, dante_silverhawk T000153–T000159) numa CÓPIA ISOLADA da dante_silverhawk
(do branch mestre-grokbot): a errata do registro selado no meta.retcon (o herdeiro do T000153, o prazo do T000157 e a decisão
duplicada do T000159), o 📌 da sucessão, e o turno seguinte com o lote reenviado, o aviso "somados" e o turn reset.
O Dev é o GM pelos mesmos comandos do Grok (turn new → turn add → apply).

Rodar: python dev/playtest/leva40_sim.py   → transcript em dev/playtest/leva40/transcript.md (o workspace real não é tocado)
"""
from __future__ import annotations

import io
import json
import os
import shlex
import subprocess
import sys
import tarfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

root = sandbox("leva40")
tar = subprocess.run(["git", "archive", "origin/mestre-grokbot", "campaigns/dante_silverhawk"], cwd=REPO, capture_output=True, check=True).stdout
tarfile.open(fileobj=io.BytesIO(tar)).extractall(root)
OUT = REPO / "dev" / "playtest" / "leva40"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []
D = "dante_silverhawk"


def run(*args: str, stdin: str | None = None) -> str:
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return (r.stdout + r.stderr).strip()


def show(title: str, text: str) -> None:
    LOG.append(f"### {title}\n\n```\n{text}\n```\n")


def turn(tid: str) -> dict:
    return json.loads((root / "campaigns" / D / "turns" / f"{tid}.json").read_text(encoding="utf-8"))


def last_turn() -> str:
    return sorted(p.stem for p in (root / "campaigns" / D / "turns").glob("T*.json"))[-1]


def around(text: str, mark: str, width: int = 90) -> str:
    i = text.find(mark)
    return "…" + text[max(0, i - width):i + len(mark) + width].replace("\n", " ") + "…" if i >= 0 else f"(sem «{mark}»)"


def narr_file(name: str, text: str) -> str:
    f = root / f"{name}.md"
    f.write_text(text, encoding="utf-8")
    return f"set narrative --from {f.as_posix()}"


def menu(opts: list[str]) -> str:
    return "menu " + " ".join(shlex.quote(o) for o in opts)


# ================================================================ 1. o /retcon aprovado: errata e 📌
LOG.append("## 1. Errata dos turnos selados e 📌 da sucessão (turno meta.retcon)\n\n"
           "> O jogador aprovou: o T000153 diz \"meu herdeiro\" para Hugo (Dante foi nomeado no dia 19, F0092); o T000157 diz "
           "\"daqui a uma estação\" (a rota é de 4 dias); o T000159 tem a decisão e o evento duplicados pelo lote reenviado, a "
           "primeira decisão com a cozinha inventada.\n")
show("validate antes (a cópia como o Grok a deixou)", run("validate", D))
show("antes: T000153", around(turn("T000153")["narrative"], "meu herdeiro, Dante"))
show("antes: T000157", around(turn("T000157")["narrative"], "daqui a uma estação"))
run("turn", "new", D, "--type", "meta.retcon")
t1 = last_turn()
amend = [{"turn": "T000153", "field": "narrative", "old": "meu herdeiro, Dante", "new": "meu filho mais velho, Dante",
          "reason": "Dante é o herdeiro desde o dia 19 (F0092); o GM escreveu de memória de prosa"},
         {"turn": "T000157", "field": "narrative", "old": "daqui a uma estação", "new": "daqui a poucos dias",
          "reason": "a rota Solar–Wishiru é de 4 dias e a partida é no dia 20; o jogador leu o texto certo"},
         {"turn": "T000159", "field": "npc_decisions[0].decision", "old": "quando a mãe o mandava comer na cozinha e Hugo fazia o que fazia",
          "new": "[decisão duplicada da seguinte pelo lote reenviado; a cozinha nunca foi fato]",
          "reason": "lote reenviado somou ao primeiro; a primeira versão inventou um fato"},
         {"turn": "T000159", "field": "events[0].summary", "old": "No quarto de Dante, a sós",
          "new": "[Duplicado do E000218 pelo lote reenviado: sem efeito.] No quarto de Dante, a sós",
          "reason": "lote reenviado somou ao primeiro"}]
retract = [{"holder": h, "retract": k, "reason": "retcon:saber do evento duplicado do T000159"}
           for h, k in (("pc_dante", "K1227"), ("npc_hugo", "K1228"), ("npc_hugo", "K1232"))]
p1 = [f"set event_amend {shlex.quote(json.dumps(amend, ensure_ascii=False))}",
      f"set knowledge_changes {shlex.quote(json.dumps(retract, ensure_ascii=False))}",
      "op set npc_edric profile.fixed '[\"nomeou Dante herdeiro no dia 19, diante do castelão (F0092); Hugo é o filho mais velho, não o herdeiro\"]' --reason 'retcon:posição da sucessão no 📌 (F0092)'",
      "op set npc_hugo profile.fixed '[\"não é o herdeiro: Dante foi nomeado no dia 19 (F0092)\"]' --reason 'retcon:posição da sucessão no 📌 (F0092)'",
      "set intent.summary 'Errata dos turnos selados T000153, T000157 e T000159; 📌 da sucessão'",
      "set resolution 'errata aprovada pelo jogador; o saber do evento duplicado sai'"]
out = run("turn", "add", D, stdin="\n".join(p1))
show("turn add do meta.retcon", out)
show("apply", run("apply", D, t1))
show("depois: T000153", around(turn("T000153")["narrative"], "meu filho mais velho, Dante"))
show("depois: T000157", around(turn("T000157")["narrative"], "daqui a poucos dias"))
show("depois: T000159, amended", json.dumps(turn("T000159")["amended"], ensure_ascii=False, indent=1))
show("validate depois (o selo novo confere: nenhum TURN_TAMPERED)", run("validate", D))

# ================================================================ 2. o turno seguinte: lote reenviado e turn reset
LOG.append("## 2. O jogador responde ao Hugo (o menu em aberto do T000159)\n\n"
           "> 1. — Sempre fui. E sempre soube. Não te quebrei porque você era meu irmão, mesmo quando esquecia disso.\n")
out = run("turn", "new", D, "--input", "1", "--type", "social.talk")
show("turn new: o 📌 e o 🫂 que o GM lê", "\n".join(ln for ln in out.splitlines() if ln.startswith(("📌", "🫂", "🧭")) or "npc_hugo" in ln))
t2 = last_turn()
MENU = ['— Amanhã, antes do sino, no pátio da estalagem. Traz a espada; o sangue a gente treina depois.',
        '— Então começa agora: me conta o que a mãe sabe e o que ela só desconfia.',
        '— Não me deve nada. Mas, se quer pagar, cuida do Otto e da Mila na estrada.',
        'Ficar calado com ele mais um pouco e depois mandá-lo dormir: o pai parte ao primeiro sino.',
        '— Me fala do primeiro dia em que você me viu treinar e achou que eu era fraco. Quero ouvir de você.']
sloppy = ['npc npc_hugo "Ri baixo, lembra do dia em que Dante tirou o cavalo dele do rio e diz que agora entende por que não se afogou" --uses K1230,K1231',
          'event social "Dante responde que sempre foi e sempre soube; Hugo lembra do rio" --actors pc_dante,npc_hugo --location loc_estalagem_porta_sul',
          menu(MENU)]
out = run("turn", "add", D, stdin="\n".join(sloppy))
show("turn add, primeiro lote (o GM inventa o rio; passa só com aviso e fica gravado)", out)
fixed = ['npc npc_hugo "Fica quieto; aceita a resposta e oferece, sem ser pedido, treinar com o irmão antes do sino" --uses K1230,K1231 --agent-state \'{"mood": "aliviado, sem jeito"}\'',
         'event social "Dante responde que sempre foi e sempre soube, e que não o quebrou por ser irmão; Hugo aceita e pede para treinar antes do sino" --actors pc_dante,npc_hugo --location loc_estalagem_porta_sul',
         menu(MENU)]
out = run("turn", "add", D, stdin="\n".join(fixed))
show("turn add, o lote corrigido reenviado (o caso do T000159: a saída agora diz que somou)", out)
show("turn reset", run("turn", "reset", D, t2))
r = turn(t2)
show("o turno depois do reset", json.dumps({k: r[k] for k in ("turn", "player_input", "intent", "events", "npc_decisions", "rolls")}, ensure_ascii=False))
head = next((ln for ln in out.splitlines() if ln.startswith("🧭")), "").replace("🧭 Cabeçalho: ", "")
narr = head + """

Dante não desviou os olhos.

— Sempre fui. E sempre soube. — A voz saiu baixa, sem peso nenhum, como quem diz que vai chover. — Não te quebrei porque você era meu irmão, mesmo quando esquecia disso.

Hugo ficou parado. A vela tremeu com o vento que entrava pela fresta da janela, e a sombra dele subiu e desceu na parede.

Pelo sangue não veio palavra. Veio primeiro um susto, depois uma coisa que afrouxou, como corda que alguém solta devagar.

Ele baixou a cabeça e riu sem som, um riso curto, de quem levou um golpe que esperava fazia anos e descobriu que não doía como pensava.

— Mesmo quando eu esquecia — repetiu. Passou o polegar pelo risco rosado do pulso. — Esqueci bastante.

Levantou-se, foi até a janela e ficou olhando a rua escura da Porta do Sul. Quando voltou a falar, foi de costas.

— O pai parte ao primeiro sino. — Uma pausa. — Antes disso, no pátio. Eu e você, de espada. Do jeito que eu queria te ver no chão. — Virou o rosto o bastante para Dante ver o canto da boca. — Só que dessa vez eu quero aprender."""
final = fixed + ["set scene.present pc_dante,npc_hugo",
                 "set scene.situation 'Quarto de Dante na Estalagem da Porta do Sul, noite do dia 19; Hugo, à janela, pediu para treinar de espada no pátio antes do primeiro sino'",
                 "set resolution 'Hugo aceita a resposta e pede para treinar antes do sino'",
                 narr_file("n2", narr)]
out = run("turn", "add", D, stdin="\n".join(final))
show("turn add depois do reset (lote inteiro, com a narração)", out)
show("apply", run("apply", D, t2))
r = turn(t2)
show("o turno aplicado: um evento e uma decisão", json.dumps({"events": len(r["events"]), "npc_decisions": len(r["npc_decisions"])}))
LOG.append("**Narração gravada:**\n\n" + r["narrative"] + "\n")
show("validate dante", run("validate", D))

(OUT / "transcript.md").write_text("# Simulação jogada da leva 40 (cópia da dante_silverhawk)\n\n" + "\n".join(LOG), encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
