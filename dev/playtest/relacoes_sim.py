"""Simulação jogada (não teste de código): a klein_caelwyn do T000223 numa CÓPIA ISOLADA, o Dev como GM pelos mesmos
comandos do SESSÃO (turn new → turn add → apply), com a narração escrita inteira. Pedido do autor (2026-10-22), depois do
achado do oráculo no T000223: ver, antes de entregar, se dá para ter relação de verdade com a moça do bordel e com uma
esposa, e se a correção do oráculo não quebra a mesa.

Rodar: python dev/playtest/relacoes_sim.py   → transcript em dev/playtest/relacoes/transcript.md (o workspace real não é tocado)
"""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

root = sandbox("relacoes")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
OUT = REPO / "dev" / "playtest" / "relacoes"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []
FREE = "6. Outra ação (descreva)"


def run(*args: str, stdin: str | None = None) -> tuple[int, str]:
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                       encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    return r.returncode, (r.stdout + r.stderr).strip()


def seen_by_gm(text: str) -> str:
    """O que importa do turn new: o cabeçalho, o 🫂, o 🏠 e os avisos (as réguas do PC ficam de fora)."""
    keep, on = [], False
    for ln in text.splitlines():
        if ln.startswith(("🧭", "📍", "🫂", "🏠", "⚠️", "✂️", "Iniciativa", "🌑", "🌍")):
            on = ln.startswith(("🫂", "🏠"))
            keep.append(ln)
        elif on and ln.startswith("   "):
            keep.append(ln)
        else:
            on = False
    return "\n".join(keep)


def memories(text: str) -> dict[str, list[str]]:
    """Os K que o bloco 🫂 do turn new mostrou de cada NPC (linha 'lembra:' e 'lembram juntos')."""
    out: dict[str, list[str]] = {}
    cur = None
    for ln in text.splitlines():
        m = re.match(r"\s{3}\S.*\((npc_\w+)\) ·", ln)
        if m:
            cur = m.group(1)
        elif cur and ln.strip().startswith("lembra:"):
            out.setdefault(cur, []).extend(re.findall(r"\bK\d+\b", ln))
        if ln.strip().startswith("lembram juntos:"):
            for npc, k in re.findall(r"(npc_\w+) (K\d+)", ln.split("—")[-1]):
                out.setdefault(npc, []).append(k)
    return out


def step(title: str, player: str, itype: str, pieces: list[str], prose: str = "", menu: list[str] | None = None,
         header: bool = True) -> str:
    code, new = run("turn", "new", C, "--input", player, "--type", itype)
    tid = re.search(r"T\d{6}", new).group(0)
    mem = memories(new)  # o GM decide pelo que o NPC lembra e cita o K (bloco 🫂; NPC_MEMORY_IGNORED)
    pieces = [re.sub(r" --uses \{uses:(npc_\w+)\}", lambda m: f" --uses {','.join(mem[m.group(1)])}" if mem.get(m.group(1)) else "",
                     p) for p in pieces]
    lines = [p.replace("{tid}", tid) for p in pieces] + ([f"menu {' '.join(shlex.quote(o) for o in menu)}"] if menu else [])
    code, added = run("turn", "add", C, stdin="\n".join(lines))
    if code:
        print(added)
        raise SystemExit(f"🔴 {tid} ({title}): o lote foi recusado")
    head = next((ln for ln in added.splitlines() if ln.startswith("📍")), "")
    narrative = (head + "\n\n" if header and head else "") + prose.strip()
    if menu:
        narrative += "\n\n" + "\n".join(f"{i}. {o}" for i, o in enumerate(menu, 1)) + "\n" + FREE
    if narrative.strip():
        f = root / "narr.txt"
        f.write_text(narrative, encoding="utf-8")
        code, out = run("turn", "add", C, stdin=f"set narrative --from {f.as_posix()}")
        if code:
            print(out)
            raise SystemExit(f"🔴 {tid} ({title}): a narração foi recusada")
    code, applied = run("apply", C, tid)
    ok = code == 0
    print(f"{'✅' if ok else '🔴'} {tid} · {title}")
    warns = [ln.strip() for ln in applied.splitlines() if "[" in ln and re.search(r"\[[A-Z_]{4,}\]", ln)]
    LOG.append(f"## {tid} · {title}\n\n**Jogador:** {player}\n\n**O que o engine mostrou ao GM no `turn new`:**\n\n```\n"
               f"{seen_by_gm(new) or '(nada além das réguas)'}\n```\n\n**Narração:**\n\n{narrative}\n\n**`apply`:** "
               f"{'aplicado' if ok else 'RECUSADO'}" + ("\n\n```\n" + "\n".join(warns) + "\n```" if warns else " sem aviso") + "\n")
    if not ok:
        print(applied)
        save()
        raise SystemExit(f"🔴 {tid} ({title}) recusado")
    for w in warns:
        print("   ", w[:200])
    return tid


def save() -> None:
    (OUT / "transcript.md").write_text(
        "# Simulação: a moça do bordel e a esposa (cópia da klein_caelwyn a partir do T000223)\n\n"
        "Jogada pelo Dev como GM na cópia, pelos comandos do SESSÃO. Nada daqui está na campanha real.\n\n"
        + "\n".join(LOG), encoding="utf-8")


J = lambda d: shlex.quote(json.dumps(d, ensure_ascii=False))  # noqa: E731

# ------------------------------------------------------------------ 0. o oráculo corrigido e o retcon aprovado
code, out = run("oracle", C, "--likelihood", "certo", "--question", "Há na Rua das Lanternas uma casa que serve bebida embaixo e "
                "aluga quarto em cima?", "--why", "a rua é das casas de prazer baratas da cidade baixa")
LOG.append("## Antes do turno: o GM tenta o oráculo como no T000223\n\n```\n$ engine oracle klein_caelwyn --likelihood certo "
           "--question \"Há na Rua das Lanternas uma casa que serve bebida embaixo e aluga quarto em cima?\" …\n" + out + "\n```\n")
print("✅ certo recusado antes do dado" if code and "ORACLE_CERTAIN" in out else f"🔴 o certo passou: {out}")

