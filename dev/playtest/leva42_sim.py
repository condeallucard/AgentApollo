"""Simulação jogada da leva 42 (achados do Grok Bot, dante_silverhawk T000174–T000195) numa CÓPIA ISOLADA da dante_silverhawk
(do branch mestre-grokbot): o DNA no recap e no turn new, a ficha do Ivo que acompanha a cena, o evento com alguém fora da
cena, a ordem aceita que vira objetivo e o lance 'avanço' pelo objetivo, a chegada só no saber, a errata dos atores do
E000264, o --initiative sem valor e o lembrete de turnos sem dado (como teria saído no T000187). O Dev é o GM pelos mesmos
comandos do Grok (turn new → check → turn add → apply).

Rodar: python dev/playtest/leva42_sim.py   → transcript em dev/playtest/leva42/transcript.md (o workspace real não é tocado)
A dante vem do 6561d89 (T000195, branch mestre-grokbot).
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
from unittest import mock

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

root = sandbox("leva42")
tar = subprocess.run(["git", "archive", "6561d89", "campaigns/dante_silverhawk"], cwd=REPO, capture_output=True, check=True).stdout
tarfile.open(fileobj=io.BytesIO(tar)).extractall(root)
OUT = REPO / "dev" / "playtest" / "leva42"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []
D = "dante_silverhawk"
CAMP = root / "campaigns" / D
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def run(*args: str, stdin: str | None = None) -> str:
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True, encoding="utf-8", env=ENV)
    return (r.stdout + r.stderr).strip()


def show(title: str, text: str) -> None:
    LOG.append(f"### {title}\n\n```\n{text}\n```\n")


def load(rel: str) -> dict:
    return json.loads((CAMP / rel).read_text(encoding="utf-8"))


def last_turn() -> str:
    return sorted(p.stem for p in (CAMP / "turns").glob("T*.json"))[-1]


def narr_file(name: str, text: str) -> str:
    f = root / f"{name}.md"
    f.write_text(text, encoding="utf-8")
    return f"set narrative --from {f.as_posix()}"


def menu(opts: list[str]) -> str:
    return "menu " + " ".join(shlex.quote(o) for o in opts)


def menu_txt(opts: list[str]) -> str:
    return "\n".join(f"{i}. {o}" for i, o in enumerate(opts, 1)) + "\n6. Outra ação (descreva)"


def header(out: str) -> str:
    return next((ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("🧭")), "")


def lines(out: str, *marks: str) -> str:
    return "\n".join(ln for ln in out.splitlines() if ln.startswith(marks) or any(m in ln for m in marks if len(m) > 3)) or "(nenhum)"


def engine_py(code: str) -> str:
    """Lê o estado da cópia pelo próprio engine (somente leitura)."""
    r = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, encoding="utf-8",
                       env={**ENV, "RPG_ROOT": str(root)})
    return (r.stdout + r.stderr).strip()


AVANCO = """
import sys; sys.path.insert(0, '.')
from engine.campaign import Campaign
from engine.world import initiative_moves
c = Campaign.open('dante_silverhawk')
for n in ('npc_otto', 'npc_mila', 'npc_hugo', 'npc_clara'):
    st = c.load(f'agent_state/{n}.json', {})
    cited = {str(m): t['turn'] for t in (c.load(r) for r in c.listdir('turns')) for d in t.get('npc_decisions') or []
             if d.get('npc') == n for m in d.get('motive') or []}
    print(f"{n}: objetivos (última decisão que o citou): " + ', '.join(f"{g['id']} {cited.get(g['id'], 'nunca')}" for g in st.get('goals') or []))
    old = st['intentions'][0] if st.get('intentions') else '—'
    print(f"{n}: antes da leva: 'avança o próprio plano: {old} (motivo: i1)'")
    print(f"{' ' * len(n)}  agora: '" + dict(initiative_moves(c, n))['avanco'].split(';')[0] + "'")
