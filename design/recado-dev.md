# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–21) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 22 — o feito que ninguém marcou (aplicado nas levas 82–86 e na campanha `5e60ab4c`, e conferido, 2026-11-05)

> **Conferido pelo Designer:** `_is_feat` conta o E000245 (Gerard, da `fac_casa_silbern`, nos atores; o Dante nas
> testemunhas); feat A, importância 7; o campo agora é filho de `loc_ars`; R0003 (a chuva do T000134) e R0004 (o duelo)
> chegam a Ars no dia 162016, e a fama sobe na entrega; Walter conta o duelo e a cura, a Hilda leva só ao pai, o Rolf
> cala; vínculos revistos (Gerard e Pernida 5, Walter 1, arestas novas da Hilda, da Frida e do Rolf); `validate` limpo;
> eco e recompensa vencem no dia 162022 (a recompensa também em 10 turnos de cena). Acréscimos do Dev: rumor que já pagou
> fama não paga de novo (83), refazer o alcance do rumor no retcon (84), aresta nova conta na revisão (85), o prazo da
> recompensa só conta turnos de cena (86). Ficou de fora: a raridade por rank (com pesquisa, depois).

**Origem:** o autor, olhando a dante: "a fama mal foi usada. Dante nunca teve uma recompensa do mundo (...) Também usou
magia pela primeira vez e não teve consequência em fama". Ele pediu uma auditoria dos turnos da mesa e quer saber o que
muda no engine e o que se arruma na campanha. A sessão da dante agora roda neste host, e o jogo espera esta leva.

### O que se mediu (dante, T000001–T000133, 257 eventos)

| O quê | Quantos |
|---|---|
| eventos com `feat: true` | **1** (E000080, a aranha A, dia 8) |
| ecos (`echo_of`) | 1 (a hospitalidade do Albrecht); o convite do Walter reage ao mesmo feito, mas saiu sem `echo_of` |
| recompensas (`reward_of`) | 1, do patrono (E000200, Bolso do Viajante estágio 2, `bencao_melhoria` A); nenhuma do mundo |
| rumores sobre o PC | 2 (R0001, R0002), os dois nascidos na guilda até o T000044 |
| mudanças de fama | 3 (T000024, T000044, T000115); renome 13 em Ars como "Quincy", 0 no resto do mundo |
| `session review` hoje | 19 NPCs com vínculo parado; Hilda (10 cenas), Frida (9) e Rolf (7) **sem aresta**; fama "(nada)" |

Depois do T000044 a mesa teve a subida F→A da party em 9 dias, a visita à baronia, a fundação da Casa Imperial
Silbern, a negociação com a princesa, a vitória do Gerard sobre Rolf (Rei do Norte, aventureiro S) diante da princesa
e do barão e a primeira magia pública do Dante (Cura Avançada, T000132). **Nenhum feito, eco, rumor ou fama veio disso.**

### A causa: o engine guarda tudo, mas só depois que o Mestre marca

Toda a cadeia começa numa marca que o Mestre põe à mão: `feat: true` liga o `ECHO_MISSING` e o `REWARD_DUE`; o rumor
liga o `FAME_NOT_RECORDED`; o `session review` só lista fama de "feito ou rumor". Sem a marca, nenhum aviso dispara, e
o `session review` só roda no `/sair`. A S0003 está aberta há 45 turnos (T000089–T000133) sem nenhum.

Há mais um bloqueio de regra: `_is_feat` (`engine/sm_rules.py`) exige o PC em `actors`. O Dante joga como um **rei que
delega** ("deixar Gerard e Pernida se divertirem combatendo", T000039). Por isso o duelo, que tem Rolf e Gerard nos
atores, não conta como feito do PC nem com a marca. É a mesma forma do j3 (`rei_que_delega`).

A magia: pela regra, a Cura comum não é anomalia (`origins.json#heritage`, só a Herança tem `witnesses_fame`). Quatro
pessoas de fora viram (a faixa "poucos", +1 a 3 de renome). O peso dela é político: a Hilda leva o testemunho ao rei. A
mesa já fez isso certo no T000133 (SCH0007, e a Hilda pergunta se pode escrever a cura com o nome do Dante). **Não há
retcon a fazer na magia**; ela entra no rumor do duelo, se o mundo decidir contá-la.

### O que muda no engine (o DEV aplica, com teste e simulação)