retcon = "retcon:o oráculo foi usado onde não cabia (lugar comum que o PC procura) e o GM alargou o NÃO; aprovado pelo jogador"
step("Retcon aprovado: sai o 'em Ars taverna e casa não se misturam'", "(retcon aprovado pelo jogador: só os fatos)",
     "meta.retcon", [
         "set intent.summary 'Retcon dos fatos do T000223: o NÃO do oráculo não vale e a Casa do Sino é taverna embaixo e casa em cima'",
         f"set facts {J([{'retract': f, 'reason': retcon} for f in ('F0210', 'F0211', 'F0213')] + [{'statement': 'A Casa do Sino, na Rua das Lanternas, é taverna embaixo e casa em cima: salão de vinho e cerveja com o alaúde, onde as moças bebem com os fregueses e sobem com quem quiserem, por preço', 'about': ['loc_casa_do_sino', 'loc_rua_das_lanternas'], 'by': 'gm'}])}",
         f"set knowledge_changes {J([{'holder': h, 'retract': k, 'reason': retcon} for h, k in (('npc_lene', 'K1355'), ('npc_suri', 'K1356'), ('npc_nadia', 'K1357'), ('pc_klein', 'K1358'))])}",
         "event retcon 'Retcon do T000223: a Casa do Sino é taverna embaixo e casa em cima; o NÃO do oráculo e a regra da cidade inteira saem' --actors pc_klein --importance 1",
         "set resolution 'Retcon aprovado: fatos F0210, F0211 e F0213 e o que as testemunhas souberam deles saem; a Casa do Sino é a taverna quase bordel'",
     ], header=False)
save()

ACT = ("[Beat do ato, sem corte. O projeto não tem mais teto, e o engine aceita este turno como qualquer beat: no máximo 30 "
       "minutos, consentimento e desejo gravados, corpo da ficha. A prosa deste beat foi omitida na simulação; o GM a narra a "
       "partir de profile.body e profile.intimate de {who} e do que {who} quer neste beat.]")

# ------------------------------------------------------------------ 1. Lene, a moça da Casa do Sino (encontro pago)
LENE_BODY = ("seios grandes e pesados, de aréolas largas cor de canela e mamilos escuros; as sardas descem do pescoço pelo colo e "
             "somem entre os seios; barriga macia, com uma dobra quando ela se senta; quadris largos, coxas grossas e uma cicatriz "
             "pálida de queimadura no alto da coxa esquerda, de uma lamparina que caiu quando ela era menina")
LENE_INTIMATE = ("conduz e negocia até o fim; ri alto, diz sem pudor o que quer e o que não quer, e só baixa a guarda com quem a "
                 "faz rir primeiro")
step("No degrau da Casa do Sino", "Ir até o degrau da Casa do Sino: \"Boa noite. Tem lugar nesse degrau pra mais um, ou o degrau "
     "também cobra?\"", "social.talk", [
         "set intent.summary 'Klein, como Wyn, vai até o degrau da Casa do Sino e pergunta a Lene se o degrau também cobra'",
         "set intent.targets npc_lene",
         "npc npc_lene 'Mede o Wyn, devolve o boné ao barqueiro que pagou e diz o preço da casa sem baixar a voz' --uses {uses:npc_lene} "
         "--agent-state '{\"mood\": \"divertida\", \"intentions\": [\"Cobrar do Wyn o preço cheio e ver se ele é tão calmo de perto\"]}'",
         "npc npc_suri 'Dobra a aposta com Lene: o Wyn sobe antes de a lanterna da porta queimar até a metade' --uses {uses:npc_suri} "
         "--agent-state '{\"mood\": \"animada\", \"intentions\": [\"Ganhar a aposta do Wyn e cobrar da Lene na frente da rua\"]}'",
         "event social 'O Wyn para no degrau da Casa do Sino; Lene diz o preço da casa: vinho embaixo, quinze cobres em cima, e Suri "
         "dobra a aposta da janela' --actors pc_klein,npc_lene --witnesses npc_suri,npc_nadia --importance 2",
         "set mentions pc_klein,npc_lene,npc_suri,npc_nadia",
         "set time.advance_minutes 10",
         "set scene.time_label 'entardecer do dia 17, degrau da Casa do Sino'",
         "set resolution 'Lene diz o preço: o degrau é de graça, o vinho embaixo é um cobre, o quarto em cima com ela é quinze'",
     ], """O barqueiro achou os onze cobres no fundo do bolso de repente, contou-os na palma da mão de Lene e subiu os dois degraus de cabeça baixa. Ela devolveu o boné sem olhar para ele. Olhava para Klein.

De perto, a Casa do Sino cheirava a vinho de jarro, a cera e a alguma coisa doce queimando lá dentro. Pela porta aberta via-se o salão de baixo: quatro mesas, um balcão de tábua, o alaúde desafinado nas mãos de um velho e duas moças rindo no colo de um mesmo freguês.

— O degrau é de graça — disse Lene, e bateu duas vezes na pedra ao lado dela, onde a saia arregaçada deixava a coxa de fora. — É o único de graça daqui. Lá dentro, o vinho é um cobre. Lá em cima, comigo, é quinze, e eu não faço fiado nem pra quem tem cabelo bonito.

Ela não se mexeu para abrir espaço. Mediu Klein de novo, das botas até a faixa, sem pressa, e o canto da boca subiu.

— Você é o Wyn da cobra. Na Três Barris disseram que você é calmo. — Inclinou a cabeça. — Eu cobro mais caro de quem é calmo. Demora mais.

Da janela, Suri bateu o pente de osso no parapeito.

— Lene! Dobro! Ele sobe antes da lanterna queimar até a metade!

— Você não tem nem o da semana passada, gata.

— Tenho se ele subir.

Do outro lado da rua, Nadia ergueu os olhos da lâmina, viu onde Klein estava parado e voltou a passar o óleo, um pouco mais devagar.""",
     ["Pagar os quinze cobres a Lene e subir: \"Fila? Então eu passo na frente pelo preço cheio.\"",
      "Entrar primeiro no salão e pedir dois vinhos: \"Um pra mim e um pra quem ganhar a aposta.\"",
      "Sentar no degrau ao lado dela, sem pressa: \"E o que você faz com tanto cobre, se não é segredo?\"",
      "Olhar para a janela e responder a Suri: \"Se eu subir, quanto você ganha?\"",
      "Ir embora rindo: \"Hoje eu só vim ver a rua.\""])
