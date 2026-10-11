import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import *

H = [{"name": "Maré Silenciosa", "effect": "a água obedece sem canto e sem som (mapeada por efeito em água)", "discipline": "agua",
      "cost": "custo do rank", "rank": "rei", "stage": "inicial"}]
world("narra", pc_kw={"attrs": {"INT": 18, "CON": 18, "CAR": 22, "FOR": 14, "VIT": 16, "AGI": 14}}, heritage=H)
attempt(C, "aparência do PC", "OK", "creation.pc", intent={"type": "creation.pc"},
        state_changes=[op("rules", "set", PCF, "profile.appearance", "alto, cabelo branco cortado rente, olhos cinza-claros, cicatriz de queimadura no dorso da mão esquerda, casaco azul de barão")])
D = "world/domains/dom_brisa.json"
dom = {"id": "dom_brisa", "nome": "Baronia de Brisa", "escala": "baronia", "populacao": 2500, "capital": "loc_vila",
       "tesouro_copper": 400000, "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano",
       "sentimento": {"loc_vila": {"aprovacao": 55, "devocao": 40}}}
attempt(C, "domínio", "OK", "world.domain", intent={"type": "world.domain"}, state_changes=[create("rules", D, dom)])

MENU_A = ["Parar na barraca do ferreiro e ouvir a queixa sobre o preço do carvão", "Aceitar o pão que a padeira oferece e perguntar pela represa",
          "Subir até o vau para ver a água que os pescadores mencionaram", "Chamar Bruno e pedir o relatório da guarda sobre a feira",
          "Seguir para o salão do conselho antes do meio-dia"]
def menu_text(opts):
    return "\n".join(f"{i}. {o}" for i, o in enumerate(opts, 1)) + "\n6. Outra ação (descreva)"

# T-A presença pública (vida)
ta = turn(C, "Atravesso a praça na feira, a pé, sem escolta", "explore.walk")
narr_a = f"""O sino da feira ainda vibra quando a primeira cabeça se vira. Depois outra. O vendedor de sal para com a concha no ar; a conversa da barraca de tecidos morre no meio da palavra, e uma mulher de avental ergue o filho acima dos ombros para que ele veja o barão passar a pé, de casaco azul e cabelo branco, sem guarda nenhuma ao lado.

— É ele — sussurra alguém perto do poço. — O que segurou o rio.

Ninguém se aproxima de verdade. Abrem caminho meio passo antes do necessário, tiram o chapéu tarde demais, e um velho pescador, de mãos rachadas de sal, faz uma reverência torta que quase o derruba. A padeira estende um pão ainda quente por cima da banca, sem dizer nada, os olhos baixos e o braço firme.

Do lado do vau, dois pescadores discutem baixo e apontam para a água, que está mais escura do que deveria nesta época do ano.

{menu_text(MENU_A)}"""
pub = {"type": "social", "summary": "Edric atravessa a feira a pé e a praça para", "actors": [PC], "location": "loc_vila", "witnesses": ["npc_bruno", "npc_carla"], "importance": 3}
fill(C, ta, intent={"type": "explore.walk", "actor": PC, "summary": "presença pública na feira"}, events=[pub],
     state_changes=[op("world", "set", D, "sentimento.loc_vila.devocao", 45)], narrative=narr_a,
     menu={"options": MENU_A, "free": "6. Outra ação (descreva)"}, mentions=[PC, "loc_vila"],
     scene={"location": "loc_vila", "time_label": "manhã de feira", "present": [PC, "npc_bruno", "npc_carla"], "situation": "praça cheia", "last_image": "o pão quente sobre a banca"})
print("A:", apply(C, ta)["ok"])

# T-B liberação inicial épica
tb = turn(C, "Vou ao vau. Se a represa ceder, seguro a água — Maré Silenciosa, liberação inicial", "combat.cast")
r = E("cast", C, "--caster", PC, "--discipline", "agua", "--rank", "rei", "--release", "inicial", "--forma", "a maré sobe", "--turn", tb)
line, prov = r["data"]["line"], r["data"]["provenance"]
mana = r["data"]["cast"]
MENU_B = ["Descer até a fenda e ver de perto o que rompeu a pedra", "Mandar os pescadores tirarem as famílias da margem baixa antes do anoitecer",
          "Perguntar à barqueira de trança loira o que ela viu antes do estrondo", "Sentar na margem e deixar o corpo recuperar o fôlego",
          "Ordenar a Bruno que dobre a guarda na represa esta noite"]