- **A. `FEAT_UNMARKED` (aviso, `turn add` e `apply`).** Um lote que fecha o encontro (`world/encounter.json` `active`
  false) com testemunha de fora da party, ou que conclui quest de rank A ou mais, sem `feat` em evento do lote. O
  gatilho é o encontro fechado, não o tipo `combat.end`: o duelo acabou num `combat.round` (T000128). Medido na dante:
  dispara 1 vez (T000128) e acerta 1. O T000042 (a aranha) fechou sem ninguém de fora, e o T000044 já tinha a marca.
  Medir na klein e no j3 antes de aplicar.
- **B. O feito da casa** (**aprovado pelo autor, 05/11**; sem ele, a marca do item 1 da campanha não liga eco nem
  recompensa, porque o Dante não está em `actors` no E000245). O ato de um membro da party ou da casa do PC (facção com `leader` = PC),
  feito com o PC presente nas testemunhas, conta como feito do PC, e a fama vai para o nome que a região conhece.
  Mudança no `_is_feat` e no texto de `social.json#victory_echo.feat`.
- **C. `FEAT_NO_RUMOR` (aviso).** Um feito sem rumor nascido no lote. Dentro de uma cidade grande o rumor anda em horas
  (`social.json#fame.travel`).
- **D. A revisão também no `/salvar`.** O checkpoint roda o `session review` (vínculo, fama e ganchos), e não só o
  `/sair`. Muda a `rpg-end-session` (uma linha) e acrescenta a saída do review ao `retomar --mode jogo`.
- **E. O ⏳ pelo peso** (o [Design] do checkpoint, já respondido). Contar os KB de turno desde o último cursor, com os
  meta, e repetir o aviso a cada turno acima do teto. Medido: a janela de T000113 a T000127 teve 232 KB, a mais pesada
  da mesa, e o aviso não disparou (12 turnos de jogo, teto 12). Teto a medir nas três mesas.
- **F. `event_amend` com `feat` e `feat_rank`** num `meta.retcon` (hoje só aceita `summary`, `public_summary`, `actors`,
  `witnesses`), para a mesa marcar o duelo sem apagar evento.
- **Depois, com pesquisa antes:** raridade por rank (`ranks.json` não diz quantos há de cada rank; o T000125 deu 30% a
  um Imperial em Ars). Sem fonte não entra.

### O que se arruma na campanha (o DEV aplica pelo engine, depois da leva; o autor liberou o Dev na campanha)

> Antes de mexer: o T000133 já está aplicado no disco, mas sem commit (a sessão de jogo rodou neste host). Tudo entra
> depois dele, por turno novo, sem tocar evento aplicado. Os itens 1, 2 e 5 (só o lado dos NPCs) são do Dev. O item 3
> fica para o Mestre em jogo, porque corre no tempo da história.

1. **O duelo vira feito:** `meta.retcon` com `event_amend` no E000245 (a rendição), `feat: true` e `feat_rank: "A"`
   (**decisão do autor, 05/11**: o rank de espada do Rolf, Rei; foi demonstração até a rendição, não luta de morte). A
   recompensa, então, é do peso A (`rewards.json#weight.by_rank.A`).
2. **Rumor e fama** (num turno `world.*` no mesmo dia 16, sem avançar o relógio): quem viu decide se conta (Walter na baronia, Rolf a caminho de Porto Leste, Hilda ao rei), por
   `rpg-npc-act`. O rumor nasce no campo ao norte de Ars, e a fama "Quincy" em Ars sobe na faixa "poucos". As regiões de
   fora só sobem quando o rumor chega lá, pelo tick.
3. **Eco** (até 7 dias) e **recompensa do mundo** (até 30 dias, `rewards.json#defer`), pela regra. A resposta do rei
   Konrad à audiência é o eco natural, e é decisão do NPC.
4. **O feudo não paga o feito.** O Vale do Freixo está em negociação: é construção do Dante (`rewards.json#tests.teste_1`
   e `victory_echo.consequence_is_not_echo`). Usá-lo como prêmio daria a decisão do rei Konrad ao Mestre. A recompensa é
   outra, do catálogo (técnica, artefato, tutor, poder político), no peso do feito.
5. **Vínculos agora:** `session review` e a revisão dos 19, com as arestas novas da Hilda, da Frida e do Rolf para o
   Dante, cada uma com a linha em `history`. O lado do PC é do jogador.
7. **Conferir no fim:** `validate` limpo; o `recap` mostra o `ECHO_MISSING` e o `REWARD_DUE` do duelo com o prazo
   certo; o menu em aberto do T000133 segue igual (nenhuma escolha do jogador é tomada).
6. **Sem retcon:** a aranha (a recompensa do patrono é válida pela regra), a magia do T000132 (item 2) e os 6
   `UNUSED_TRAIT`, que vêm do estilo do jogador e não de erro do Mestre.