"""

# ================================================================ 0. como o Grok deixou
LOG.append("## 0. A cópia como o Grok a deixou (T000195)\n")
rec = run("recap", D)
show("recap: o DNA da mesa agora vem inteiro (achado 3; aqui, o começo)",
     "\n".join(rec.split("🎬 DNA da narração", 1)[1].splitlines()[:9]).join(["🎬 DNA da narração", "\n   …"]))
show("validate antes (a ficha do Ivo em Wishiru, com ele no jantar do Solar)", lines(run("validate", D), "SCENE_LOCATION_MISMATCH", "✅", "❌"))
show("o lance 'avanço' da iniciativa de quem recebeu a ordem do Rei (achado 1)", engine_py(AVANCO))
STREAK = """
import sys; sys.path.insert(0, '.')
from unittest import mock
from engine.campaign import Campaign
from engine.turns import rollless_streak
c = Campaign.open('dante_silverhawk')
everything = c.listdir('turns')
for upto in ('T000179', 'T000180', 'T000186', 'T000192', 'T000195'):
    with mock.patch.object(c, 'listdir', return_value=[r for r in everything if r <= f'turns/{upto}.json']):
        n = rollless_streak(c)
    print(f"turn new depois do {upto}: {n} turnos de jogo sem dado" + (" → 🎲 lembrete" if n and n % 6 == 0 else ""))
"""
show("achado 4: o contador como teria saído na dante (a sequência de 13 do T000174 ao T000192)", engine_py(STREAK))

# ================================================================ 1. opção 2: ler o Ivo de volta (Intuição)
LOG.append("## 1. O jogador escolhe a opção 2\n\n> 2. Ler o Mestre Ivo de volta (Intuição): o que ele guardou do rosto do pai\n")
out = run("turn", "new", D, "--input", "2", "--type", "social.read")
show("turn new: o que o GM lê (🧭, 🎬 do DNA; sem 🎲 de lembrete: o T000195 rolou)",
     "\n".join(ln for ln in out.splitlines() if ln.startswith(("🧭", "🎬", "🎲", "🏠"))))
tA = last_turn()
chk = run("check", D, "--actor", "pc_dante", "--skill", "intuicao", "--vs", "npc_ivo", "--purpose",
          "Dante lê o que Mestre Ivo guardou do rosto de Edric", "--turn", tA)
show("check: Intuição do Dante contra Ivo", chk)
roll_line = next(ln for ln in chk.splitlines() if ln.startswith("🎲"))
won = load(f"turns/{tA}.json")["rolls"][-1]["degree"] != "failure"
MENU1 = ["— Clara, uma palavra na galeria, antes de eu subir.",
         "Erguer o cálice para Ivo, só para ele, e deixar que ele entenda que foi lido",
         "Pelo sangue, a Otto: *O mago dos Goldhart escreve hoje à noite. Quero saber a quem.*",
         "Levantar da mesa, dar boa-noite a todos e chamar Greta e Hugo ao quarto",
         "— Mestre Ivo, amanhã o senhor fica perto da Clara. Gente da estrada não escolhe a quem pergunta."]
ivo_read = ("o mago não acredita em 'gente da estrada': vai escrever hoje mesmo a quem o mandou medir a mana de Dante, e a visita "
            "de amanhã entrou na carta") if won else "o rosto do mago é parede lisa; o que ele guardou, guardou bem"
pieces = [f'know pc_dante "No fim do jantar do dia 25, li Mestre Ivo: {ivo_read}" --about npc_ivo --source deduced --label leitura',
          'npc npc_ivo "Sente o olhar do terceiro filho e não o devolve: corta a pera em quatro, devagar, e decide escrever esta '
          'noite" --uses K1519 --motive G1 --agent-state \'{"mood": "atento, medido", "intentions": ["Escrever ainda hoje a quem '
          'o mandou", "Servir a Clara"]}\'',
          'event social "No fim do jantar, Dante lê Mestre Ivo por cima da mesa; o mago corta a pera devagar e não devolve o olhar" '
          '--actors pc_dante,npc_ivo --location loc_solar_silverhawk --importance 3',
          menu(MENU1),
          "set scene.situation 'Fim do jantar do dia 25 no salão: Dante leu Mestre Ivo; as peras cozidas na mesa; a seguir, Greta "
          "e Hugo no quarto'",
          "set resolution 'Dante lê Ivo pela Intuição'",
          "set time.advance_minutes 10"]
show("turn add, os pedaços", run("turn", "add", D, stdin="\n".join(pieces)))
BODY = """Dante não procurou o mago. Deixou os olhos irem de Clara, que ainda enrolava a fita azul no dedo, para o prato de peras, e do prato para as costas da cadeira dela, onde Mestre Ivo estava de pé desde a sopa, as mãos cruzadas na frente da túnica cinza-azulada, o anel de safira parado.

