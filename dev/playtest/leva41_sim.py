"""Simulação jogada da leva 41 (achados do Grok Bot, dante_silverhawk T000162–T000188) numa CÓPIA ISOLADA da dante_silverhawk
(do branch mestre-grokbot): o 📜 e o 🗣️ do turn new, o rótulo de hora velho refeito, a rolagem sem 🔮 recusada, a deriva de língua,
o know --label, a decisão de Aden contando como aparição, o Fragmento pelo linhagem.py fragmento, o skip com --training e o
NPC_UNARMED. O Dev é o GM pelos mesmos comandos do Grok (turn new → turn add → apply).

Rodar: python dev/playtest/leva41_sim.py   → transcript em dev/playtest/leva41/transcript.md (o workspace real não é tocado)
A dante vem do 91ea3e0 (T000188) e o linhagem.py do aa7d4b1 (branch mestre-grokbot).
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

root = sandbox("leva41")
# a dante como estava no T000188 (91ea3e0) e o linhagem.py com o fragmento (aa7d4b1): o Grok segue jogando no branch
tar = subprocess.run(["git", "archive", "91ea3e0", "campaigns/dante_silverhawk"], cwd=REPO, capture_output=True, check=True).stdout
tarfile.open(fileobj=io.BytesIO(tar)).extractall(root)
(root / "campaigns/dante_silverhawk/gm/tools/linhagem.py").write_bytes(subprocess.run(
    ["git", "show", "aa7d4b1:campaigns/dante_silverhawk/gm/tools/linhagem.py"], cwd=REPO, capture_output=True, check=True).stdout)
OUT = REPO / "dev" / "playtest" / "leva41"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []
D = "dante_silverhawk"
CAMP = root / "campaigns" / D
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def run(*args: str, stdin: str | None = None) -> str:
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True, encoding="utf-8", env=ENV)
    return (r.stdout + r.stderr).strip()


def linhagem(*args: str) -> str:
    r = subprocess.run([sys.executable, str(CAMP / "gm/tools/linhagem.py"), *args], cwd=root, capture_output=True, text=True, encoding="utf-8", env=ENV)
    return r.stdout.strip() + ("\n" + r.stderr.strip() if r.stderr.strip() else "")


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


def header(out: str) -> str:
    return next((ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("🧭")), "")


def warns(out: str, *codes: str) -> str:
    return "\n".join(ln for ln in out.splitlines() if any(c in ln for c in codes)) or "(nenhum)"


# ================================================================ 0. como o Grok deixou
LOG.append("## 0. A cópia como o Grok a deixou (T000188)\n")
show("scene.time_label (o T000179/T000187: o rótulo velho do dia 24)", load("scene.json")["time_label"] + f"  ·  relógio: dia "
     f"{load('world/clock.json')['day']}, {load('world/clock.json')['minute'] // 60:02d}:{load('world/clock.json')['minute'] % 60:02d}")
show("validate antes", warns(run("validate", D), "TIME_LABEL_CLOCK", "PATRON_SILENT", "PATRON_STINGY", "NPC_UNARMED", "✅", "❌"))

# ================================================================ 1. a oferta a Greta (opção 5 do menu em aberto)
LOG.append("## 1. O jogador escolhe a opção 5\n\n> 5. — A senhora quer saber mesmo? Só existe um jeito de saber de verdade, e é o mesmo que o Hugo atravessou.\n")
out = run("turn", "new", D, "--input", "5", "--type", "social.talk")
show("turn new: o 📌, o 📜 e o 🗣️ que o GM lê (T000181: a Fala do Rei esquecida; T000176: a deriva)",
     "\n".join(ln for ln in out.splitlines() if ln.startswith(("🧭", "📌", "📜", "🗣️"))))
tA = last_turn()
show("oráculo (onde está o NPC é fato do mundo)", run("oracle", D, "--likelihood", "improvavel", "--question",
     "Hugo e Clara já voltaram da vila para o Solar?", "--why", "saíram depois do desjejum para um passeio pago; é quase meio-dia",
     "--thread", "thread_sucessao", "--turn", tA))
orc = load(f"turns/{tA}.json")["oracle"][0]
line = f"🔮 Oráculo (improvável): Hugo e Clara já voltaram da vila? → d100 = {orc['roll']} → {orc['answer']}"
MENU1 = ["— Dói, mas passa. O Hugo aguentou acordado. A senhora quer agora, ou depois de falar com ele?",
         "Estender a mão aberta para ela, sem dizer nada, e esperar.",
         "— Antes, uma coisa: o Edric não sabe. Se a senhora entrar, guarda isso dele até eu contar.",
         "Pelo sangue, a Hugo: *Tua mãe quer atravessar. Vem.* E esperar ele subir a torre.",
         "— Pensa até a ceia. Sim dito com medo não vale nada para mim."]
pieces = ['know npc_greta "Dante ofereceu a mim o mesmo caminho que Hugo atravessou, para eu saber de verdade o que ele é" --about pc_dante,npc_hugo --source told --via pc_dante --label greta1',
          'npc npc_greta "Não recua: pergunta se dói e se Hugo escolheu de olhos abertos; diz que quer saber, e que vai saber hoje" --uses @greta1,K1437,K1448 --agent-state \'{"mood": "com medo, decidida"}\'',
          'npc npc_aden "Fica ao lado do filho, calado; quando Greta pergunta se dói, deixa a sombra de Dante parada um batimento" --motive plano',
          'event social "Na sala de costura, Dante oferece a Greta o mesmo caminho que Hugo atravessou; ela pergunta se dói e diz que quer saber hoje" --actors pc_dante,npc_greta --location loc_solar_silverhawk',
          menu(MENU1),
          "set scene.present pc_dante,npc_greta,npc_aden",
          "set scene.situation 'Sala de costura de Greta, fim da manhã do dia 25, porta trancada: Dante ofereceu o mesmo caminho de Hugo; Greta perguntou se dói e disse que quer saber hoje'",
          "set resolution 'Greta aceita ouvir o preço e diz que quer saber hoje'",
          "set time.advance_minutes 10"]
show("turn add, os pedaços (o know com --label e o npc com @greta1, sem contar os know)", run("turn", "add", D, stdin="\n".join(pieces)))
head = header(out)
BODY = """Dante não se mexeu do lugar. Deixou a pergunta dela assentar na sala inteira, entre os carretéis e o manequim de vime com meia manga alfinetada.

