# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-08 (leva 119): o OOC da dante da leva 119 está no topo, enviado ao SESSÃO; o da 118 foi aplicado pelo SESSÃO
> (T000235–T000236, commit 4a5fad4f). A klein segue com os dela (a 119 no topo da seção dela).

## dante_silbern: leva 119 (enviado ao SESSÃO em 2026-11-08; apagar quando ele confirmar o validate)

```
OOC: o engine mudou (leva 119, o recado nº 37 do Designer). Um turno meta.config, sem narrativa, e sirva o menu em aberto igual.
1. A lei do Lichtreich (palavra do autor, 2026-11-08: "o Lichtreich nunca foi escravista"). Grave a regra de mesa com o próximo id:
op append world/table_rules.json rules '{"id":"TR000N","scope":"dominio:dom_vale_freixo","text":"O Lichtreich nunca foi escravista (palavra do autor, 2026-11-08)","lei":{"tema":"escravidao","status":"crime"}}' --by world
Agora a lei de domínio vale no Vale inteiro (os cinco povoados), e ali a escravidão não conta para o 🌑: entra só como crime, por quem quebra a lei. O resto do Mundo Pleno segue no Vale (bordel, desejo pago, violência, tragédia). Os fatos retratados (F0104 a F0106) não aparecem mais como portadores.
2. O rótulo do gosto. Grave no Dante:
op set entities/characters/pc_dante.json profile.desire.taste_words '["extremamente grande"]' --by gm
Daqui em diante o apply recusa a palavra na ficha de outro e na prosa (TASTE_WORD), e o recap e o 💗 mostram "nunca a palavra". No mesmo turno, reescreva as fichas que ainda a têm (o validate avisa TASTE_WORD em cada uma): Frida (build, body, outfit), Irma e Tália (build). A forma que já está ali fica ("pesados e altos, que a fazem andar com os ombros um pouco para trás"; "que o colete curto não consegue esconder"; "que o corpete de seda mal segura"); onde o tamanho só existia no rótulo, ele vira o volume contra a mão, o espaço que ocupa no tecido ou o peso no passo, de cada uma. O outfit diz a roupa, não o corpo: "cortado largo no peito" basta.
3. Linhas de consequência: o apply agora recusa o turno de jogo em que um vínculo do NPC com o Dante muda sem a linha 🤝 (a recusa traz a linha pronta, "🤝 Frida: afinidade → confiança"), e o cast do Dante com custo sem a linha 💧. O "fica" (change 0) não pede linha. No /salvar, a revisão avisa BOND_CHANGED com cada 🤝 que mudou: mostre-as ao jogador no fechamento.
4. O 🌑 ganhou a outra face do Mundo Pleno (desejo com preço, pobreza, crime, preconceito de raça, doença) e o ecchi de situação (🌶️, a cada 10 cenas, zera só pelas flags exposicao ou nudez; rubor não conta). Um 🌑 por cena. Sem portador no estado, o aviso traz uma face como pergunta ao oráculo ("há aqui …?"), nunca cena pronta. Os contadores novos começam em 0.
5. Menu: o que é de um NPC (coisa, corpo, vida) se decide no turno, pelo dono, mesmo quando perguntam ao Dante; e duas opções com a mesma página seguinte são uma só.
Depois, o validate fica sem TASTE_WORD nem TASTE_WORDS_MISSING.
```

## dante_silbern: leva 117 (enviado ao SESSÃO em 2026-11-08)

```
OOC: o engine mudou (leva 117, achados [DEV] do T000225). Nada a migrar; sem retcon.
1. Vínculo: o 🫂 do turn new mostra na linha "com o PC" o vínculo com o nome do nível, o turno da última revisão e as
cenas desde ela (cena = dia e lugar com o NPC e o Dante juntos). Com 4 cenas sem revisão, o turno com ele na cena
recusa (BOND_STALE) até a linha em history no mesmo turno:
op append relationships/<npc> 'edges[to=pc_dante].history' '{"turn": "<T>", "change": 0, "why": "<o que as cenas mostraram>"}'
(0 = fica, com o porquê; ±1 junto do op inc no bond). Não revise a cada turno, como o cursor diz: revise quando a cena
mudou algo entre os dois, e o engine cobra no limiar. Não grave mais last_scene: nenhum código o lê.
2. NPC com vínculo 2+ que decide sem trajetória {procura, evita, oferece} (ou "não definida") recusa (TRAJECTORY_DUE).
Hans e Marta têm texto solto: na próxima decisão de cada um, --agent-state '{"trajectory": {"procura": "…", "evita": "…",
"oferece": "…"}}' tirado do texto velho.
3. O apply grava sozinho o last_relevant_turn da bênção do Dante que a narração nomeia (nome ou alias: Vislumbre,
Coleta de Mana Pura, Olhar do Rei). Os UNUSED_TRAIT que restam são reais: Grimório da Alma, Blut Arterie e Mestre de
Todas as Artes nunca aparecem na prosa. Quando a cena os usar (ver técnica nova, golpe carregado, aprender sozinho),
nomeie na prosa; não crie cena só para isso.
Os dois [Design] (a linha 🤝 na prosa e o menu com a decisão do companheiro) ficam com o Designer. Siga a mesa de onde
está (a S0005 abre com session open; sirva o menu em aberto igual).
```