narr_b = f"""A represa avisa antes de ceder: um estalo seco, de osso, que corre pela parede de pedra de uma ponta à outra. Os pescadores na margem ouvem e já estão correndo quando a primeira pedra salta como rolha.

Edric ergue a mão esquerda, a da cicatriz. Não há canto. O nome vem na voz dele, baixo, quase para si:

— Maré Silenciosa.

{line}
{prov}

O rio para. Não diminui, não recua — para, inteiro, uma parede de água marrom suspensa no meio do salto, sem som nenhum. As gotas que já tinham saltado ficam no ar como contas de vidro. O vento continua soprando e não as move. A luz atravessa a água parada e pinta o chão de verde.

Depois, devagar, a parede volta para o leito, como se alguém a tivesse dobrado e guardado.

Na margem, ninguém fala. Bruno está de joelhos sem lembrar de ter se ajoelhado. Carla tem a espada meio fora da bainha, contra nada. Uma barqueira alta, de trança loira até a cintura, larga o remo, e o remo afunda sem que ela perceba.

A primeira voz que se ouve é de uma criança, longe, na ponte: — A água obedeceu.

💧 mana {mana['mana_before']} → {mana['mana_after']}

{menu_text(MENU_B)}"""
ev = {"type": "world", "summary": "Edric detém o rompimento da represa do vau com a Maré Silenciosa, em liberação inicial", "actors": [PC], "location": "loc_vila",
      "witnesses": ["npc_bruno", "npc_carla"], "importance": 8}
fill(C, tb, intent={"type": "combat.cast", "actor": PC, "summary": "liberação inicial na represa"}, events=[ev],
     extra_ops=[op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 35, "reputacao": 75, "epithets": ["o que segurou o rio"]}})],
     rumors=[{"statement": "o barão de Brisa parou o rio no ar, sem dizer palavra", "origin": "loc_vila"}],
     narrative=narr_b, menu={"options": MENU_B, "free": "6. Outra ação (descreva)"}, mentions=[PC, "npc_bruno", "npc_carla", "loc_vila"],
     scene={"location": "loc_vila", "time_label": "tarde", "present": [PC, "npc_bruno", "npc_carla"], "situation": "margem do vau depois da represa", "last_image": "o remo afundando"})
print("B:", apply(C, tb)["ok"])

# T-C primeira aparição de Sigrun (vida)
sig = support.character("npc_sigrun", name="Sigrun", birth=(423, "outono", 2), location="loc_vila", attrs={"FOR": 14})
sig["profile"]["appearance"] = "alta, ombros largos de remadora, trança loira até a cintura, cicatriz fina atravessando o queixo, olhos verdes"
sig["profile"]["voice"] = "fala pouco, com sotaque do Norte"
tc = turn(C, "Pergunto à barqueira o que ela viu antes do estrondo", "social.talk")
MENU_C = ["Perguntar quem eram os homens da corda e para onde foram", "Pedir a Sigrun que o leve de barco até a base da represa",
          "Oferecer pagamento pelo remo que ela perdeu", "Mandar Carla seguir o rastro dos homens rio acima",
          "Voltar ao salão e convocar o conselho ainda hoje"]
narr_c = f"""A barqueira tira as botas encharcadas antes de responder, sem pressa nenhuma. De perto é mais alta que Edric, ombros largos de quem rema contra a corrente desde menina, a trança loira pingando até a cintura. Uma cicatriz fina atravessa o queixo, branca contra a pele queimada de sol. Os olhos são verdes e não desviam.

— Sigrun — diz, com o sotaque arrastado do Norte. — Do barco vermelho.

Ela aponta com o queixo para a base da represa, onde a pedra rachou.

— Antes do estrondo tinha dois homens lá embaixo, com corda e um saco. Não eram daqui. Pescador não usa bota de couro novo.

Sigrun cala e espera, as mãos abertas sobre os joelhos, como quem já disse o que tinha para dizer e agora quer saber o que o barão vai fazer com isso.

{menu_text(MENU_C)}"""
seen = {"type": "social", "summary": "Sigrun conta a Edric que viu dois forasteiros na base da represa antes do rompimento", "actors": [PC, "npc_sigrun"],
        "location": "loc_vila", "witnesses": ["npc_carla"], "importance": 5}