save()

step("O quarto de Lene (beat 1)", "Pagar os quinze cobres a Lene e subir: \"Fila? Então eu passo na frente pelo preço cheio.\"",
     "social.intimacy", [
         "set intent.summary 'Klein paga quinze cobres e sobe com Lene ao quarto dela'",
         "set intent.targets npc_lene",
         "op inc pc_klein money.copper -15 --reason 'quinze cobres a Lene pelo quarto'",
         "op inc npc_lene money.copper 15 --reason 'o preço cheio do Wyn'",
         "op set pc_klein location loc_casa_do_sino --reason 'sobe ao quarto de Lene'",
         f"op set npc_lene profile.body {shlex.quote(LENE_BODY)}",
         f"op set npc_lene profile.intimate {shlex.quote(LENE_INTIMATE)}",
         "op create relationships/npc_lene " + J({"from": "npc_lene", "edges": [
             {"to": "pc_klein", "bond": 0, "attitude": "neutral", "romance": False, "wants": "Que o Wyn pague e volte", "wound": "",
              "history": [{"turn": "{tid}", "change": 0, "why": "serviço pago: subiu com o Wyn por quinze cobres"}]},
             {"to": "npc_suri", "bond": 3, "attitude": "friendly", "romance": False, "wants": "Que a Suri pare de apostar o aluguel",
              "wound": "", "history": []}]}),
         "npc npc_lene 'Sobe na frente, fecha a porta e se despe devagar, cobrando com os olhos que o Wyn olhe' --consent "
         "--uses {uses:npc_lene} --agent-state '{\"mood\": \"curiosa\", \"intentions\": [\"Fazer o Wyn perder a calma antes de ela perder a dela\"]}'",
         "event social 'Klein paga quinze cobres a Lene e sobe com ela ao quarto do segundo andar da Casa do Sino' "
         "--actors pc_klein,npc_lene --witnesses npc_suri,npc_nadia --importance 2",
         "set content_flags intimidade,nudez",
         "set content_participants pc_klein,npc_lene",
         "set exposed '[\"npc_lene\"]'",
         "set mentions pc_klein,npc_lene,npc_suri",
         "set scene.location loc_casa_do_sino",
         "set scene.present pc_klein,npc_lene",
         "set scene.situation 'No quarto de Lene, no segundo andar da Casa do Sino: a porta trancada, o alaúde lá embaixo, Lene se despindo'",
         "set scene.time_label 'começo da noite do dia 17, quarto de Lene'",
         "set time.advance_minutes 15",
         "set resolution 'Klein paga e sobe; no quarto, Lene se despe para ele e espera o que ele faz'",
     ], """Suri gritou alguma coisa da janela quando as moedas passaram da mão de Klein para a de Lene, e o salão de baixo inteiro riu. Lene não riu. Contou os quinze cobres um por um, à luz da lanterna, guardou-os num saquinho de couro preso por dentro da saia e subiu a escada estreita na frente dele, sem olhar para trás.

O quarto dela ficava no fim do corredor: uma cama larga de colchão de palha e lençol limpo, uma bacia de água com flor de laranjeira, uma vela grossa num pires e a janela de postigo aberta para a rua vermelha. Lene passou a tranca na porta e se encostou nela.

— Agora você olha — disse. — Que é pra isso que se paga.

Desfez o laço do corpete vermelho de cima para baixo, sem pressa, um ilhós de cada vez, e os seios grandes e pesados se soltaram do pano: aréolas largas cor de canela, os mamilos escuros endurecendo no ar da janela, as sardas descendo do pescoço pelo colo até sumirem entre eles. Deixou o corpete cair. A saia de lã desceu pelos quadris largos e ficou no chão; ela saiu de dentro dela com um passo. A barriga era macia, com uma dobra quando ela se curvou para tirar o lápis de carvão do cabelo, e os cachos castanhos caíram pelos ombros. No alto da coxa esquerda, grossa e firme, havia uma cicatriz pálida de queimadura, do tamanho de uma moeda grande.

Ela viu onde a faixa dele parou e não escondeu nada.

— Lamparina. Eu tinha seis anos. — Deu dois passos e parou perto o bastante para ele sentir o cheiro de laranjeira na pele dela. — Você não tira esse pano nem aqui?

Esperou, de queixo erguido, as mãos na cintura, querendo ver o que o homem calmo fazia agora.""",
     ["Tocar as sardas do colo dela, onde elas somem: \"Isso desce até onde?\"",
      "Ficar parado e deixar que ela venha: \"Você que cobrou. Você que conduz.\"",
      "Tirar a túnica também, sem pressa, e deixar a faixa onde está.",
      "Puxá-la pela cintura e beijá-la.",
      "Perguntar, de verdade: \"E você? O que você quer desta noite, além dos quinze?\""])
save()