— A senhora quer saber mesmo? — disse, sem levantar a voz. — Só existe um jeito de saber de verdade. E é o mesmo que o Hugo atravessou.

Greta {verbo} como quem mede um poço antes de descer. O medo continuava ali, por baixo do queixo erguido; não foi embora. Só mudou de lugar.

{janela}

— Dói? — perguntou. E logo, antes que ele respondesse: — Ele escolheu? De olhos abertos?

A sombra de Dante, comprida no assoalho, ficou parada um batimento enquanto a dela tremia com a chama da lamparina. Greta viu. Não disse nada sobre isso.

— Então eu quero saber. — As mãos soltaram a saia. — Hoje. Não amanhã, não depois de pensar. Eu passei dezoito anos pensando e olha onde isso me deixou."""
BACK = "Lá embaixo, no pátio, ouviu-se o casco de um cavalo na pedra e a risada de Clara subindo pela torre."
AWAY = "Pela janela estreita, o pátio lá embaixo seguia vazio; Hugo e a moça Goldhart ainda estavam na vila."
JANELA = {"SIM": BACK, "SIM, e": BACK + " Hugo ficou com ela no pomar, longe da torre.",
          "SIM, mas": BACK + " E logo os passos de Hugo na escada da torre, de dois em dois degraus, chamando pela mãe.",
          "NÃO": AWAY, "NÃO, e": AWAY + " O sino da vila nem tinha batido o meio-dia direito.",
          "NÃO, mas": AWAY + " Mas o cavalariço já selava outro cavalo no portão: alguém tinha mandado buscá-los."}[orc["answer"]]
JANELA += " Greta virou o rosto para a janela, só um instante, e voltou."
MENU_TXT = "\n".join(f"{i}. {o}" for i, o in enumerate(MENU1, 1)) + "\n6. Outra ação (descreva)"
drift = head + "\n\n" + BODY.format(verbo="ficou a olhar para ele", janela=JANELA) + "\n\n" + MENU_TXT
show("turn add, a narração sem a linha 🔮 (T000177): recusada", run("turn", "add", D, stdin=narr_file("a1", drift)))
drift_rolled = drift.replace(JANELA, line + "\n\n" + JANELA)
show("turn add, com a 🔮 e ainda com 'a olhar' (T000176): passa com o aviso LANGUAGE", warns(run("turn", "add", D, stdin=narr_file("a2", drift_rolled)), "LANGUAGE", "NARRATION", "✅", "❌", "pendente"))
good = head + "\n\n" + BODY.format(verbo="ficou olhando para ele", janela=line + "\n\n" + JANELA) + "\n\n" + MENU_TXT
show("turn add, a narração corrigida", warns(run("turn", "add", D, stdin=narr_file("a3", good)), "LANGUAGE", "NARRATION", "✅", "❌", "pendente", "somados"))
show("apply", run("apply", D, tA))
LOG.append("**Narração gravada:**\n\n" + load(f"turns/{tA}.json")["narrative"] + "\n")
show("depois: rótulo de hora refeito pelo relógio, e a aparição de Aden (decidiu em cena)",
     f"scene.time_label = {load('scene.json')['time_label']}\nnpc_aden.last_appearance_turn = {load('agent_state/npc_aden.json').get('last_appearance_turn')}"
     f"\nnpc_greta.uses_knowledge = {load(f'turns/{tA}.json')['npc_decisions'][0]['uses_knowledge']}")
show("validate", warns(run("validate", D), "TIME_LABEL_CLOCK", "PATRON_SILENT", "PATRON_STINGY", "✅", "❌"))

# ================================================================ 2. o Fragmento a Greta pelo linhagem.py
LOG.append("## 2. O jogador escolhe a opção 2\n\n> 2. Estender a mão aberta para ela, sem dizer nada, e esperar.\n")
out = run("turn", "new", D, "--input", "2", "--type", "social.bond")
tB = last_turn()
draft = linhagem("fragmento", "npc_greta", "--porque", "aceitou o sangue do enteado para saber o que ele é e não perder Hugo",
                 "--quando", "no fim da manhã do dia 25 da primavera de K450, na sala de costura da torre velha")
show("linhagem.py fragmento npc_greta (rascunho; nada gravado)", draft)
MENU2 = ["Ficar com ela até a respiração voltar ao normal, sem dizer nada.",
         "Pelo sangue, a ela: *Agora a senhora sabe. Pergunte o que quiser.*",
         "— O Hugo volta antes da ceia. Conte a ele a senhora mesma, do seu jeito.",
         "Destrancar a porta e deixá-la sozinha com o que sente.",
         "— O Edric não pode saber ainda. A senhora guarda isso comigo?"]
narr2 = header(out) + """

