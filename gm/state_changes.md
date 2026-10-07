# Mudanças de estado e validação

## Canais (onde cada coisa muda)

| O que muda | Canal no registro do turno | Quem grava |
|---|---|---|
| ficha, facção, local, quest, relação, fio, mapa político, agent state, condições | `state_changes` (operações com `by`) | engine |
| o que alguém sabe | `knowledge_changes` (+ automático para testemunhas de eventos) | engine |
| verdades objetivas, respostas de oráculo | `facts` | engine |
| rumores | `rumors` (alcance calculado pelo engine; o que conhece o PC por outro nome leva `"as": "<nome>"`, e a fama dele fica em `world/fame.json#names`) | engine |
| o que aconteceu | `events` | engine (ledger) |
| memória | `memory` (episódica, persistente, crônica) | engine |
| relógio | `time.advance_minutes` | engine |
| cena e menu | `scene`, `menu` | engine |

Arquivos **gerenciados pelo engine** (lista em `agents/permissions.json`)
nunca são alvo de operação.

## Operações

`set`, `inc`, `merge`, `append`, `remove`, `create` — formato e caminhos em
`docs/state_format.md`. Toda operação tem `by` (`gm`, `rules`, `world`,
`npc:<id>`; nunca `narrator`). Use `reason` quando a regra exigir:

Nome citado na narração sem a pessoa ter sido vista: ficha **esboço**
(`"stub": true`, só nome e status; `docs/state_format.md`). Nada de
aparência de espera nem atributos inventados; a primeira aparição completa
a ficha no mesmo turno.

| Situação | `reason` exigido |
|---|---|
| mana máxima sobe após a maturação | `trait:<id do traço>` presente na ficha |
| rank de guilda sobe | contagem cumprida (`guild.completed[<rank>]`, `consecutive`) ou `guilda:<NPC da guilda>; <relatório>` (promoção acelerada, um rank, ≥ 1 quest no rank atual) |
| disciplina ou espada sobe a Santo+ | `marco:<feito de demonstração>`, sempre; com tutor, `marco:<feito>; tutor:<id>` (rank acima); em `meta.retcon` aprovado, `retcon:<motivo>` |
| morto volta à vida | `ressurreicao:<cura rank deus>` ou `retcon:<motivo aprovado>` |
| estágio da Herança sobe (SM XI-5) | `marco:<medio\|maior\|supremo>:<feito>` do nível do estágio |
| título novo na ficha (SM §29) | `concedido:<quem concede>` ou `conquista:<domínio\|local>` |
| fama sobe longe de qualquer feito ou rumor | só `sete_potencias:<assento>` (monumentos, SM §28) |
| selo de obediência muda de dono | venda (`subject`/`buyer` no preço praticado) ou evento com o novo dono |

## Checklist de validação (obrigatória no modo manual; o engine faz sozinho)

Antes de aplicar, confirme **todos**:

1. **Identidade:** o id do turno é o próximo (`counters.turn`), a
   `base_revision` é a `revision` atual, a sessão é a atual.
2. **Permissão:** cada `by` pode escrever no arquivo (`agents/permissions.json`).
3. **Dados:** cada rolagem tem fonte (`engine` com `log_id`, `pool#NNNN`,
   `tools/roll`); total = dados mantidos + modificador; grau coerente com a
   CD (`rules/checks.json#degrees`).
4. **CD e preço** vêm da tabela e da natureza do alvo, **nunca** do poder
   ou da riqueza do PC (SM §24, §35).
5. **NPC:** cada decisão cita só itens que o NPC sabe (`knows`) ou eventos
   deste turno que ele testemunhou.
6. **Conhecimento:** `told` tem `via`; conhecimento de domínio `earth` só
   no PC reencarnado (SM §5-A).
7. **Mana:** máximo não sobe após os `maturation_age` anos sem traço (SM §18).
8. **Progressão:** Santo+ só com feito de demonstração; tutor é bônus, não porta (SM §36, `rules/progression.json#tutor`).
9. **Vínculo:** `bond` não sobe em turno `time.*` (SM §32).
10. **Quest:** aceitar no máximo 1 rank acima do rank de guilda (SM §21). Promoção pela contagem do SM §22 ou por decisão de um NPC da guilda diante de um PC fora da escala (`rules/guild.json#promotion.fast_track`; `GUILD_PROMOTION`); o jogador não pede exame.
11. **Política:** ação hostil de facção (`hostile_to` + `faction`) só se a
    facção estiver no mapa político (SM §30).
12. **Fauna:** encontro acima da faixa da região exige `cause` (SM §45).
13. **Conteúdo:** romance só entre adultos de corpo adulto
    (`policies/content.md`).
14. **Morte** é permanente (salvo `reason` acima).
15. **Referências:** todo id citado (`mentions`, atores, testemunhas,
    locais) existe depois do turno — **registre antes de narrar**.
16. **Recursos:** PV e mana ≤ máximo; mana ≥ 0; dinheiro ≥ 0.
17. **Ordem de escrita:** turno → estado → ledger/memória → `campaign.json`
    (`revision + 1`, `current.turn`, `counters`) por último.

Depois, assim que houver Python: `python3 -m engine validate <c>`.
