"""Simulação jogada da leva 39 (achados do Grok Bot, dante_silverhawk T000111–T000146) em CÓPIAS ISOLADAS da klein_caelwyn
(o menu em aberto do dia 18) e da dante_silverhawk (do branch mestre-grokbot): a recusa do turno sem narração, a agenda pelo
dia da estação, o lembrete 👁️ quando um NPC lê alguém com o PC ao lado, a peça travel com a coluna e o SCENE_STALE.
O Dev é o GM pelos mesmos comandos do SESSÃO (turn new → turn add → apply).

Rodar: python dev/playtest/leva39_sim.py   → transcript em dev/playtest/leva39/transcript.md (o workspace real não é tocado)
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

root = sandbox("leva39")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
tar = subprocess.run(["git", "archive", "origin/mestre-grokbot", "campaigns/dante_silverhawk"], cwd=REPO, capture_output=True, check=True).stdout
tarfile.open(fileobj=io.BytesIO(tar)).extractall(root)
OUT = REPO / "dev" / "playtest" / "leva39"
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
    f = root / f"{name}.md"
    f.write_text(text, encoding="utf-8")
    return f"set narrative --from {f.as_posix()}"


def last_turn(c: str) -> str:
    return sorted(p.stem for p in (root / "campaigns" / c / "turns").glob("T*.json"))[-1]


def narrative(c: str, tid: str) -> str:
    return json.loads((root / "campaigns" / c / "turns" / f"{tid}.json").read_text(encoding="utf-8"))["narrative"]


def line_of(text: str, mark: str) -> str:
    return next((ln for ln in text.splitlines() if mark in ln), "")


def menu(opts: list[str]) -> str:
    return "menu " + " ".join(f"'{o}'" for o in opts)


# ================================================================ klein: o menu em aberto do dia 18
K = "klein_caelwyn"
LOG.append("## klein_caelwyn — o jogador escolhe a opção 1\n\n> 1. Pegar um doce de mel do prato e ir com o pajem agora: "
           "\"Vamos. Você come no caminho? Não? Então eu como os dois.\"\n")
out = run("turn", "new", K, "--input", "1", "--type", "social.talk")
show("turn new (só a primeira linha)", out.splitlines()[0])
t1 = last_turn(K)
roll = run("check", K, "--actor", "npc_osric", "--skill", "intuicao", "--dc", "vs:comum", "--turn", t1,
           "--purpose", "Osric mede o pajem: o recado do conde em silêncio cheira a coisa que a casa não deve saber")
show("check de Osric lendo o pajem, com Klein no quarto (o 👁️ é o achado do T000142)", roll)
MENU1 = ['Descer comendo os dois doces, e no portão perguntar ao pajem se o conde dormiu esta noite.',
         'Ler o pajem com os Seis Olhos antes de sair, como Osric está fazendo.',
         'A Osric, da porta: "Se perguntarem, fui ver o nascer do sol. É verdade: vou ver no caminho."',
         'Ir pelo telhado até a porta norte, deixando o pajem seguir pela rua.',
         'Pedir ao pajem que repita o recado palavra por palavra, devagar.']
p1 = ['event social "Klein aceita o chamado do conde e sai com o pajem, dois doces de mel na mão; o pajem traz também o pedido de um relato no dia 20" --witnesses npc_osric',
      'schedule 20 "Ulrich espera de Klein o relato da revista da porta norte" --at manhã --agenda --actors npc_ulrich',
      "set resolution 'Klein sai com o pajem; o conde quer o relato no dia 20 de manhã'", "set time.advance_minutes 10",
      "set scene.situation 'Alvorada do dia 18; Klein desce a escada do solar com o pajem do conde, Osric fica no patamar'",
      "set scene.time_label 'alvorada do dia 18, escada do solar'",  # o rótulo velho do T000226 (dia 17) o TIME_LABEL_CLOCK já acusava
      menu(MENU1)]
out = run("turn", "add", K, stdin="\n".join(p1))
show("turn add, primeiro lote sem a narração (pendente, não recusado; o SCH sai por extenso)", gm_lines(out))
head = line_of(out, "🧭 Cabeçalho:").replace("🧭 Cabeçalho: ", "")
show("apply antes da narração (o caso do T000145: agora não sela)", run("apply", K, t1))
dice = line_of(roll, "🎲")
prov = line_of(roll, "⚙️")
narr1 = f"""{head}

Klein pega dois doces de mel pelo guardanapo, um em cada mão, e passa pelo pajem na porta.

— Vamos. — Ele ergue um dos doces na direção do menino. — Você come no caminho?

O pajem faz que não com a cabeça, as mãos coladas na costura da libré.

— Não? — Klein morde o primeiro. — Então eu como os dois.

No patamar, Osric não sai do lugar. Os olhos dele vão do rosto do menino às mãos, e das mãos à porta.
{dice}
{prov}
Osric deixa passar. O que viu, guarda para si: o menino tem pressa demais para quem só leva um recado.