{roll}

{read}

Na ponta da mesa, Edric pediu mais vinho. Hugo contava a Leon, alto demais, o preço que Clara tinha arrancado do mercador de fitas, e Leon empurrava os óculos antes de discordar da conta. Greta não comia. Isolde comia devagar, olhando a enteada que não era enteada com o canto do olho.

Na lareira apagada, Aden inclinou a cabeça um dedo, como quem ouve uma conversa no quarto ao lado."""
READ_OK = """Ivo cortou a pera em quatro. Devagar, a faca de prata entrando e saindo sem raspar o prato, e foi nessa lentidão que Dante leu o que o velho não deixava subir ao rosto. O mago não tinha engolido a "gente da estrada" do visconde. Tinha visto o pai e o filho saberem a mesma coisa sem combinar, e um homem que mede mana para os outros não deixa isso sem carta. Ivo ia escrever. Hoje. E a visita de amanhã estava na primeira linha.

O mago levantou os olhos, achou os de Dante esperando por ele e os baixou de novo para a pera. Não foi susto. Foi o gesto de quem fecha um livro quando alguém lê por cima do ombro."""
READ_NO = """Ivo cortou a pera em quatro, devagar, e o rosto dele ficou exatamente onde estava. Nem a faca, nem o anel, nem a respiração deram nada. O que o mago tinha guardado, tinha guardado como guarda uma fórmula: inteiro, e longe da mesa."""
narr1 = header(out) + "\n\n" + BODY.format(roll=roll_line, read=READ_OK if won else READ_NO) + "\n\n" + menu_txt(MENU1)
show("turn add, a narração", lines(run("turn", "add", D, stdin=narr_file("a1", narr1)), "✅", "❌", "pendente", "⚠️"))
res = run("apply", D, tA, "--json")
data = json.loads(res)
show("apply (a ficha do Ivo acompanha a cena: SCENE_MOVED)",
     f"ok={data['ok']}\n" + "\n".join(f"[{w['code']}] {w['message']}" for w in data["warnings"]))
LOG.append("**Narração gravada:**\n\n" + load(f"turns/{tA}.json")["narrative"] + "\n")
show("depois", f"npc_ivo.location = {load('entities/characters/npc_ivo.json')['location']}\n"
               + lines(run("validate", D), "SCENE_LOCATION_MISMATCH", "✅", "❌"))

# ================================================================ 2. opção 1: a galeria com Clara
LOG.append("## 2. O jogador escolhe a opção 1 e diz o resto\n\n> 1. — Clara, uma palavra na galeria, antes de eu subir. "
           "(Na galeria:) Amanhã, quando o criado do Ansgar bater no portão, fique na janela de cima. Quero os seus olhos de "
           "mercadora no rosto dele. Depois me conta.\n")
INPUT2 = ("1. Na galeria: — Amanhã, quando o criado do Ansgar bater no portão, fique na janela de cima. Quero os seus olhos de "
          "mercadora no rosto dele. Depois me conta.")
out = run("turn", "new", D, "--input", INPUT2, "--type", "social.talk")
tB = last_turn()
clara = load("agent_state/npc_clara.json")
gid = f"G{1 + max(int(g['id'][1:]) for g in clara['goals'])}"
ORDER = ("Dante me pediu, a sós na galeria, na noite do dia 25: amanhã, quando o criado de Ansgar bater no portão, ficar na "
         "janela de cima e ler o rosto dele com olhos de mercadora, e contar só a ele")
MENU2 = ["— Combinado. E a resposta de hoje, amanhã à noite, no mesmo lugar.",
         "Tomar a mão dela e beijar os dedos, sem pressa, antes de soltar",
         "— O mensageiro do seu pai: quando chegar, quero ler a carta com você.",
         "Deixá-la na galeria e subir ao quarto, onde Greta e Hugo esperam",
         "Pelo sangue, a Mila: *A senhorita Goldhart fica na janela de cima amanhã. Ninguém a tira de lá.*"]
base = [f'know npc_clara "{ORDER}" --about pc_dante,npc_ansgar_rhein --source told --via pc_dante --secret --label ordem',
        f'op append agent_state/npc_clara goals \'{{"id": "{gid}", "text": "Ordem de Dante (dia 25): na manhã do dia 26, da janela '
        f'de cima, ler o rosto do criado de Ansgar e contar só a Dante", "priority": 4, "status": "active"}}\' --by npc:npc_clara',
        f'npc npc_clara "Aceita, e cobra: lê o criado amanhã da janela de cima, e quer a resposta de hoje em troca; conta que o '
        f'mensageiro do pai chega de Wishiru em poucos dias com o preço da lã" --uses @ordem --motive {gid} --agent-state '
        f'\'{{"mood": "divertida, atenta"}}\'',
        'know pc_dante "Clara disse na galeria que o mensageiro do pai dela chega de Wishiru em poucos dias com o preço da lã dos '
        'Goldhart" --about npc_clara --source told --via npc_clara',
        menu(MENU2),
        "set scene.present pc_dante,npc_clara,npc_aden",
        "set scene.situation 'Galeria do Solar, noite do dia 25, depois do jantar: Clara aceitou ler o criado de Ansgar amanhã "
        "da janela de cima e cobra a resposta de hoje; o mensageiro dos Goldhart vem de Wishiru em poucos dias'",
        "set resolution 'Clara aceita a ordem e cobra o preço'",
        "set time.advance_minutes 15"]
wrong = ('event social "Na galeria, Dante pede a Clara que leia amanhã o rosto do criado de Ansgar; Clara aceita e cobra a resposta '
         'de hoje" --actors pc_dante,npc_clara --witnesses npc_anselm --location loc_solar_silverhawk --importance 5')
show("turn add com o erro do T000190: o padre Anselm (na capela, fora da cena) como testemunha do segredo",
     lines(run("turn", "add", D, stdin="\n".join(base + [wrong])), "EVENT_OUTSIDE_SCENE", "ARRIVAL_UNSCHEDULED", "✅", "❌"))
fix = ["set events[0].witnesses []",
       "op append relationships/npc_clara edges '{\"to\": \"npc_ansgar_rhein\", \"bond\": 0, \"attitude\": \"cold\", \"wants\": "
       "\"Saber quem paga o escrivão e por que pergunta por ele\", \"history\": [\"T000197: Dante lhe pede que leia o criado dele\"]}' "
       "--by npc:npc_clara",
       f'schedule +3 "O mensageiro dos Goldhart chega de Wishiru ao Solar Silverhawk com a carta do pai de Clara e o preço da lã" '
       f'--at tarde --actors npc_clara --location loc_solar_silverhawk --agenda']
show("o GM corrige: o padre sai do evento (passou longe, na capela), o laço com Ansgar e a chegada vira agendado",
     lines(run("turn", "add", D, stdin="\n".join(fix)), "EVENT_OUTSIDE_SCENE", "ARRIVAL_UNSCHEDULED", "✅", "❌", "pendente"))
narr2 = header(out) + """

