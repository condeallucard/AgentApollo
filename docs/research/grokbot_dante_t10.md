# Achados do Grok Bot, `dante_silverhawk` T000010 (2026-10-18)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`76fabf3`), 6 itens; 4 com sugestão, 2 só de registro. Decisões
do autor pelo pop-up de 2026-10-18, todas as recomendadas. Registro de cada um em `dev/achados_feitos.md`.

## 1. Iniciativa marcada para um período

**Causa.** `next_initiative` só tinha `day`; `world.initiative_due` comparava o dia e nada mais. O Leon marcou a conversa
"depois do desjejum" (dia 162001) e o salto até 00:15 do mesmo dia já a listou como vencida, horas antes.

**Medido.** 10 `next_initiative` gravados nas duas mesas (8 na `klein_caelwyn`, 2 na `dante`); só o do Leon marca hora
(os outros três que citam período ou refeição, Mirabel, Thomas e Edric, falam do que o NPC já fez). O agendado já tinha a hora: 5 de 19 na Klein e 1 de 3 na
Dante usam `at`, e o conselho "de manhã" fechado à meia-noite (T000125) foi o mesmo erro.

**Referência.** Agenda de NPC por blocos do dia (Ultima V e VII: dormir, comer, trabalhar, taverna;
[Ultima Codex, NPC Schedules](https://lycaeum.ultimacodex.com/npc-schedules/)). O relógio de ameaça do Apocalypse World
anda por segmentos, não pela hora do dia
([The Daily Apocalypse, Threat Countdown Clocks](https://daily-apocalypse.com/daily-apocalypse/85-threat-countdown-clocks));
aqui ele é o ciclo de `next_initiative`, e a hora vem do mesmo vocabulário do agendado.

**Ficou.** `next_initiative.at` (período de `calendar.json#day_periods`, `SCHEMA` fora dele). No próprio dia a iniciativa
só vence no começo do período; a virada do dia não a lista; o turno que anda horas a lista uma vez, quando o relógio
chega lá; o `recap` segue o relógio. Réplica na cópia da `dante`: com `at: "manhã"`, o Leon some da lista às 00:15 e
volta às 06:00. A outra opção (encontro como agendado com `--agenda`) foi descartada: a intenção do Leon o faria vencer
à meia-noite do mesmo jeito (quem tem motivo próprio vence no próximo tick).

## 2 e 3. Bênção oferecida sem estado; oferta que repete uso de bênção concedida

**Decisão do autor.** A bênção pequena é passageira ("vai embora"); o que fica é a melhoria por marco (`traits[].stage`,
`BLESSING_STAGE`, já existe), e o patrono dá quando quiser. Status de oferta ou regra de "não repetir uso" seria regra
moldada num patrono só (não agnóstica). Fecha sem regra nova.

**Medido.** 8 bênçãos na `klein_caelwyn`, 7 pequenas: 3 viraram traço permanente (`bencao_olho_de_milis`,
`bencao_mentira_de_walter`, `bencao_rastro_carrocas`, "some depois desse teste") porque `gm/patron.md` mandava toda
bênção concedida para `abilities.traits`. A frase agora: só a grande e a de marco viram traço; a pequena fica no evento e
some no uso (o mesmo na skill `rpg-patron`). Bytes de regra: 3 a menos.

## 4. Rumor em duas camadas

**Causa.** O rumor só nascia hoje (`started_day` = dia do apply). O rumor vago de anos atrás não tinha como entrar com a
data dele, e o mestre o escreveu à mão como conhecimento da região.

**Medido.** 4 rumores antigos escritos à mão como conhecimento regional (`source: rumor`, sem `via`): K0025 da `dante`
(a luz azul) e K0017, K0018, K0280 da `klein_caelwyn`. Nenhum está em `world/rumors.json`, nenhum saiu do lugar onde
foi escrito; o fio da `dante` diz que Wishiru já fala da luz azul, mas `_region_loc_wishiru` não sabia nada.

**Referência.** As tabelas de rumor dos módulos clássicos: o que já corre na cidade antes do jogo, verdadeiro, falso ou
quase verdadeiro ([Burn After Running, rumour tables](https://burnafterrunningrpg.com/2021/08/25/heard-about-the-dungeon-a-rumour-tables-hack/);
a do Keep on the Borderlands gira quase toda em torno das Cavernas do Caos,
[Prismatic Wasteland](https://www.prismaticwasteland.com/blog/the-keep-on-the-borderlands-is-full-of-lies)).

**Ficou.** `rumors[].started_day` no passado (`turn add rumor --since -N|<dia>`): o alcance conta desde aquele dia, o
que o tempo já cobriu chega no mesmo apply (conhecimento regional e linha 🗣️), o resto viaja pelo tick; dia no futuro é
`SCHEMA`. A fama do mesmo turno já aceitava a cadeia da origem (o alcance só sobe por ela). Réplica na cópia da `dante`:
o rumor vago com `--since -1460` chega a Vila Alva, Wishiru, Asura e ao continente no mesmo apply.

**A parte menor (o R0001 "chegou" à origem um dia depois).** É a regra (`social.json#rumor_propagation`, mesmo
assentamento: 1 dia): o rumor nasce com quem viu e vira conversa do lugar no dia seguinte. Com a origem nascendo
entregue, uma cidade inteira saberia no mesmo instante. Só a linha mudou: "espalhou-se em <origem>, a origem".

## 5 e 6. Só registro

Revelação por ação em vez de teste (Edric, pelo `wants`; o teste seria 2+ faixas, casual) e o Leon filho de Greta
(conferido nas fichas): nada a mudar.