fill(C, tc, intent={"type": "social.talk", "actor": PC, "targets": ["npc_sigrun"], "summary": "Sigrun conta o que viu"}, events=[seen],
     state_changes=[create("rules", "entities/characters/npc_sigrun.json", sig)],
     knowledge_changes=[{"holder": PC, "item": {"belief": "Dois forasteiros de bota nova estavam na base da represa antes do rompimento", "about": ["loc_vila"],
                         "source": "told", "via": "npc_sigrun", "confidence": "medium"}}],
     narrative=narr_c, menu={"options": MENU_C, "free": "6. Outra ação (descreva)"}, mentions=[PC, "npc_sigrun", "loc_vila"],
     scene={"location": "loc_vila", "time_label": "fim de tarde", "present": [PC, "npc_sigrun", "npc_carla"], "situation": "margem do vau", "last_image": "as mãos abertas de Sigrun"})
print("C:", apply(C, tc)["ok"])

# T-D teste social com rolagem (vida)
td = turn(C, "[Persuasão · CAR] No conselho, defendo reconstruir a represa em pedra de cantaria, mesmo custando o dobro", "social.persuade")
r = E("check", C, "--actor", PC, "--skill", "persuasao", "--dc", "social:profissional", "--purpose", "convencer o conselho da vila a pagar a cantaria", "--turn", td)
rl = r["data"]
roll = rl["roll"]
ok = roll["degree"] in ("success", "critical_success")
MENU_D = ["Encomendar a pedra hoje, antes que alguém mude de ideia", "Chamar o velho da mesa do fundo e ouvir o que ele não disse em voz alta",
          "Pedir a Sigrun que vigie o vau com o barco dela esta noite", "Contar ao conselho o que Sigrun viu na base da represa",
          "Encerrar a sessão e caminhar sozinho até a ponte"]
narr_d = f"""O salão do conselho cheira a cera e a lã molhada; metade dos velhos ainda tem lama do vau nas botas. Ninguém se senta antes de Edric, e quando ele se senta o silêncio dura um pouco demais.

{rl['line']}
{rl['provenance']}

{"O tesoureiro da vila é o primeiro a ceder, batendo dois dedos na mesa como quem fecha negócio: — Em pedra, então. Que pelo menos dure mais que nós. Os outros concordam um a um, mais pela pressa de não ser o último do que por convicção." if ok else "O tesoureiro da vila cruza os braços: — Barão, com todo o respeito, a vila não tem o dobro. Tem a metade, e olhe lá. Dois velhos concordam com a cabeça; um terceiro olha para a janela, onde o rio corre manso, como se a resposta estivesse lá."}

No fundo da mesa, um velho de mãos manchadas não disse nada a reunião inteira, e continua sem dizer.

{menu_text(MENU_D)}"""
council = {"type": "social", "summary": "Edric defende a represa de cantaria no conselho da vila", "actors": [PC], "location": "loc_vila", "witnesses": ["npc_bruno"], "importance": 4}
fill(C, td, intent={"type": "social.persuade", "actor": PC, "summary": "conselho e cantaria"}, events=[council], narrative=narr_d,
     menu={"options": MENU_D, "free": "6. Outra ação (descreva)"}, mentions=[PC, "loc_vila"],
     scene={"location": "loc_vila", "time_label": "noite", "present": [PC, "npc_bruno"], "situation": "salão do conselho", "last_image": "o velho calado"})
print("D:", apply(C, td)["ok"])
rep = E("narration", C, "--last", "4")
for t in rep["data"]["turns"]:
    print(t["turn"], t["score"], [c["code"] + ":" + c["note"] for c in t["checks"] if not c["ok"]])
print("média", rep["data"]["average"], rep["data"]["failures"])