Dante estendeu a mão aberta, a palma para cima, e esperou.

Greta olhou a mão, depois o rosto dele, depois a mão de novo. Não perguntou mais nada. Tirou da almofada de alfinetes a agulha mais fina que tinha, picou a ponta do próprio dedo sem tremer, como quem já fez isso mil vezes costurando à luz ruim, e pôs a mão sobre a dele.

Ele fez o resto. Uma gota dele, escura, encontrou a dela.

Não houve luz. Houve um frio que subiu pelo braço de Greta e parou no peito, e depois um calor no mesmo lugar, como brasa de lareira coberta. Ela puxou o ar pela boca, curto, e segurou a mão dele com força, as unhas marcando a pele.

Durou o tempo de três respirações. Quando soltou, a sala era a mesma, a mesma meia manga alfinetada no manequim, a mesma luz cinzenta da janela. Só que agora ela sentia. Sentia a lamparina como uma coisinha viva, sentia lá embaixo a cozinha cheia de gente, e sentia, sem precisar olhar, a presença enorme e quieta do homem na frente dela.

— Ah — disse Greta, baixinho. Não era susto. Era a voz de quem acabou de entender a conta que vinha fazendo errado havia dias.

""" + "\n".join(f"{i}. {o}" for i, o in enumerate(MENU2, 1)) + "\n6. Outra ação (descreva)"
decide = 'npc npc_greta "Pica o próprio dedo com a agulha de costura e põe a mão sobre a de Dante: aceita o sangue para saber o que ele é" --consent --uses @greta2'
learns = 'know npc_greta "Recebi o sangue de Dante e agora sinto mana e gente por perto; ele é muito maior do que parece" --about pc_dante --source witnessed --label greta2'
show("turn add com a decisão antes do know que ela cita (erro do GM: o rótulo ainda não existe)", run("turn", "add", D, stdin=decide + "\n" + learns))
gift = [ln for ln in draft.splitlines() if ln.startswith("op ")] + [learns, decide,
    'event social "Na sala de costura, Greta aceita o sangue de Dante e recebe o Fragmento (TR0001)" --actors pc_dante,npc_greta --location loc_solar_silverhawk --importance 6',
    menu(MENU2),
    "set scene.situation 'Sala de costura, fim da manhã do dia 25: Greta acabou de receber o Fragmento e sente a mana da casa pela primeira vez'",
    "set resolution 'Greta recebe o Fragmento pelo sangue, com consentimento'",
    "set time.advance_minutes 5",
    narr_file("b1", narr2)]
show("turn add (as três linhas do linhagem.py, a decisão com --consent e @greta2)", run("turn", "add", D, stdin="\n".join(gift)))
show("apply", run("apply", D, tB))
show("linhagem.py registro (Greta entra no registro dos portadores)", linhagem("registro"))
show("linhagem.py check", linhagem("check"))

# ================================================================ 3. skip com treino (T000167)
LOG.append("## 3. O jogador pede: \"/skip 4 dias, foco: Otto e Mila treinam com Dante no pátio\"\n")
pre = {c: load(f"entities/characters/{c}.json")["training"] for c in ("npc_otto", "npc_mila")}
show("time advance --days 4 --kind time.skip --training npc_otto:vento,npc_mila:barreira",
     run("time", "advance", D, "--days", "4", "--kind", "time.skip", "--note", "Quatro dias: Otto e Mila treinam com Dante no pátio",
         "--training", "npc_otto:vento,npc_mila:barreira"))
post = {c: load(f"entities/characters/{c}.json")["training"] for c in ("npc_otto", "npc_mila")}
show("horas de treino antes → depois (4 dias × 3 h)", "\n".join(f"{c}: {list(pre[c].values())[0]['hours']} → {list(post[c].values())[0]['hours']}" for c in pre))
show("validate: a semana devida", warns(run("validate", D), "TRAINING_WEEK_DUE"))

# ================================================================ 4. o pátio: Mila de espada sem espada (T000173)
LOG.append("## 4. O jogador: \"Desço ao pátio ver o Otto e a Mila treinarem\"\n")
out = run("turn", "new", D, "--input", "Desço ao pátio ver o Otto e a Mila treinarem", "--type", "explore.look")
tC = last_turn()
MENU3 = ["Entrar na roda e lutar com os dois ao mesmo tempo, sem arma.",
         "Corrigir a guarda da Mila: ombro baixo, peso no pé de trás.",
         "Pedir ao Otto que mostre o que aprendeu de Vento nesses dias.",
         "Mandar trazer espadas de verdade do arsenal para a Mila.",
         "Só olhar, encostado na pilastra, até eles notarem que ele está ali."]
narr3 = header(out) + """

