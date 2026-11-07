# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-07 (leva 103): a dante tem o OOC do recado nº 34 abaixo. Antes dele, a dante não tinha OOC pendente. A leva 99 está em uso desde o T000186, a leva 100 entrou no T000187 e
> a parte das levas 97/98 e 101 entrou no T000190 (meta.config: marks, outfit, silhueta e apparent_age de Gerard,
> Pernida e Rolf; validate sem erro, sem aviso de retrato). O que é "no próximo turno de cena" e "na próxima aparição"
> está no cursor da mesa (`campaigns/dante_silbern/RETOMAR.md`). Sobra só a klein.

## dante_silbern: leva 103 (recado nº 34; colar no SESSÃO)

```
OOC: o retrato dos poderes mudou (leva 103, recado nº 34 do Designer). O T000189 fica como está, sem retcon; vale do
próximo uso.
1. O cast na herança pede o poder: cast ... --discipline heranca --power "<nome>" (sem ele, HERITAGE_AMBIGUOUS). O poder
   vai ao registro e a 🎨 sai sempre.
2. O nome do poder sai na boca do Dante quando o canto é nome (o nome É o canto: "— Qual Kreis.") ou quando o gesto da
   assinatura diz o nome (Sankt Bogen: depois do verso, "— Sankt Bogen!"). Só no 💧 ou no menu não conta: o apply recusa
   POWER_NAME_UNSAID. O Schatten com o verso de sempre não cobra o nome.
3. Som do poder grande: no Sankt Bogen, no Auswählen e no Kirchenlied: Sankt Zwinger (a assinatura traz sino), coro,
   badaladas e sino são som do efeito: quem está na área ouve, reage e entra como testemunha; fora do scene.present, quem
   ouviu vira rumor e fama pelas regras de sempre (social.json#fame.gain). Na Cura (Kirchenlied: Extra Healing), o coro
   continua só do Dante.
4. Num turno meta, grave o gesto na assinatura destes 6 poderes do Dante (campo gesto, até 60 caracteres):
   - Sankt Bogen: "grita o nome; cai calmo ao lado da flecha"
   - Kirchenlied: Sankt Zwinger: "diz 'Kirchenlied…' e o nome; braços abertos"
   - Sankt Altar: "uma mão só; fecha os dedos como quem agarra"
   - Heilig Pfeil: "um dedo aponta; sem arco"
   - Auswählen: "diz só o nome"
   - Blut Vene Anhaben: "não recua; defende e agarra na mesma batida"
5. No mesmo turno, no ## Trilha do memory/narration_dna.md, troque "coro e badaladas dentro da prosa, presos ao que
   acontece, que só Dante ouve, como no Kirchenlied do T000132." por "coro e badaladas dentro da prosa, presos ao que
   acontece: no poder cuja assinatura traz sino, coro ou badalada (Sankt Bogen, Auswählen, Sankt Zwinger), a área ouve;
   na Cura (Kirchenlied: Extra Healing, T000132), só Dante."
6. No gm/index.json da mesa, entrada nova:
   when: "Sankt Bogen, Sankt Altar, Auswählen, Blut Vene, Kirchenlied, Sankt Zwinger, Heilig Pfeil, Qual Kreis, poder
   Quincy, gesto, som do poder"
   see: ["gm/quincy_assinaturas.json"]
   note: "clipes vistos pelo Mestre da Silverhawk: antecipação, impacto, resíduo, som, cor e gesto; o que a campanha mudou
   vale sobre o clipe"
7. A roupa dos Quincy pelo cânone (Bleach Wiki: Wandenreich, Yhwach), no mesmo turno meta, com fato e outfit. Nada de
   broche nem de estrela no peito:
   - fato da mesa, o uniforme do Lichtreich: "casaco branco longo, trespassado, com alças nos ombros e peitilho branco
     abotoado; cinto preto de fivela trabalhada; calça branca e botas de cano; os botões trazem a cruz de cinco pontas;
     muitos usam quepe branco de pala preta com a cruz na frente. O manto branco até o tornozelo, com a cruz nas costas e
     capuz, é de posto: chega quando o Dante dá um posto ou uma Letra (decisão do autor, 07/11)";
   - pc_dante, profile.outfit, o do Yhwach: "casaco branco longo, trespassado, com a cruz de cinco pontas no meio, punhos
     e lapelas largos abotoados; calça branca e botas de cano; manto preto-bordô até o tornozelo, gasto na barra, com fita
     vermelha junto ao pescoço, preso à esquerda por um botão grande". Tire do appearance a roupa de filho de taverneiro;
   - Rolf e Frida, profile.outfit: o uniforme do fato, ajustado ao corpo de cada um, sem o manto (ainda não têm posto). O
     casaco de couro do Rolf sai; a túnica até a coxa da simulação da leva 101 não vale; os botões de osso do T000172
     viram os da cruz;
   - Gerard e Pernida ficam com a roupa de hoje (o visual do anime, decisão do autor, 07/11);
   - no gm/index.json, outra entrada: when: "uniforme, branco dos Quincy, manto, quepe, roupa Quincy, vestir de branco,
     recruta"; see: o fato; note: "pelo cânone; sem broche nem estrela no peito".
```