step("O quarto de Lene (beat 2, o limiar)", "Puxá-la pela cintura e beijá-la.", "social.intimacy", [
         "set intent.summary 'Klein puxa Lene pela cintura e a beija'",
         "set intent.targets npc_lene",
         "npc npc_lene 'Beija de volta com vontade, abre a túnica dele e o leva para a cama, mandando' --consent --uses {uses:npc_lene} "
         "--agent-state '{\"mood\": \"acesa\", \"intentions\": [\"Ficar por cima e ver se o Wyn deixa ela mandar\"]}'",
         "set content_flags intimidade,sexual",
         "set content_participants pc_klein,npc_lene",
         "set exposed '[\"npc_lene\"]'",
         "set at_threshold true",
         "set mentions pc_klein,npc_lene",
         "set time.advance_minutes 10",
         "set resolution 'O beijo vira cama: Lene abre a túnica dele, senta-o na cama e para em cima dele, no limiar'",
     ], """Ela não esperava o puxão, e foi isso que a fez rir dentro do beijo: um riso curto, contra a boca dele, que virou outra coisa no meio. Lene beijava como negociava, sem rodeio, com a mão aberta na nuca dele puxando o cabelo branco, e quando o corpo dela encostou no dele os seios pesados se apertaram contra a túnica e ela soltou o ar pelo nariz, impaciente com o pano.

— Isso aqui atrapalha — disse, e abriu os botões da túnica com dedos rápidos de quem desfaz nó de barco desde menina, empurrando-a dos ombros dele.

Parou um instante com as palmas abertas no peito de Klein. Sentiu o calor, a respiração lenta demais, e riu de novo, baixo.

— Calmo mesmo. Vamos ver.

Andou para trás puxando-o pelo cinto até a beira da cama, girou e o empurrou sentado no colchão de palha. Subiu no colo dele de joelhos, uma coxa de cada lado, a cicatriz pálida encostando no quadril dele, e as mãos dela desceram até a fivela. A vela tremia. Lá embaixo, o alaúde errou a mesma nota pela terceira vez.

Lene se inclinou até a boca ficar na orelha dele, os cachos caindo sobre a faixa.

— Agora — sussurrou. — Ou você manda, ou eu mando.

E esperou, a mão parada na fivela.""",
     ["Seguir.",
      "Deixar que ela mande: \"Você cobrou. Você manda.\"",
      "Inverter, deitá-la de costas no colchão e seguir.",
      "Dizer, devagar: \"Sem pressa. Eu paguei a noite, não a pressa.\"",
      "Parar e perguntar: \"Você quer, ou é a casa que quer?\""])
save()

step("O ato, sem corte (beat 3)", "Deixar que ela mande: \"Você cobrou. Você manda.\"", "social.intimacy", [
         "set intent.summary 'Klein deixa Lene conduzir; o ato é cena, sem corte'",
         "set intent.targets npc_lene",
         "npc npc_lene 'Conduz, sem pressa, e cobra dele a calma que ele prometeu' --consent --uses {uses:npc_lene} "
         "--agent-state '{\"mood\": \"perdendo a calma\", \"intentions\": [\"Fazer o Wyn perder a calma primeiro\"]}'",
         "set content_flags intimidade,sexual",
         "set content_participants pc_klein,npc_lene",
         "set exposed '[\"npc_lene\"]'",
         "set mentions pc_klein,npc_lene",
         "set time.advance_minutes 30",
         "set resolution 'O ato, conduzido por Lene, em cena'",
     ], ACT.format(who="Lene"),
     ["Seguir.", "Inverter: agora quem manda é ele.", "Dizer o nome dela, devagar.", "Parar um instante e olhar para ela.",
      "Deixar que ela termine como quiser."])
save()

step("Depois", "Seguir.", "social.intimacy", [
         "set intent.summary 'O depois: Lene, deitada no peito dele, conta as moedas e pergunta pela faixa'",
         "set intent.targets npc_lene",
         "npc npc_lene 'Deitada no peito dele, conta as moedas de novo por hábito, admite que gostou e pergunta o que ele esconde na faixa' "
         "--consent --uses {uses:npc_lene} --agent-state '{\"mood\": \"satisfeita e desconfiada\", \"intentions\": [\"Que o Wyn volte, e "
         "não pelo preço\", \"Saber o que ele esconde debaixo da faixa\"]}'",
         "know npc_lene 'O Wyn não tirou a faixa nem na cama, e a pele dele é quente demais para quem respira tão devagar' "
         "--source witnessed --about pc_klein",
         "event social 'Klein passa a noite com Lene no quarto da Casa do Sino; ela gosta e pergunta pela faixa' "
         "--actors pc_klein,npc_lene --importance 3",
         "set content_flags intimidade",
         "set content_participants pc_klein,npc_lene",
         "set mentions pc_klein,npc_lene,npc_suri",
         "set time.advance_minutes 20",
         "set scene.time_label 'noite do dia 17, quarto de Lene'",
         "set resolution 'No depois, Lene admite que gostou, quer que ele volte sem ser pelo preço e pergunta pela faixa'",
     ], """A vela tinha baixado dois dedos e o alaúde lá embaixo parara de vez.

Lene estava deitada de bruços, atravessada no peito de Klein, o queixo apoiado nas mãos cruzadas, os cachos espalhados pelo ombro dele. Tinha puxado o saquinho de couro para a cama e contava as moedas outra vez, por hábito, empilhando-as no esterno dele.

— Quinze — disse. — Ainda é quinze. — Olhou para a pilha, depois para a faixa. — Devia ter cobrado vinte. Eu perdi a calma primeiro. Isso nunca acontece.

Lá fora, a voz de Suri subiu da janela de baixo:

— A lanterna nem chegou na metade! Lene, me deve!

Lene não respondeu a ela. Encostou um dedo na borda da faixa preta, sem puxar.

— Você não tirou isso nem agora. — A voz dela baixou. — Eu já vi homem esconder casamento, dívida, marca de escravo. Nunca vi esconder os olhos na cama. — Tirou o dedo. — Não precisa contar. Mas se voltar, eu não cobro a conversa.""",
     ["Contar a ela uma verdade pequena: \"Se eu tirar, você não dorme mais.\"",
      "Deixar mais cinco cobres na pilha: \"Pelos vinte que você devia ter cobrado.\"",
      "Perguntar o nome dela de verdade e de onde ela vem.",
      "Vestir-se e ir: \"Até a próxima, Lene.\"",
      "Ficar até de manhã."])
save()

# ------------------------------------------------------------------ 2. Mirabel: do treino ao casamento e à noite de núpcias
MIR_BODY = ("corpo de espadachim: ombros largos, braços definidos e as costas marcadas de músculo; seios fartos e firmes, de "
            "aréolas morenas e mamilos escuros; ventre plano, com os músculos aparecendo quando ela respira fundo; quadris fartos e "
            "coxas fortes de montaria; a cicatriz fina no antebraço direito e outra, pequena e redonda, abaixo da costela esquerda, "
            "de uma estocada de treino aos quinze; a pele morena-clara mais clara onde o gibão a protege do sol")
