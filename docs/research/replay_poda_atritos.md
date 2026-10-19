# Os 9 atritos do replay da poda (2026-10-19)

Origem: replay de 2026-10-16, um DM de contexto limpo jogou T000205–T000209 numa cópia da `klein_caelwyn`
(`git show 1f9db2e:dev/plano_poda.md` §7). Nenhum veio da poda; todos já existiam. Medido no histórico real da
`klein_caelwyn` (T000001–T000204) antes de mudar.

| # | Atrito | Medida | Saída |
|---|---|---|---|
| 1 | Oráculo de um fio com palavras de outro (T000209) | das 12 perguntas que o detector pegaria, as 11 sem `--thread` eram do fio dos assassinos, antes do quadro existir; o falso positivo é só o do replay | **decisão do autor:** `ORACLE_FISHING` vira recusa antes do d100; `--thread` aceita qualquer fio ativo (sem quadro, sem `--serves`); de fio nenhum, `--seen` |
| 2 | `NPC_UNKNOWN_KNOWLEDGE` sem o dono (T000206) | o erro já diz o dono desde o montador (`docs/research/turn_builder.md` §1); a lista do `apply` não | `conhecimento: <dono> K…, K… · <dono> K…` |
| 3 | 19:00 "fim da tarde" passa, 19:05 avisa (T000205–T000206) | a folga de 1 h faz o corte; o aviso não dizia o rótulo certo | o `TIME_LABEL_CLOCK` termina com `cabe: anoitecer, noite` |
| 4 | Importância 5 ou 6 liga a bênção (T000207) | a importância é o GM quem dá; desde o T000129, 8 das 9 cenas em que o patrono agiu tiveram oferta | **decisão do autor:** gatilho = cena em que ele age (nos `actors`), não só testemunha; o `PATRON_STINGY` segue como rede. Sem aviso por turno: cena em beats tem vários turnos |
| 5 | Etiqueta digitada pelo jogador (T000208) | — | `narration.md` §6.5: no menu ou digitada, a mesma regra |
| 6 | "Depois do jantar" pula cena pendente (T000208) | o `/skip` já para em "decisão que é do jogador" (item 4); o salto pedido em cena (item 6) não herdava | **decisão do autor:** a cena pendente vira montagem (`--fulfills`) e para no item 4 |
| 7 | Opção de menu conta como aparição (T000208) | 30 de 886 menções de NPC (3,4%) só estavam no menu; 238 (28%) não estão na cena final nem nos eventos, mas a maioria é aparição real em turno composto | nome só nas opções do menu não registra aparição; na prosa ou num evento do turno, registra |
| 8 | Figurante sem ficha não decide (T000209) | — | **decisão do autor:** quem decide com consequência (aceita, recusa, mente, cobra) ganha ficha no mesmo turno (`gm/turn.md` passo 3) |
| 9 | Limiar do mundo vivo, 3/3 sem aviso e 4/3 com (T000208–T000209) | o engine conta todo turno de cena e só avisa no turno quieto (cena com NPC decidindo já é mundo vivo); o `gm/turn.md` falava em "já passaram N turnos" | o passo 4 do `gm/turn.md` aponta para o aviso do `apply`/`recap` |

## Fontes

- Salto de cena até a próxima decisão: o "scene framing" corta para o próximo ponto de decisão e checa só o que
  interrompe a intenção dos PCs ([EN World, "Scene Framing and Surprising the GM"](https://www.enworld.org/goto/post?id=6115884));
  viagem sem peso se corta, a não ser que algo aconteça nela ([Dice Geeks, "Skip the boring stuff"](https://dicegeeks.substack.com/p/gms-skip-the-boring-stuff-or-make)).
- Figurante que cresce: o Fate Core manda escrever só o que a cena do NPC pede e completar quando ele passa a
  importar ([Fate SRD, "Creating and playing opposition"](https://fate-srd.com/fate-core/creating-and-playing-opposition));
  o Alexandrian usa uma ficha curta de três linhas para o NPC menor ([Quick NPC Template](https://thealexandrian.net/wordpress/50635/roleplaying-games/quick-npc-template)).
  Ficou de fora: ficha curta própria para figurante. A ficha do projeto já nasce no esboço e a primeira aparição a
  completa (`gm/state_changes.md`).

## Orçamento

Texto novo pago cortando o que o engine ou outro arquivo já diz: a saída do `ORACLE_HAS_FACTS` (está na mensagem),
o "inclua o id em `mentions`" do `gm/patron.md` (está na skill) e a definição dos diais na skill `rpg-patron` (está
na tabela do `gm/patron.md` e na régua 🌌). Regras: 178 970 de 179 000.