O pátio cheirava a poeira molhada e a suor velho. Otto girava no meio da roda de pedra, os braços abertos, e o ar em volta dele obedecia aos trancos: uma folha seca subiu, deu uma volta inteira em torno da cabeça dele e caiu no lugar errado. Ele xingou baixo e começou de novo.

Mila treinava sozinha junto ao poço, com um pedaço de cabo de vassoura no lugar da espada curta, a mesma sequência de guarda e corte vinte vezes, trinta. A barreira que levantava no fim de cada corte já não piscava como na semana anterior: ficava, fina e azulada, o tempo de uma respiração.

Nenhum dos dois viu Dante chegar.

""" + "\n".join(f"{i}. {o}" for i, o in enumerate(MENU3, 1)) + "\n6. Outra ação (descreva)"
scene3 = ["set scene.location loc_solar_silverhawk", "set scene.present pc_dante,npc_otto,npc_mila",
          "set scene.situation 'Pátio do Solar, depois de quatro dias de treino: Otto erra o Vento no meio da roda, Mila treina guarda com um cabo de vassoura junto ao poço'",
          "set resolution 'Dante chega ao pátio sem ser visto'", menu(MENU3), narr_file("c1", narr3)]
added = run("turn", "add", D, stdin="\n".join(scene3))
show("turn add: o aviso de quem entra em cena com espada e sem arma", warns(added, "NPC_UNARMED", "✅", "❌"))
show("apply", warns(run("apply", D, tC), "NPC_UNARMED", "✅", "❌", "aplicado", "applied"))
run("turn", "new", D, "--type", "meta.ledger")
tD = last_turn()
sword = {"carried": [{"id": "item_espada_curta_mila", "name": "Espada curta", "qty": 1, "weight_kg": 1.0, "value_copper": 800, "weapon": "espada_curta"}], "equipped": {}}
show("meta.ledger: a espada curta que Mila tem no cânone", run("turn", "add", D, stdin="\n".join([
    f"op set npc_mila inventory {shlex.quote(json.dumps(sword, ensure_ascii=False))} --reason 'ficha: a arma que ela leva (achado T000173)'",
    "set intent.summary 'Ficha: a espada curta de Mila'", "set resolution 'ajuste de ficha'"])))
show("apply", run("apply", D, tD))
show("validate depois", warns(run("validate", D), "NPC_UNARMED", "TIME_LABEL_CLOCK", "PATRON_SILENT", "✅", "❌"))

(OUT / "transcript.md").write_text("# Simulação jogada da leva 41 (cópia da dante_silverhawk)\n\n" + "\n".join(LOG), encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