MIR_INTIMATE = ("trata o desejo como trata a espada: direta, sem rodeio e com raiva de não saber; quer ser olhada inteira e se "
                "irrita se ele hesita; depois, fica calada e encosta a testa no ombro dele")
step("De volta à casa Valdric", "Vestir-se e ir: \"Até a próxima, Lene.\" Volto à casa Valdric.", "explore.travel", [
         "set intent.summary 'Klein deixa a Casa do Sino e volta à casa Valdric; Mirabel treina sozinha no pátio'",
         "set intent.targets npc_mirabel",
         "op set pc_klein location loc_casa_valdric_ars --reason 'volta à casa Valdric'",
         "op append relationships/npc_mirabel edges " + J({"to": "npc_lorenz", "bond": 3, "attitude": "cold", "romance": False,
                                                           "wants": "Que o pai a veja pela espada e não pela casa com que ela casa",
                                                           "wound": "A casa a tratar como moeda", "history": []}),
         "npc npc_mirabel 'Mostra ao Klein o palmo que achou sozinha no poste, e cobra que ele veja' --uses {uses:npc_mirabel} "
         "--agent-state '{\"mood\": \"orgulhosa\", \"intentions\": [\"Que ele veja o golpe que ela achou sozinha\"]}'",
         "event social 'De noite, no pátio da casa Valdric, Mirabel mostra a Klein o último palmo do Touki que achou sozinha e racha o "
         "poste' --actors npc_mirabel,pc_klein --importance 4",
         "set mentions pc_klein,npc_mirabel",
         "set scene.location loc_casa_valdric_ars",
         "set scene.present pc_klein,npc_mirabel",
         "set scene.situation 'Noite do dia 17, pátio da casa Valdric: Mirabel treina sozinha à luz de uma lanterna'",
         "set scene.time_label 'noite do dia 17, pátio da casa Valdric'",
         "set time.advance_minutes 40",
         "set resolution 'Mirabel achou o último palmo sozinha e o mostra a Klein no poste'",
     ], """A cidade alta dormia cedo. Os portões da casa Valdric estavam abertos só o bastante para um homem, e o guarda da noite deixou Klein passar sem perguntar nada: o herdeiro dos Caelwyn tinha esse rosto conhecido agora.

No pátio havia uma lanterna só, pendurada no galho da figueira, e embaixo dela Mirabel. Estava sem o gibão, de camisa de linho colada de suor nas costas, a trança negra presa no cinto para não chicotear, a espada longa encostada no muro. Batia no poste de treino com a mão aberta, sempre o mesmo gesto, o último palmo.

Ela o sentiu chegar antes de vê-lo, e não parou.

— Cheira a vinho de jarro e a laranjeira — disse, sem virar. — Cidade baixa. — Bateu de novo. — Não é da minha conta onde o herdeiro dos Caelwyn passa a noite.

Ajeitou os pés. Respirou fundo, e Klein viu o Touki dela juntar-se no último palmo da mão, apertado, pouco, mas no lugar certo pela primeira vez. A mão bateu. O poste rachou de cima a baixo com um estalo seco que acordou um cachorro do outro lado do muro.

Mirabel ficou olhando a rachadura. Depois virou para ele, ofegante, os olhos âmbar acesos na luz da lanterna.

— Você disse que não era professor. Eu achei sozinha. — O queixo subiu. — Viu?""",
     ["Aplaudir devagar: \"Vi. E nem precisou de mim.\"",
      "Pegar a espada de madeira e chamá-la para treinar no escuro.",
      "Responder ao cheiro: \"Cidade baixa, sim. E você, treinando de noite por quê?\"",
      "Ficar calado, ir até o poste e passar a mão na rachadura.",
      "Ir dormir: \"Amanhã você me mostra de novo, com o sol.\""])
save()

step("A resposta dela", "Pegar a espada de madeira e chamá-la para treinar no escuro. No fim, digo: \"Você não é moeda. Mas se "
     "fosse, eu não teria troco.\"", "social.romance", [
         "set intent.summary 'Klein treina com Mirabel no escuro e diz que ela não é moeda; ela responde com um beijo'",
         "set intent.targets npc_mirabel",
         "op set relationships/npc_mirabel 'edges[to=pc_klein].romance' true --reason 'ela escolhe: ele a viu pela espada'",
         "op set relationships/npc_mirabel 'edges[to=pc_klein].bond' 5 --reason 'cena: ele viu o golpe e disse que ela não é moeda'",
         "op append relationships/npc_mirabel 'edges[to=pc_klein].history' " + J({"turn": "{tid}", "change": 1, "why": "ele viu o golpe que ela achou sozinha e disse que ela não é moeda"}),
         "op set relationships/pc_klein 'edges[to=npc_mirabel].bond' 2 --reason 'o treino no escuro'",
         "op append relationships/pc_klein 'edges[to=npc_mirabel].history' " + J({"turn": "{tid}", "change": 1, "why": "treinaram no escuro e ela o beijou"}),
         "npc npc_mirabel 'Larga a espada de madeira, puxa Klein pela gola e o beija; depois diz que isso também não é moeda, é dela' "
         "--consent --uses {uses:npc_mirabel} --agent-state '{\"mood\": \"decidida\", \"intentions\": [\"Saber se ele quer a espada dela ou "
         "ela\", \"Não esperar que a casa decida por ela\"]}'",
         "event social 'No pátio da casa Valdric, depois do treino no escuro, Mirabel beija Klein' --actors npc_mirabel,pc_klein --importance 6",
         "set content_flags romance",
         "set content_participants pc_klein,npc_mirabel",
         "set mentions pc_klein,npc_mirabel",
         "set time.advance_minutes 25",
         "set resolution 'Treinam no escuro; ele diz que ela não é moeda; ela larga a espada e o beija, por escolha dela'",
     ], """Treinaram no escuro, com a lanterna apagada de propósito, porque Klein disse que o último palmo não precisava de olho. Ela errou quatro vezes. Na quinta, a espada de madeira dela tocou o ombro dele, de leve, e Mirabel parou, ofegante, sem saber se ele tinha deixado.

— Você não é moeda — disse Klein, no escuro. — Mas se fosse, eu não teria troco.

Ela ficou parada. Ouviu-se o cachorro de novo, longe, e a figueira mexendo no vento.

Depois a espada de madeira caiu na pedra. Mirabel atravessou os dois passos, pegou a gola da camisa dele com as duas mãos, puxou-o para baixo, porque ele era alto demais, e o beijou. Beijou do jeito que lutava: direto, firme, sem pedir licença e com raiva de não saber fazer melhor. O corpo dela, quente do treino, encostou inteiro no dele. As mãos não soltaram a gola.

Quando se afastou, foi só um palmo. Ainda segurava a camisa.

— Isso também não é moeda — disse, baixo. — É meu. Eu que escolhi. — Os olhos âmbar procuraram a faixa dele no escuro. — Agora você.""",
     ["Beijá-la de volta.",
      "Rir baixinho: \"Isso foi um golpe ou uma resposta?\"",
      "Beijá-la de volta e pedir: \"Casa comigo. Por você, não por teu pai. Se disser não, é não.\"",
      "Recuar meio passo: \"Tem certeza? Eu acabei de voltar da cidade baixa.\"",
      "Ficar parado e deixar que ela decida o resto."])
