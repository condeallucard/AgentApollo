# OOC pendente do Dev (apagar quando o autor confirmar que colou)

> 2026-11-09 (leva 122): o OOC da dante da leva 121 já foi aplicado (T000242, os avisos zeraram); o da 122 é só aviso, sem nada a aplicar. A klein segue com os dela (a 120 no topo da seção dela).

## don_asura: leva 130 (na branch codex/leva130; colar depois da integração)

```
OOC: Leva 130. skip_requested só aceita texto não vazio com as palavras do jogador que pediu o pulo; não use true, número ou lista (SKIP_REQUEST_TEXT). Paráfrase continua válida. Se não conseguir conduzir uma cena, siga gm/limite_do_modelo.md: diga o limite em OOC; antes de escrever, o jogador escolhe outra ação ou outro agente/modelo; com proposto/dados, informe id e fase, preserve-os para quem continuar; depois de aplicado, informe o que já está aplicado e deixe a apresentação para quem continuar, sem reaplicar, resselar ou editar. Não use flags de corte/pulo, interrupção ou recusa de NPC para encobrir o limite. WORKSPACE_DIRTY avisa edição técnica sem commit no checkout: informe em OOC e deixe o conserto ao Dev em worktree; o aviso não bloqueia o turno. Sirva o menu em aberto igual.
```

## Mesas: leva 129 (no main em 11/11; don_asura: entregue ao autor em 11/11; dante: por colar)

```
OOC: Leva 129 no engine. Citar um NPC só nas linhas 🔮/⚙️/🎲 (como no menu) não conta mais como aparição e não grava last_appearance_turn, inclusive do patrono; aparição real continua sendo a prosa ou o evento. Em state_changes, caminho com drive do Windows (C:/...) agora é recusado com PATH_ESCAPE: use sempre o caminho relativo à campanha. Nada a aplicar na campanha. Sirva o menu em aberto igual.
```

## don_asura: leva 128 (para a Sessão-Don)

```
OOC: o engine mudou (leva 128). O Grande Sábio agora é patrono E Dádiva Suprema ao mesmo tempo. Sem retcon: T000014 a T000016 ficam como estão.
1. Aplique o ajuste: python3 -m engine turn new don_asura --type meta.config --input "OOC: o Grande Sábio é patrono e Dádiva Suprema"; python3 -m engine turn add don_asura < dev/ooc-leva128-don_asura.txt; python3 -m engine apply don_asura <turno>.
2. Daqui em diante leia a linha 🧠 de cada turn new. O que ela traz sai sem dado e sem marco, com a mana do Don. O Sábio sabe tudo o que o Don viveu, antes da mesa também. O que o Don vê ou analisa ele aprende na hora: grave em abilities.heritage com anchor grande_sabio. Magia que a vida do Don justifica não se nega por faltar na ficha: grave e entregue.
3. «Negativo» e «espera o marco» agora pedem npc --refused "<limite:id|barreira:E…|resposta>|<o que negou>", ou o turn add recusa. Os limites de hoje: pensamento literal e separar/sintetizar (Rafael), criar do nada (Manas). Somar habilidades que o Don já tem pode agora.
4. Acrescente ao DNA: «o Grande Sábio é apelão: quase nunca falha; o padrão dele é Confirmado, Resposta e Análise concluída».
Sirva o menu em aberto igual.
```

## don_asura: leva 127 (para a Sessão-Don)

```
OOC: o engine mudou (leva 127; responde ao achado [DEV] do T000011). Sem retcon de evento, nada a refazer na mesa.
1. O `retomar` (e o `session review`) não cai mais com `op set relationships/<npc> edges <lista>`: a lista com a aresta para o PC conta como revisão, igual ao append. O T000011 (Flora e Nora) fica como está.
2. O cursor da mesa já tinha sido escrito antes do erro; só a revisão da sessão se perdeu. Ao fechar (/salvar ou /sair), ela agora sai inteira: o 🎁 do E000003 (o dragão, rank S, sem recompensa marcada) e os 4 ganchos dos fios tocados.
3. Para o engine novo chegar à mesa: git fetch origin claude/sharp-hamilton-phlddq && git merge -X theirs --no-edit origin/claude/sharp-hamilton-phlddq (o -X theirs resolve o dev/achados.md e o dev/achados_feitos.md, os únicos em conflito; o save da mesa não é tocado; traz também a leva 126: o peito comparado a objeto é recusado; as fichas da don_asura já estão pela régua desde o T000005).
Siga a mesa de onde está; sirva o menu em aberto do T000011 igual.
```

## dante_silbern: leva 126 (para dar ao autor)