Na escada de serviço o pajem fala baixo, olhando os degraus: o conde também quer ouvir, no dia 20 de manhã, o que a revista da porta norte mostrou. Lá embaixo, o pátio ainda está cinza, e o portão, entreaberto do jeito que o menino deixou."""
out = run("turn", "add", K, stdin=narr_file("k1", narr1))
show("turn add com a narração (a auditoria roda antes do selo)", gm_lines(out))
show("apply", run("apply", K, t1))
LOG.append("**Narração gravada:**\n\n" + narrative(K, t1) + "\n")
show("validate klein", run("validate", K))

# ================================================================ dante: a viagem com a coluna (o caso do T000123–T000129)
D = "dante_silverhawk"
START = json.loads((root / "campaigns" / D / "entities" / "characters" / "pc_dante.json").read_text(encoding="utf-8"))["location"]
LOG.append("## dante_silverhawk — viagem de volta ao Solar com a coluna (o caso do T000123–T000129)\n\n"
           "> 6. Voltar ao Solar com a coluna do pai, Otto, Mila e Bastien junto; nas paradas, Otto treina vento e Mila barreira.\n")
out = run("turn", "new", D, "--input", "6. Voltar ao Solar com a coluna do pai, Otto, Mila e Bastien junto", "--type", "travel")
show("turn new (só a primeira linha)", out.splitlines()[0])
t2 = last_turn(D)
MENU2 = ['Subir à torre do Solar e olhar a estrada por onde vieram, contando as carroças.',
         'Chamar Otto e Mila ao pátio para medir quanto o treino da estrada rendeu.',
         'Ir ao gabinete do pai antes da ceia e falar do Ansgar.',
         'Levar Bastien à adega, longe dos criados, e perguntar o que ele ouviu em Wishiru.',
         'Descansar: banho, ceia e cama, sem falar com ninguém hoje.']
narr2 = """A coluna sai pela Porta do Sul com a primeira luz e leva quatro dias de estrada até o Solar.

No primeiro dia, nada além de lama e o rangido dos eixos. Nas paradas do segundo e do terceiro, Otto corre de um lado a outro do acampamento atrás de um vento que ainda não obedece, e Mila fecha e abre a barreira em volta da fogueira até as mãos tremerem. No quarto dia o Solar aparece no alto do morro, com a bandeira de prata pendurada sem vento."""
p2 = ["travel loc_solar_silverhawk --party npc_edric,npc_hugo,npc_otto,npc_mila,npc_bastien,npc_ivo --days 4 --hours 6 --world-pace --mode estrada",
      'event travel "A coluna Silverhawk volta de Wishiru ao Solar em quatro dias de estrada" --witnesses npc_edric,npc_hugo,npc_otto,npc_mila,npc_bastien,npc_ivo',
      "set resolution 'quatro dias de estrada no passo da coluna; chegam ao Solar no fim da tarde'",
      menu(MENU2), narr_file("d1", narr2)]
out = run("turn", "add", D, stdin="\n".join(p2))
show("turn add (o GM esqueceu o rótulo e a situação da cena: SCENE_STALE antes do apply)", gm_lines(out))
fix = ["set scene.time_label 'fim da tarde do dia 23, pátio do Solar'",
       "set scene.situation 'Fim da tarde do dia 23 da primavera; a coluna acaba de entrar no pátio do Solar Silverhawk vinda de Wishiru'"]
out = run("turn", "add", D, stdin="\n".join(fix))
show("turn add (o GM regrava a cena)", gm_lines(out))
show("apply (um tick só para os quatro dias)", run("apply", D, t2))
loc = json.loads((root / "campaigns" / D / "world" / "locations" / f"{START}.json").read_text(encoding="utf-8"))
show("a rota que ficou gravada no local de partida", json.dumps(loc.get("routes"), ensure_ascii=False))
show("status depois da viagem", run("status", D).splitlines()[0])

LOG.append("## dante_silverhawk — Dante volta sozinho a Wishiru (rota gravada, ritmo do PC)\n\n"
           "> 6. Pegar o melhor cavalo e voltar sozinho a Wishiru para encontrar o Ansgar antes dele.\n")
run("turn", "new", D, "--input", "6. Pegar o melhor cavalo e voltar sozinho a Wishiru", "--type", "travel")
t3 = last_turn(D)
narr3 = """Dante sai antes do sol num cavalo da cavalariça, sem escolta e sem a coluna. Sozinho, a estrada encolhe: o que a coluna levou quatro dias para vencer passa debaixo dos cascos numa jornada só.

Quando a noite fecha, as muralhas de Wishiru já estão à frente, e a lanterna da Porta do Sul balança no gancho como na manhã em que ele partiu."""
p3 = [f"travel {START} --hours 3", "set resolution 'Dante volta sozinho; a estrada no ritmo dele'",
      "set scene.time_label 'noite do dia 24, Porta do Sul de Wishiru'",
      "set scene.situation 'Noite do dia 24; Dante chega sozinho à Porta do Sul de Wishiru'",
      menu(['Procurar pouso na Estalagem da Porta do Sul.', 'Ir direto ao castelo pedir audiência.',
            'Rondar a casa do Ansgar pelo telhado.', 'Perguntar ao guarda da porta quem entrou hoje.',
            'Dormir na estrebaria e esperar o dia.']), narr_file("d2", narr3)]
out = run("turn", "add", D, stdin="\n".join(p3))
show("turn add (sem --days: a rota de volta; travel 'reduzido' = 4 × 0,25 = 1 dia)", gm_lines(out))
show("apply", run("apply", D, t3))
show("validate dante", run("validate", D))

(OUT / "transcript.md").write_text("# Simulação jogada da leva 39 (cópias da klein_caelwyn e da dante_silverhawk)\n\n" + "\n".join(LOG),
                                   encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