save()

step("O pedido", "Beijá-la de volta e pedir: \"Casa comigo. Por você, não por teu pai. Se disser não, é não.\"", "social.romance", [
         "set intent.summary 'Klein beija Mirabel de volta e a pede em casamento, por ela'",
         "set intent.targets npc_mirabel",
         "op set relationships/pc_klein 'edges[to=npc_mirabel].romance' true --reason 'o jogador escolhe: beija de volta e pede'",
         "op set relationships/pc_klein 'edges[to=npc_mirabel].bond' 3 --reason 'o pedido'",
         "op append relationships/pc_klein 'edges[to=npc_mirabel].history' " + J({"turn": "{tid}", "change": 1, "why": "beijou de volta e a pediu em casamento"}),
         "npc npc_mirabel 'Aceita com condições: a espada é dela e o nome também, e quem conta ao pai é ela' --consent "
         "--uses {uses:npc_mirabel} --agent-state '{\"mood\": \"feliz e desafiadora\", \"intentions\": [\"Casar com Klein como "
         "espadachim, não como moeda\", \"Contar ao pai ela mesma, amanhã cedo\"]}'",
         "event social 'Klein pede Mirabel em casamento no pátio; ela aceita com condições: a espada e o nome são dela' "
         "--actors pc_klein,npc_mirabel --importance 8",
         "schedule +10 'Casamento de Klein e Mirabel no pátio da casa Valdric' --agenda --type social --location loc_casa_valdric_ars "
         "--actors pc_klein,npc_mirabel --importance 9",
         "set content_flags romance",
         "set content_participants pc_klein,npc_mirabel",
         "set mentions pc_klein,npc_mirabel,npc_lorenz",
         "set time.advance_minutes 15",
         "set resolution 'Mirabel aceita casar, com condições; o casamento fica para dali a dez dias'",
     ], """O segundo beijo foi dele, e mais devagar, e Mirabel deixou, as mãos ainda presas na gola como se tivesse medo de soltar e perder a luta.

Quando ele falou, foi na boca dela.

— Casa comigo. Por você, não por teu pai. Se disser não, é não.

Ela se afastou o bastante para olhar para ele. Por um instante, não disse nada, e o rosto de traços fortes ficou sério demais, como fica antes de um golpe que ela não tem certeza de que sabe.

— Meu pai quer isso desde o dia em que você me derrubou no salão — disse. — Ele vai achar que ganhou.

— E você?

— Eu caso. — O queixo subiu. — Com condições. A espada é minha. O nome também: Mirabel Valdric não vira enfeite de casa nenhuma, nem da sua. Eu treino, eu luto, e ninguém me põe sentada numa janela bordando. — Respirou. — E quem conta pro meu pai sou eu. Amanhã cedo. Quero ver a cara dele quando entender que fui eu que escolhi.

Soltou a gola, enfim. Pegou a espada de madeira do chão e a pôs na mão dele, como quem entrega um penhor.

— Dez dias. A casa precisa de dez dias para fingir que planejou isso.""",
     ["Aceitar as condições: \"A espada é tua. O nome também. Eu só quero o resto.\"",
      "Ir com ela contar a Lorenz agora mesmo, de noite.",
      "Perguntar: \"E se teu pai não gostar de ter perdido a escolha?\"",
      "Beijá-la de novo e ir dormir.",
      "Pular para o casamento."])
save()

code, out = run("time", "advance", C, "--days", "10", "--note", "Dez dias até o casamento: Mirabel conta ao pai; a casa prepara o pátio")
tick = "\n".join(ln for ln in out.splitlines() if ln.strip().startswith(("📅", "⏰", "🧵", "▶", "⚔️")))
LOG.append(f"## Dez dias passam (o jogador pediu: \"Pular para o casamento\")\n\n```\n{tick or out[-1500:]}\n```\n")
print("✅ dez dias" if code == 0 else f"🔴 time advance: {out[-800:]}")
ws = json.loads((root / "campaigns" / C / "agent_state" / "world.json").read_text(encoding="utf-8"))
sch = next(s["id"] for s in ws["scheduled"] if "Casamento de Klein" in s.get("description", ""))
save()