```
OOC: o engine mudou (leva 126; responde ao achado da don_asura: o peito comparado a objeto passava como régua). Sem retcon de evento.
1. O peito na ficha (profile.chest e a frase do peito no build e no body) se mede pela régua (cm ou mãos) e pela proporção no corpo dela. «do tamanho de um melão», «pesado como um odre», «largas como um pires» são recusados (BODY_MISSING) na ficha nova, na tocada e na ficha antiga que aparece num turno fora de meta; o validate avisa.
2. Na dante, 8 fichas têm objeto e travam o turno em que aparecerem: Anke (chest.size e build: tigela), Elin (chest.size: cântaro), Frida (chest.size e build: moringa), Greta (chest.areolae: pires), Gunda (chest.size e build: melão; chest.areolae: moeda), Liesel (chest.size: bilhas e corpete; chest.areolae: tigela e concha), Lotte (chest.size e build: laranja), Magda (chest.size: odre).
Conserte as 8 agora, num turno de mesa, antes da próxima cena. Troque só o trecho do objeto: mantenha o grau e a medida que a ficha já tem; onde não há cm, dê a medida coerente com o grau e a proporção no corpo dela (ombros, costelas, tronco, cintura, a mão dela ou a de um homem). O resto da ficha fica igual; o build mantém a altura e a palavra do gosto onde já tem.
python3 -m engine turn new dante_silbern --input "OOC: leva 126, o peito sem objeto" --type meta.config
python3 -m engine turn add dante_silbern <<'FIM'
op set npc_magda profile.chest.size "<o texto novo, pela régua>" --by gm --reason "leva 126: a régua, sem objeto"
(uma linha op set por campo da lista acima: profile.chest.size, profile.chest.areolae ou profile.build)
set resolution mesa
set narrative "OOC: as fichas do peito pela régua (leva 126)."
FIM
python3 -m engine apply dante_silbern <o turno>
python3 -m engine validate dante_silbern
Se o turn add recusar uma ficha com BODY_MISSING, falta um campo dela (o chest e o build se consertam juntos). Depois, nenhum BODY_MISSING de objeto no validate.
3. O TASTE_WORD_BARE pede «a régua ou a proporção», não mais «do tamanho de quê».
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## dante_silbern: leva 125 (dado ao autor em 2026-11-09)

```
OOC: o engine mudou (leva 125; responde aos 3 achados [DEV] do T000262 e do T000263).
1. A troca do autor vence o dado: com a Magda em cena, o turn new/turn add não regrava mais profile.temperament nem profile.guard pelo dado do log (vale para todo campo trocado por meta.retcon com reason retcon:autor:, e também para o profile.pc_interest). O contorno 'op set npc_magda profile.temperament fetiche' acabou: não o use mais e tire-o do cursor no próximo /salvar.
2. PORTRAIT_OFFICE: as palavras das marcas contam só depois de artigo ou preposição (o nome, não o verbo). O «cobre» do avental da Gunda não avisa mais; nada a refazer na ficha.
3. Rumor: a rota gravada num povoado vale nos dois sentidos (rumor_propagation.routes). O R0011 (Ars) não tinha Freixo no alcance porque a rota Freixo–Ars está só em loc_vila_freixo. Refaça o alcance dele num turno de mesa, antes da próxima cena (testado numa cópia: Freixo entra no dia 162043, Ars +1 e a rota +22):
python3 -m engine turn new dante_silbern --input "OOC: leva 125, alcance do R0011" --type meta.retcon
python3 -m engine turn add dante_silbern <<'FIM'
set rumors '[{"rumor": "R0011", "reach": "refazer", "weight": "comum"}]'
set resolution mesa
set narrative "OOC: o R0011 chega a Freixo pela rota de 22 dias (leva 125)."
FIM
python3 -m engine apply dante_silbern <o turno>
Depois, siga a mesa de onde está; sirva o menu em aberto igual.
```

## dante_silbern: leva 122 (dado ao autor em 2026-11-09)

```
OOC: o engine mudou (leva 122; responde ao achado do TIME_LABEL_CLOCK do T000243). Nada a aplicar; sem retcon.
1. O rótulo da cena vale pelo período que o abre: "manhã do dia 23, … com a grande mesa anunciada para o entardecer" às 10:21 não avisa mais. O período depois de "para o/a" é compromisso e não conta; "antes do amanhecer" continua sendo a hora da cena.
2. O rótulo pode citar o horário de um compromisso ("para o entardecer", "para a noite"); a hora da cena é o período do começo.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## dante_silbern: leva 121 (aplicado no T000242)

```
OOC: o engine mudou (leva 121; responde ao achado do 🌹 do T000241). Sem retcon.
1. O temperamento e a guarda (🌹) rolam só para NPC adulta de um sexo do profile.desire.attracted_to do Dante (hoje, mulheres): homem e quem não é m nem f não rolam, nem na primeira cena com ele. O item 4 do OOC da leva 120 ("de qualquer sexo") não vale mais. Gerard, Rolf e Pernida rolaram fora da regra (o validate avisa TEMPERAMENT_OFF_RULE): tire num turno de mesa, antes da próxima cena:
python3 -m engine turn new dante_silbern --input "OOC: leva 121, temperamento fora da regra" --type meta.config
python3 -m engine turn add dante_silbern <<'FIM'
op remove npc_gerard profile.temperament --by gm --reason "leva 121: fora do 🌹 (o Dante só tem romance com mulheres)"
op remove npc_gerard profile.guard --by gm --reason "leva 121"
op remove npc_rolf profile.temperament --by gm --reason "leva 121: fora do 🌹"
op remove npc_rolf profile.guard --by gm --reason "leva 121"
op remove npc_pernida profile.temperament --by gm --reason "leva 121: fora do 🌹 (andrógino e sem sexo)"
op remove npc_pernida profile.guard --by gm --reason "leva 121"
op remove npc_pernida profile.fetish --by gm --reason "leva 121"
set resolution mesa
set narrative "OOC: temperamento de Gerard, Rolf e Pernida retirado (leva 121)."
FIM
python3 -m engine apply dante_silbern <o turno do turn new>
O apply aceita o remove só nessas fichas e recusa gravar de novo. Nada do que saiu deles vai para a narração. A Frida fica como está.
2. Quando um homem rolar (numa mesa em que o PC deseja homens), o 🌹 e o 🫂 dizem o rótulo no masculino (tímido, curioso, inteiro); o id gravado é o mesmo.
Siga a mesa de onde está; sirva o menu em aberto igual.
```

