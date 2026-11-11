# OOC pendente do Dev (apagar quando o autor confirmar que colou)

## Mesas: leva 130 (no main em 11/11; don_asura: entregue ao autor em 11/11; dante: por colar)

```
OOC: Leva 130 no engine. skip_requested agora só aceita texto com as palavras do jogador (paráfrase vale); true, número ou vazio é recusado (SKIP_REQUEST_TEXT). Se você não conseguir conduzir uma cena, siga gm/limite_do_modelo.md: diga no OOC, não grave nada para contornar, não use pulo, corte, interrupção ou recusa de NPC para encobrir o limite; o jogador decide. Aviso novo WORKSPACE_DIRTY: há edição sem commit no engine, nas regras ou no cânone; não edite esses arquivos em jogo, só me avise. Nada a aplicar na campanha. Sirva o menu em aberto igual.
```

## Mesas: leva 129 (no main em 11/11; don_asura: entregue ao autor em 11/11; dante: por colar)

```
OOC: Leva 129 no engine. Citar um NPC só nas linhas 🔮/⚙️/🎲 (como no menu) não conta mais como aparição e não grava last_appearance_turn, inclusive do patrono; aparição real continua sendo a prosa ou o evento. Em state_changes, caminho com drive do Windows (C:/...) agora é recusado com PATH_ESCAPE: use sempre o caminho relativo à campanha. Nada a aplicar na campanha. Sirva o menu em aberto igual.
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