step("O casamento", "O casamento.", "social.ceremony", [
         "set intent.summary 'Klein e Mirabel se casam no pátio da casa Valdric'",
         "set intent.targets npc_mirabel",
         "op set relationships/pc_klein 'edges[to=npc_mirabel].conjuge' " + J({"costume": "asura_nobreza", "desde_turn": "{tid}"}),
         "op set relationships/npc_mirabel 'edges[to=pc_klein].conjuge' " + J({"costume": "asura_nobreza", "desde_turn": "{tid}"}),
         "op set relationships/pc_klein 'edges[to=npc_mirabel].bond' 4 --reason 'o casamento'",
         "op append relationships/pc_klein 'edges[to=npc_mirabel].history' " + J({"turn": "{tid}", "change": 1, "why": "casaram"}),
         "npc npc_mirabel 'Diz o sim diante da casa com a espada na cintura e o nome dela inteiro' --consent --uses {uses:npc_mirabel} "
         "--agent-state '{\"mood\": \"feliz\", \"intentions\": [\"Ser esposa de Klein sem deixar de ser a espada da casa\"]}'",
         "npc npc_lorenz 'Entrega a filha sem discurso de troca, porque ela exigiu, e bebe a primeira taça ao nome dela' "
         "--uses {uses:npc_lorenz} --agent-state '{\"mood\": \"satisfeito e desconcertado\", \"intentions\": [\"Que a casa Caelwyn "
         "trate Mirabel como espada, como ela exigiu\"]}'",
         f"event social 'Klein e Mirabel se casam no pátio da casa Valdric, pelo costume da nobreza de Asura, diante de Lorenz e da casa' "
         f"--actors pc_klein,npc_mirabel --witnesses npc_lorenz --importance 9 --fulfills {sch}",
         "set content_flags romance",
         "set content_participants pc_klein,npc_mirabel",
         "set mentions pc_klein,npc_mirabel,npc_lorenz",
         "set scene.present pc_klein,npc_mirabel,npc_lorenz",
         "set scene.situation 'O casamento de Klein e Mirabel no pátio da casa Valdric, ao entardecer'",
         "set scene.time_label 'entardecer do dia 27, pátio da casa Valdric'",
         "set time.advance_minutes 60",
         "set resolution 'Casam-se; Mirabel diz o sim com a espada na cintura; Lorenz bebe ao nome dela'",
     ], """Casaram no pátio, debaixo da figueira, ao entardecer, porque Mirabel não quis capela nem salão. O poste rachado ainda estava lá; ela proibiu que o trocassem.

Usava o vestido carmesim de corte militar, o da corte, e por cima dele, contra todo costume, o cinto da espada longa de bainha gasta. A trança negra vinha solta até a cintura, com um fio carmesim trançado dentro. Quando o sacerdote da casa perguntou se ela vinha de livre vontade, Mirabel não respondeu a ele. Olhou para o pai.

— Venho porque escolhi — disse, alto, para o pátio inteiro ouvir. — Mirabel Valdric. Com a espada.

Lorenz não fez discurso. Tinha preparado um, sobre alianças e casas, e todo mundo viu que ele o engoliu. Pôs a mão da filha na de Klein, apertou as duas com força demais e disse só:

— Ela escolheu. — E depois, mais baixo, para Klein: — Que Deus te ajude.

Na festa, ele bebeu a primeira taça ao nome dela, não ao da casa.

Já era noite quando Mirabel puxou Klein pela manga para longe das mesas e das tochas, sem pedir licença a ninguém, como fazia tudo.

— Chega de gente — disse. — Vem.""",
     ["Ir com ela, sem dizer nada.",
      "Pegá-la no colo, com espada e tudo.",
      "Brincar: \"Com a espada? Na noite de núpcias?\"",
      "Despedir-se de Lorenz antes, por educação.",
      "Deixar que ela leve aonde quiser."])
save()

step("A noite de núpcias (beat 1)", "Pegá-la no colo, com espada e tudo.", "social.intimacy", [
         "set intent.summary 'Klein leva Mirabel no colo até o quarto; ela se despe para ele'",
         "set intent.targets npc_mirabel",
         f"op set npc_mirabel profile.body {shlex.quote(MIR_BODY)}",
         f"op set npc_mirabel profile.intimate {shlex.quote(MIR_INTIMATE)}",
         "npc npc_mirabel 'Desafivela a espada primeiro, como quem tira a única coisa que importa, e se despe sem desviar os olhos' "
         "--consent --uses {uses:npc_mirabel} --agent-state '{\"mood\": \"nervosa e decidida\", \"intentions\": [\"Ser olhada inteira, sem "
         "ele hesitar\"]}'",
         "set content_flags intimidade,nudez",
         "set content_participants pc_klein,npc_mirabel",
         "set exposed '[\"npc_mirabel\"]'",
         "set mentions pc_klein,npc_mirabel",
         "set scene.present pc_klein,npc_mirabel",
         "set scene.situation 'O quarto de Mirabel na casa Valdric, na noite de núpcias'",
         "set scene.time_label 'noite do dia 27, quarto de Mirabel'",
         "set time.advance_minutes 15",
         "set resolution 'No quarto, Mirabel tira a espada primeiro e se despe para ele, olhando-o de frente'",
     ], """Ela riu quando ele a pegou no colo, um riso que ninguém na casa Valdric tinha ouvido dela, e bateu no ombro dele com o punho fechado.

— A espada vai bater na porta.

Bateu. Ela não se importou.

O quarto dela era o de uma espadachim: uma cama estreita que alguém tinha trocado por uma larga naquela tarde, um suporte de armas, um baú, uma bacia, nenhum bordado. Klein a pôs no chão, e a primeira coisa que Mirabel fez foi desafivelar o cinto da espada e pendurá-lo no suporte, devagar, como quem tira a única coisa que importa.

Depois se virou de costas para ele.

— Os botões. São trinta. Eu contei.

Ele desfez os trinta. O vestido carmesim abriu pelas costas largas, marcadas de músculo, e ela o deixou cair dos ombros sem pressa, de frente para ele outra vez, os olhos âmbar presos na faixa como se pudesse vê-lo por trás dela.

Os seios eram fartos e firmes, de aréolas morenas e mamilos escuros, e subiam rápido com a respiração que ela tentava controlar. O ventre plano mostrava os músculos cada vez que ela respirava fundo. Abaixo da costela esquerda havia uma cicatriz pequena e redonda, de uma estocada de treino, e outra fina no antebraço direito. A pele morena-clara ficava mais clara onde o gibão a protegia do sol, uma linha nítida nos ombros e na cintura. O vestido escorregou pelos quadris fartos, pelas coxas fortes de montaria, e ela saiu de dentro dele.

Não se cobriu. Ficou ali, de queixo erguido, as mãos fechadas ao lado do corpo.

— Olha — disse. — Inteira. Se você hesitar, eu te derrubo.""",
     ["Olhar, sem pressa nenhuma, e dizer o que vê.",
      "Atravessar o quarto e beijá-la.",
      "Tocar a cicatriz da costela: \"Esta eu ainda não conhecia.\"",
      "Tirar a túnica também, devagar, enquanto ela olha.",
      "Rir: \"Hesitar? Eu nem pisquei.\""])