## klein_caelwyn: leva 119 (colar na próxima vez que a mesa abrir)

```
OOC: o engine mudou (leva 119). Nada a gravar; só o que muda na condução.
1. O apply recusa o turno de jogo em que um vínculo de NPC com o Klein muda sem a linha 🤝 (a recusa traz a linha pronta, "🤝 Liese: afinidade → confiança"), e o cast do Klein com custo sem a linha 💧. O "fica" não pede linha. No /salvar, a revisão avisa BOND_CHANGED: mostre cada 🤝 ao jogador no fechamento.
2. O 🌑 ganhou a outra face do Mundo Pleno (desejo com preço, pobreza, crime, preconceito de raça, doença) e o ecchi de situação (🌶️, a cada 10 cenas, zera só pelas flags exposicao ou nudez). Um 🌑 por cena; sem portador, uma face como pergunta ao oráculo, nunca cena pronta. Os contadores novos começam em 0.
3. Menu: o que é de um NPC se decide no turno, pelo dono, mesmo perguntado ao Klein; duas opções com a mesma página seguinte são uma só.
```

## klein_caelwyn: leva 117 (colar na próxima vez que a mesa abrir)

```
OOC: o engine mudou (leva 117). O 🫂 mostra o vínculo de cada NPC com o Klein, a última revisão e as cenas desde ela;
com 4 cenas sem revisão, o turno com ele na cena recusa (BOND_STALE) até uma linha em history (change 0 = fica, ±1 com
o inc no bond). NPC com vínculo 2+ que decide sem trajetória {procura, evita, oferece} ou "não definida" recusa
(TRAJECTORY_DUE): Apeiron, Ariel, Aurel, Ithriel, Kira, Konrad, Liese, Lorenz, Margit, Mirabel, Seraphine e Thomas têm
texto solto; reescreva na próxima decisão de cada um (--agent-state). O apply grava sozinho o last_relevant_turn da
bênção que a narração nomeia (os Seis Olhos, o Bolso do Vazio). Sem retcon. Sirva o menu em aberto igual.
```

## klein_caelwyn: leva 115 (colar na próxima vez que a mesa abrir)

```
OOC: o engine mudou (leva 115). Chave fora do formato num pedaço do turno (evento, fato, rumor, know, decisão, op)
agora recusa (SCHEMA) dizendo o nome certo; antes ia solta ao ledger ou sumia calada. Nesta mesa, o "source" dos fatos
(T000183–T000200: quem fixou o fato) sumia: é fact … --by <quem>. Chave errada no turno sai com drop <campo>[n].<chave>.
Sem retcon. Sirva o menu em aberto igual.
```

## klein_caelwyn: leva 114 (recado nº 35; colar na próxima vez que a mesa abrir)

klein:
```
OOC: o engine mudou (leva 114). O interesse da NPC pelo PC rola só para NPC de um sexo do profile.desire.attracted_to
do PC, e o Klein não tem profile.desire: hoje nada rola na mesa (nem o corpo do gosto). Pergunte ao jogador, fora da
cena, por quem o Klein se atrai e o gosto dele, nas palavras dele, e grave num turno meta (op set pc_klein
profile.desire '{"attracted_to": [...], "taste": "..."}'). Depois disso, o CAR efetivo dele (22: provável 70, o "quer"
até 17) faz NPC nova e ficha antiga sem nada gravado sobre ele rolarem: 💞 quer (no mesmo turno, trajectory.procura),
segura (trajectory.evita), nota ou nem nota; na antiga, revela-se daqui em diante, sem retcon. Também: profile.stance
{admira, nao_suporta, teme} na NPC nova e nas principais quando entrarem em cena (o Gerhardt é o caso: o que ele não
suporta no neto); decisão por ela leva --stance <chave>, e nao_suporta/teme abrem o dramatica com o Klein. Trajetória é
{procura, evita, oferece} ou "não definida". Quem pesa com o Klein precisa de 2–3 topics para decidir em cena: Aurel,
Ithriel, Kira, Konrad, Liese, Margit, Odilia, Seraphine e Thomas ainda não têm. Sem retcon. Sirva o menu em aberto igual.
```

## klein_caelwyn: leva 107 (colar quando a mesa voltar)

```
OOC: o apply da memória persistente mudou (leva 107). Ele descartava calado a chave fora do formato: o "about" das
M0082–M0085 (T000187, T000188, T000193, T000195) sumiu. Agora o item leva só kind, text, importance, status, related
(ids), events e tags (palavras que o engine find acha); outra chave recusa (SCHEMA). Num turno meta (menu null),
devolva os ids pelo amend, que só acrescenta:
set memory.amend '{"id": "M0082", "note": "about do T000187, descartado pelo apply antes da leva 107", "related": ["npc_kira", "pc_klein"]}' --append
set memory.amend '{"id": "M0083", "note": "about do T000188, descartado pelo apply antes da leva 107", "related": ["npc_lorenz", "npc_mirabel", "pc_klein"]}' --append
set memory.amend '{"id": "M0084", "note": "about do T000193, descartado pelo apply antes da leva 107", "related": ["pc_klein"]}' --append
set memory.amend '{"id": "M0085", "note": "about do T000195, descartado pelo apply antes da leva 107", "related": ["loc_erlen", "quest_b_salteadores_leste"]}' --append
Sirva o menu em aberto igual.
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
