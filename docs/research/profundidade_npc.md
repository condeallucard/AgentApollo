# A profundidade do Grok: o NPC decide pelo que quer (2026-10-21)

Pedido do autor: "o Grok surpreende na profundidade, na criação de história. Os personagens lembram, ele não parece que
quer que eu sempre ganhe" (o Mestre como Demiurgo, que dá forma ao mundo sem ser um deus dentro dele); manter o tamanho
e a agilidade daqui. Comparação da `dante_silverhawk` (Grok, `origin/mestre-grokbot` `3fb2ddb`) com a `klein_caelwyn`
(Claude, até T000211). As duas mesas leem as **mesmas regras**: a diferença é de execução, não de texto.

## 1. Medido

| Últimos 20 turnos narrados | Grok | Claude |
|---|---|---|
| Palavras de prosa por turno | 723 | 331 |
| Falas por turno | 7,1 | 3,9 |
| Auditoria automática (`engine narration`) | 98% | 96% |

| Últimos 40 turnos aplicados | Grok | Claude |
|---|---|---|
| Decisão de NPC que cita o que ele sabe (`uses_knowledge`) | 100% | 8% |
| Decisão que muda humor ou intenção | 98 de 98 | 0 de 120 |
| Conhecimento gravado | 122 | 53 |
| Eventos sem o PC presente | 7 | 1 |
| Perguntas ao oráculo | 1 | 9 |

| Campanha inteira | Grok (101 turnos) | Claude (208 turnos) |
|---|---|---|
| Testes sociais (persuasão, intimidação, intuição) | 13 | 6 |
| Mentira de NPC gravada (`accurate: false`) | 4 | 1 |
| Eventos com morte | 4 | 8 |
| Fatos gravados / NPCs criados | 73 / 14 | 185 / 41 |
| Perguntas ao oráculo | 7 | 92 |

Leitura: o daqui grava **mais** mundo e mais violência, mas decide a trama no dado ("Jost foi ameaçado?", "o nome é o
do valete?", "há homens de Bodo no moinho?") e não pelo plano de quem age; o NPC reage ao PC e não persegue o que quer.
O Grok roda o papel NPC em toda decisão (lê o `knows`, decide "pela trajetória", grava humor e intenção novos): o NPC
acumula vontade, e a história "anda sozinha" (alguém age, algo chega). Parte da diferença é do jogador: a mesa do Dante
pede turno composto; a da Klein joga lance a lance (o jantar com Lorenz ocupa T207–T210).

O engine alimentava o GM com o PC (📏, 🌌, 🎭, 🎁) e nada dos NPCs da cena.

## 2. Régua de fora

- **Apocalypse World, "Sometimes, disclaim decision-making":** o MC não decide o resultado pela própria vontade; passa a
  decisão ao NPC (o que ele faria pelo que quer), aos jogadores, a um relógio ou a uma pergunta de aposta, e joga para
  descobrir ([Daily Apocalypse #48](https://daily-apocalypse.com/daily-apocalypse/48-sometimes-disclaim-decision-making);
  agenda e princípios em [Gnome Stew](https://gnomestew.com/the-gms-agenda-and-principles/)).
- **Dungeon World, princípios do GM:** "Give every monster life" (motivação própria), "Name every person", "Be a fan of
  the characters" (torcer, sem empurrar), "Think offscreen, too" ([Roll20, The GM](https://roll20.net/compendium/dw/Rules:The%20GM)).
- **Blades in the Dark:** cada facção tem objetivo de longo prazo e relógio que anda no downtime
  ([Roll20, The Faction Game](https://roll20.net/compendium/BITD/The%20Faction%20Game)). Aqui já existe
  (`gm_conduct.md` §3, relógios de facção).

As regras daqui já dizem isso (`agents/npc.md` "Persegue os próprios objetivos"; `gm/knowledge.md`, citar os ids):
faltava o engine pôr a vontade e a memória do NPC na frente do GM, e notar quando ela para.

## 3. Decisões do autor (pop-up de 2026-10-21, todas pela recomendação)

1. **`turn new` mostra os NPCs da cena (🫂):** humor, o que quer (intenções; sem elas, o objetivo ativo), o passo ativo
   do plano e as 2 lembranças mais recentes dele **de antes de hoje** sobre quem está ali, com o K para citar (o de hoje
   o GM já tem na cena). `engine/memory.py#npc_lines`; `rules/social.json#npc_in_scene`.
2. **`NPC_STATIC`, aviso no `apply`:** NPC que decide 3 vezes seguidas sem mudar humor, intenção, plano, objetivo ou
   trajetória (na decisão, `--agent-state`, ou por op no agent state) ganha aviso, e de novo a cada 3. Contador em
   `agent_state/<npc>.json#static_decisions`. Medido nos últimos 60 turnos: 0 no Grok, 49 aqui.
3. **O patrono entra como qualquer NPC** (15 dos 49 avisos daqui são do Apeiron: o comentário igual no fim de todo turno
   é o tique das duas mesas).

## 4. Fora

- **Checagem de frase repetida em turnos seguidos:** ruído nas duas mesas (a fala escolhida ecoa na narração seguinte;
  o texto das perguntas de mistério se repete). A rubrica já cobre o gesto repetido.
- **Checagem do oráculo por NPC citado:** não separa as mesas (3 de 7 no Grok, 18 de 92 aqui); o problema é o volume, e
  o remédio é decidir pelo plano do NPC (o bloco 🫂). A regra já existe: o oráculo nunca responde o que um NPC quer
  (AGENTS §8).
- **Regra de menu "caminhos, não tons":** a lista de fontes já está em `narration.md` §6.4; em conversa, opções que
  respondem à mesma pergunta são o estilo BG3.
- **Texto de regra novo:** nenhum (orçamento a 15 bytes do teto; o engine ensina pelas próprias linhas).

## 5. Também nesta leva

Achado klein_caelwyn T000211: id de agendado repetido (SCH0007–SCH0009, escritos à mão antes do id do engine). O
`--fulfills` fecha o aberto com aquele id; o `apply` recusa id repetido novo (`SCHEDULED_DUP_ID`).