A galeria do Solar ficava fria depois do jantar. As tochas do salão chegavam ali só como uma faixa alaranjada no chão de pedra, e as janelas altas davam para o pátio escuro, onde o muro novo cortava as estrelas ao meio.

Clara veio meio passo atrás dele e parou quando ele parou, as mãos juntas na frente do vestido verde, a fita azul ainda enrolada num dedo.

— Amanhã — disse Dante —, quando o criado do Ansgar bater no portão, fique na janela de cima. Quero os seus olhos de mercadora no rosto dele. Depois me conta.

Ela não respondeu logo. Olhou o pátio pela janela, como quem já mede de onde se vê melhor o portão, e Dante viu os lábios dela se mexerem sem som: alguma conta, feita de cabeça.

— Um homem que pergunta por um escrivão desaparecido — disse Clara, por fim — olha primeiro para as mãos de quem abre, depois para o pátio, e só no fim para o rosto. Eu olho para os sapatos dele. Sapato diz de onde a pessoa saiu e quanto pagaram para ela vir. — Virou-se para ele. — Faço. E cobro. A resposta de hoje, a do Hugo, amanhã à noite. Não depois de amanhã.

Dante sorriu, sem mostrar os dentes.

— Amanhã à noite.

— Ótimo. — A fita azul deu mais uma volta no dedo. — E já que estamos trocando: o mensageiro do meu pai sai de Wishiru com a carta da lã. Chega em poucos dias. Eu queria que o senhor soubesse por mim, antes de saber pela cozinha.

