# Levantamento — leva 372: o Modo Sábio inteiro e o estado passageiro (Demiurgus, 2026-12-30)

Pedido do autor (2026-12-30): "No fim, não quero além de P-13 da viagem/grade como pendência. Toda e qualquer
pendência vamos resolver antes de eu voltar a jogar na mesa quero tudo redondo e correto."

## O que a regra do autor diz (NSM §25, `universes/naruto/source/rules/DISCIPLINAS.md`)

"Enquanto ativo: +4 em todos os atributos físicos, +6 em Percepção, jutsu ganham +1 rank efetivo."

## O que o engine fazia (leva 370) e o erro visto

| Ponto | Leva 370 | Erro | Leva 372 |
|---|---|---|---|
| Físicos | +4 em FOR e AGI | com os seis atributos (P-14, leva 371) o VIT é físico: faltava | +4 em FOR, AGI e VIT |
| +1 rank nos jutsu | "o Mestre aplica" | nada no engine; a pendência ficou escrita na leva 370 | `mechanics.rank_bonus` na condição; o cast soma no rank efetivo, como o estágio da herança (`origins.json#heritage...rank_bonus`) |
| Entrar no modo | `op append conditions {id: modo_sabio}` | o apply recusava: AC_DERIVED (CA 34 < 38), CASUAL_FEATS_MISSING e STALE (sonda no Kakashi da shaka, 30/12) | a validação mede a ficha sem o estado passageiro (CA, PV e feitos casuais gravados) |
| CA no golpe | stats.ac cru | o +4 da AGI não chegava à defesa | `R.state_ac`: soma a diferença do mod da AGI com e sem o estado, no `attack` e no `--dc ac:` |
| PV | — | — | o estado não regrava o PV máximo (não cura); o VIT vale nos testes (Resistência) |

## Sistêmico

O mecanismo é do engine, para qualquer universo: todo estado com `mechanics` (condição da regra ou da ficha: o Modo Sábio,
o manto da Besta) vale na hora do dado e não regrava a ficha. `effective_attribute(..., states=False)` é a ficha;
`state_ac` é a parte do estado na CA; `rank_bonus` numa condição sobe o rank efetivo do cast. Nenhum universo além do Naruto
tem condição com `mechanics` hoje (varrido: `universes/*/rules/combat.json#conditions`).

## Teste

`NarutoSageKillingIntentGrappleTest.test_sage_mode_is_passing_the_sheet_stays_and_the_jutsu_goes_up_a_rank`: reprova no
código antigo (o efetivo do VIT, o rank B e a CA no golpe).