## dante_silbern: leva 120 (enviado ao SESSÃO em 2026-11-08)

```
OOC: o engine mudou (leva 120, recado nº 38 do Designer; responde ao achado do TASTE_WORD do T000240). Sem retcon; nada a migrar de uma vez.
1. A palavra do gosto volta. Na ficha de outro, "extremamente grande" pode estar ao lado da forma: a frase com o rótulo pede comparação (do tamanho de quê: "maior que a mão aberta", "do tamanho de", a medida), senão o apply recusa a ficha nova ou tocada (TASTE_WORD_BARE). Na prosa, o rótulo sai no máximo uma vez por pessoa no trecho, no mesmo turno ou nas 3 últimas aparições dela; a segunda recusa (TASTE_WORD_REPEAT). No resto, a forma de cada uma.
2. O peito tem campo próprio na NPC adulta do gosto: profile.chest {shape, size, areolae, nipples}, pelas quatro perguntas (tamanho com comparação, cor com referência, forma e relevo, o que fazem). O tamanho e as aréolas sem comparação ("largas e redondas") recusam. Frida, Irma, Tália, Liesel e Elin, e as outras, ganham o chest quando cada uma reaparecer (o aviso BODY_MISSING lembra); o traço único de cada uma pode sair dali. O body fica com pele, ventre e pelos; pele sem marca também é resposta.
3. Marcas: 2 ou mais, de famílias diferentes, nenhuma obrigatória (voz, cheiro, gesto, adorno, roupa e atitude valem; nenhuma marca na pele é obrigatória). A recusa e o aviso mostram as 2 famílias menos usadas na mesa; PORTRAIT_COMMON avisa quando a imagem já está em mais de 1/4 das fichas (hoje cicatriz em 10 de 19 e sarda em 6). Nenhuma ficha se reescreve só por isso.
4. Toda NPC adulta, de qualquer sexo, ganha do dado o temperamento (carinhosa, libido alta, fetiche, exibicionista, conduz, entrega, curiosa) e a guarda (nenhuma, tímida, reservada, pouco interesse): a nova no turn add, a antiga na primeira cena com o Dante (linha 🌹). Com guarda, grave no mesmo turno profile.guard_line (como os dois convivem: a tímida exibicionista); com fetiche, profile.fetish (qual). O 🫂 mostra a guarda pelo vínculo (0–2 inteira, 3 abrindo, 4 à vontade, 5 aberta). Frida, Hilda e Elsa já tiveram cena íntima e não rolam: o 🫂 pede, e você grava pelo que a mesa já mostrou, sem contradizer o passado:
op set npc_frida profile.temperament '"<id>"'
op set npc_frida profile.guard '"<id>"'
(e guard_line ou fetish se couber). O consentimento segue a decisão dela em cada cena; a guarda aberta muda como ela decide, não o resultado.
Siga a mesa de onde está; sirva o menu em aberto igual.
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

## klein_caelwyn: leva 120 (colar na próxima vez que a mesa abrir)

```
OOC: o engine mudou (leva 120, recado nº 38). Nada a migrar de uma vez.
1. Marcas: 2 ou mais, de famílias diferentes, nenhuma obrigatória (voz, cheiro, gesto, adorno, roupa e atitude valem; nenhuma marca na pele é obrigatória). A recusa e o aviso mostram as 2 famílias menos usadas na mesa, sem exemplo pronto.
2. (leva 121) Só a NPC adulta de um sexo do profile.desire.attracted_to do Klein ganha do dado o temperamento e a guarda; o Klein ainda não tem profile.desire (OOC da leva 114), então nada rola até o jogador dizer. Depois: a nova no turn add, a antiga na primeira cena com o Klein (linha 🌹); para homem, o rótulo sai no masculino (tímido, curioso). Com guarda, grave no mesmo turno profile.guard_line (como os dois convivem); com fetiche, profile.fetish (qual). O 🫂 mostra a guarda pelo vínculo (0–2 inteira, 3 abrindo, 4 à vontade, 5 aberta). Bettina, Ithriel e Nayra já tiveram cena íntima e não rolam: o 🫂 pede, e você grava pelo que a mesa já mostrou (op set npc_<id> profile.temperament '"<id>"' e profile.guard), sem contradizer o passado.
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