Atrás dela, encostado no batente da porta do salão, Aden abriu os olhos fechados um instante, só para a galeria, e voltou a fechá-los.

""" + menu_txt(MENU2)
show("turn add, a narração", lines(run("turn", "add", D, stdin=narr_file("b1", narr2)), "✅", "❌", "pendente", "⚠️"))
res = json.loads(run("apply", D, tB, "--json"))
show("apply", f"ok={res['ok']}\n" + "\n".join(f"[{w['code']}] {w['message']}" for w in res["warnings"]))
LOG.append("**Narração gravada:**\n\n" + load(f"turns/{tB}.json")["narrative"] + "\n")
show("depois: a ordem é objetivo de Clara, e o mensageiro está agendado",
     json.dumps([g for g in load("agent_state/npc_clara.json")["goals"] if g["id"] == gid], ensure_ascii=False, indent=1) + "\n"
     + json.dumps([s for s in load("agent_state/world.json")["scheduled"] if "carta do pai de Clara" in s.get("description", "")],
                  ensure_ascii=False, indent=1))
show("o lance 'avanço' depois (Clara: a ordem andou neste turno, então vem o objetivo parado há mais tempo)", engine_py(AVANCO))

# ================================================================ 3. a errata dos atores do E000264 (o resto do retcon do T000194)
LOG.append("## 3. Turno de mesa: tirar Clara dos atores do E000264 (o K dela o Grok já retirou no T000194)\n")
out = run("turn", "new", D, "--type", "meta.retcon")
tC = last_turn()
amend = [{"event": "E000264", "field": "actors", "value": ["pc_dante", "npc_greta", "npc_hugo"],
          "reason": "retcon:T000194 — Clara estava no pátio, fora da sala de costura (achado do Grok Bot)"}]
show("turn add + apply", run("turn", "add", D, stdin="\n".join([
    f"set event_amend --from {(lambda f: (f.write_text(json.dumps(amend, ensure_ascii=False), encoding='utf-8'), f.as_posix())[1])(root / 'amend.json')}",
    "set resolution 'errata dos atores do E000264'"])) + "\n" + run("apply", D, tC))
ev = next(e for p in (CAMP / "events").glob("S*.json") for e in json.loads(p.read_text(encoding="utf-8"))["events"] if e.get("id") == "E000264")
show("E000264 no ledger", json.dumps({k: ev.get(k) for k in ("actors", "amended")}, ensure_ascii=False, indent=1))

# ================================================================ 4. --initiative com valor (T000195)
LOG.append("## 4. O erro do T000195: `--initiative false`\n")
out = run("turn", "new", D, "--input", "4", "--type", "social.talk")
show("turn add com --initiative false", run("turn", "add", D, stdin='npc npc_mila "Fica na porta" --initiative false'))
show("a ajuda do turn add", "\n".join(ln for ln in run("turn", "add", "--help").splitlines() if "npc <id>" in ln or "sinais" in ln))
run("turn", "discard", D, last_turn())

(OUT / "transcript.md").write_text("# Simulação jogada da leva 42 (dante_silverhawk, cópia do T000195)\n\n" + "\n".join(LOG), encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