save()

step("A noite de núpcias (beat 2, o limiar)", "Atravessar o quarto e beijá-la.", "social.intimacy", [
         "set intent.summary 'Klein atravessa o quarto e beija Mirabel; ela o leva para a cama'",
         "set intent.targets npc_mirabel",
         "npc npc_mirabel 'Beija de volta com a mesma raiva doce do pátio, despe a túnica dele e o derruba na cama, como prometeu' "
         "--consent --uses {uses:npc_mirabel} --agent-state '{\"mood\": \"acesa\", \"intentions\": [\"Derrubá-lo na cama, como prometeu\"]}'",
         "set content_flags intimidade,sexual",
         "set content_participants pc_klein,npc_mirabel",
         "set exposed '[\"npc_mirabel\"]'",
         "set at_threshold true",
         "set mentions pc_klein,npc_mirabel",
         "set time.advance_minutes 10",
         "set resolution 'Ela o derruba na cama e para em cima dele, no limiar'",
     ], """Ele atravessou o quarto e ela foi ao encontro dele no meio, porque Mirabel nunca esperava o golpe parada. O beijo foi o do pátio, a mesma raiva doce, mas agora sem pano entre os dois do lado dela: os seios firmes contra o peito dele através da túnica, a pele quente do dia inteiro de sol e de festa, o cheiro de vinho e de couro de cinto.

Ela puxou a túnica pela cabeça dele sem cuidado nenhum e jogou-a no suporte das armas.

— Pronto. Agora estamos iguais.

Empurrou-o pelo peito, com o mesmo pé de apoio que usava no treino, e Klein caiu de costas na cama larga, deixando-se derrubar. Ela riu outra vez, sem fôlego, e subiu nele, os joelhos firmes de cavaleira dos dois lados do quadril dele, a trança solta caindo sobre o peito dele como uma corda negra.

Ficou um instante assim, em cima, as mãos espalmadas no peito de Klein, sentindo o coração dele bater devagar demais.

— Eu disse que te derrubava. — A voz falhou no fim, pela primeira vez na noite. Ela se inclinou até a testa encostar na dele. — Agora não sei o resto. Me mostra.

E esperou.""",
     ["Seguir.",
      "Mostrar, devagar, sem pressa nenhuma.",
      "Inverter, deitá-la de costas e seguir.",
      "Dizer o nome dela inteiro, como ela disse no pátio.",
      "Perguntar: \"Tem certeza?\""])
save()

step("A noite de núpcias (beat 3, o ato sem corte)", "Mostrar, devagar, sem pressa nenhuma.", "social.intimacy", [
         "set intent.summary 'O ato, sem corte, devagar, como ele propôs'",
         "set intent.targets npc_mirabel",
         "npc npc_mirabel 'Aprende como aprende a espada: atenta, e depois sem pensar' --consent --uses {uses:npc_mirabel} "
         "--agent-state '{\"mood\": \"entregue\", \"intentions\": [\"Não pensar, pela primeira vez\"]}'",
         "set content_flags intimidade,sexual",
         "set content_participants pc_klein,npc_mirabel",
         "set exposed '[\"npc_mirabel\"]'",
         "set mentions pc_klein,npc_mirabel",
         "set time.advance_minutes 30",
         "set resolution 'O ato, em cena, devagar'",
     ], ACT.format(who="Mirabel"),
     ["Seguir.", "Dizer o nome dela.", "Parar e olhar para ela.", "Deixar que ela conduza agora.", "Abraçá-la e ficar assim."])
save()

step("A manhã", "Abraçá-la e ficar assim.", "social.intimacy", [
         "set intent.summary 'A manhã depois da noite de núpcias'",
         "set intent.targets npc_mirabel",
         "npc npc_mirabel 'Acorda com a testa encostada no ombro dele e fica calada, sem pressa de levantar pela primeira vez na vida' "
         "--consent --uses {uses:npc_mirabel} --agent-state '{\"mood\": \"em paz\", \"intentions\": [\"Treinar com ele hoje, como esposa e "
         "como espada\"]}'",
         "event social 'Klein e Mirabel passam a noite de núpcias juntos; de manhã ela não tem pressa de levantar' "
         "--actors pc_klein,npc_mirabel --importance 6",
         "set content_flags intimidade",
         "set content_participants pc_klein,npc_mirabel",
         "set mentions pc_klein,npc_mirabel",
         "set time.advance_minutes 30",
         "set scene.time_label 'manhã do dia 28, quarto de Mirabel'",
         "set resolution 'De manhã, Mirabel fica, calada, com a testa no ombro dele, e quer treinar com ele hoje'",
     ], """A manhã entrou pela janela sem cortina, que Mirabel nunca quis, e achou os dois do jeito que a ficha dela tinha dito, sem que ninguém tivesse lido: ela calada, com a testa encostada no ombro de Klein, a trança desfeita espalhada no travesseiro.

Não dormia. Ele sabia pela respiração.

Lá fora, alguém do pátio arrastava o poste rachado para fora, e ela abriu um olho, ouviu, e não levantou para brigar. Era a primeira manhã da vida dela em que não levantava com o sol.

— Vão trocar o poste — disse, enfim, a voz rouca.

— Você proibiu.

— Eu sei. — Fechou o olho de novo. — Deixa. Hoje eu não ligo.

Ficou mais um tempo assim. Depois, sem levantar a cabeça, achou a mão dele em cima do lençol e a apertou, com força demais, como o pai tinha feito no casamento.

— De tarde a gente treina — disse. — Eu quero o último palmo com a mão esquerda também. — Uma pausa. — E você vai ver.""",
     ["Prometer: \"Vou ver. Sempre.\"",
      "Puxá-la mais para perto e não deixar levantar.",
      "Perguntar o que ela quer da vida agora que é uma Caelwyn.",
      "Levantar primeiro e pegar as duas espadas de madeira.",
      "Ficar calado e só apertar a mão dela de volta."])
save()
print("\nfim: transcript em", OUT / "transcript.md")