## dante_silbern: leva 104 (o achado da fama do T000191; colar no SESSÃO junto com o da leva 103)

```
OOC: a fama dos rumores mudou (leva 104, o seu achado do T000191). Só a operação de fama que cita o id do rumor no reason
o paga ("R0009 arco sobre o labirinto, centenas"), na conta do 'as' dele; mudar a conta por outro motivo não paga rumor
nenhum. O seu T000191 já citava todos. Pela regra nova ficam devidos R0001, R0002 e R0003, e o próximo turno de cena
recusa (FAME_OVERDUE) até este turno meta:
set rumors '{"rumor": "R0001", "fame_settled": "pago pelo público direto no T000024 (dezenas na guilda), antes de o reason citar o rumor"}' --append
set rumors '{"rumor": "R0002", "fame_settled": "pago pelo público direto no T000044 (abate A na guilda), antes de o reason citar o rumor"}' --append
set rumors '{"rumor": "R0003", "as": "Dante Silbern", "as_why": "o líder dos Quincy é o Dante pelo título; pago na conta dele no T000191"}' --append
Trocar a conta de um rumor já marcado agora é assim: "as" com o nome (ou o verdadeiro) e "as_why" com o motivo; fica em
as_changed. A fama já paga não se move sozinha: mova com operação que cite o rumor.
Rumor novo que cita o Dante pelo título do grupo ("o líder dos Quincy") na conta dos Quincy pede --as-why "<por que é da
casa>" (RUMOR_NAME); sem motivo, vai com --as Dante Silbern. O R0004 (o duelo do Gerard e o líder curando no fim) fica
como está, na conta Quincy.
```

## dante_silbern: leva 105 (o achado da cúpula do T000193; colar no SESSÃO)

```
OOC: a cúpula do Blut Vene entrou no engine (leva 105, o seu achado do T000193). Num turno meta (meta.config):
op set pc_dante abilities.traits[id=blut_vene].mechanics '{"always_on_barrier": "barreira", "barrier_over_others": true}' --reason "OOC leva 105: anhaben_over_others vira barrier_over_others (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)" --by rules
O que o anhaben_over_others dizia já está no effect do traço (na vista, sem mana, sem canto, devora o feitiço que a
toca); o TRAIT_INCOMPLETE some. Golpe ou feitiço contra quem o Dante cobre: engine attack --target <aliado> --cupula
pc_dante (com --cast também). A barreira do próprio aliado age antes; se ele não tem ou ela cai, a do Dante, com a régua
dela: até imperial sem custo; acima, a mana do rank do golpe sai do Dante; sem ela, cai e o golpe passa. Abrir a cúpula
não custa nem gasta reação, e cobre quantos ele escolher no mesmo local.
```

## klein_caelwyn: levas 97 e 98 (colar quando a mesa voltar; ainda não usado)

OOC: o engine mudou (leva 97, commit 1393798d). Recompensa vencida recusa o turno de cena (REWARD_OVERDUE; o E000301,
feito B, já venceu: entregue, marque a data ou adie uma vez com set reward_deferred "<motivo>"). Fama devida rumor a rumor
(FAME_OVERDUE no 2º turno de cena depois da chegada; quitação com fame_settled). Migração num turno meta:
set rumors '{"rumor": "R0014", "as": "Wyn"}' --append
set rumors '{"rumor": "R0015", "as": "Wyn"}' --append
Depois, decida o R0013 (a audiência; renome 60 do herdeiro em Ars: grave ou quite com motivo) e o R0015 (o bando da
estrada leste, na conta do Wyn: grave ou quite). O OOC da leva 92 (texto no topo de dev/achados_feitos.md) também espera.
Leva 98: NPC adulto novo nasce com profile.marks (2+) ou o apply recusa (PORTRAIT_MARKS); quem já tem ficha ganha as marcas
pelo aviso, quando aparece (sem migração em massa). Marco de arco: rules/progression.json#arc_milestone.
Leva 101 (recado nº 33): NPC adulto novo nasce com profile.outfit (OUTFIT_MISSING recusa, junto das marcas); ficha antiga
avisa quando aparece: grave o outfit e tire a roupa do appearance e do build. A linha de quem entra (e de todos quando o
local muda) traz "veste:". A Ithriel e a Nadia pedem profile.apparent_age (a Ithriel: 25, a ficha já diz "corpo de uns
vinte e cinco anos"); grave na próxima aparição de cada uma.
Leva 104 (fama de rumor): só a operação de fama que cita o id do rumor no reason o paga. Pela regra nova ficam devidos
R0001–R0005, R0007, R0008 e R0013 (antigos, pagos sem citar ou nunca), e R0014 e R0015 pagos na conta do Wyn sem 'as' (os
dois "set rumors ... as Wyn" acima resolvem). No turno meta da volta, para cada antigo: pague com operação que o cite ou
quite com motivo (set rumors '{"rumor": "R0001", "fame_settled": "<motivo>"}' --append); o turno de cena recusa até lá.
