# OOC pendente para o SESSÃO (klein_caelwyn) — levas 40 e 41

> O autor está jogando no Grok; a klein parou no T000226. Cole o bloco abaixo no SESSÃO quando voltar a ela.
> O Dev apaga este arquivo quando o SESSÃO aplicar.

```
OOC: o Dev mudou o engine em duas levas (40 e 41). Leia antes do próximo turno:

RECUSAS NOVAS (travam o apply):
- ROLLS_UNSHOWN: turno de jogo com rolagem ou oráculo cuja linha 🎲/🔮 com o total não está na narração não sela. O
  turn add recusa o lote da narração e diz qual rolagem falta; ponha a linha no ponto da história.
- event_amend vazio recusa (set event_amend '' não passa mais).

O QUE ENTROU (leva 40):
- Errata do registro selado, só em meta.retcon aprovado: set event_amend '[{"turn": "T…", "field":
  "narrative|npc_decisions[n].decision|events[n].summary", "old": "trecho", "new": "…", "reason": "…"}]'. O menu fica de fora.
- turn reset klein_caelwyn <T>: o turno proposto volta ao começo (rolagens, feitiços e oráculo ficam). O turn add SOMA os
  lotes; para refazer, reset.
- 📌 guarda a posição: herdeiro, título, cargo e casamento vão para o profile.fixed de quem a posição toca, no mesmo turno.

O QUE ENTROU (leva 41):
- travel e time advance aceitam --training "quem:arte,…" (até 3 h por dia inteiro que passa): o treino na estrada e nos
  dias sem cena soma em training.<arte>.hours e vira semana do relógio (TRAINING_WEEK_DUE → engine train).
- know --label <rótulo> e npc --uses @<rótulo>: sem contar o @k<n>.
- O turn new e o recap mostram 📜 (as regras de mesa, se houver) e 🗣️ (a língua: pt-BR, sem vós nem "estar a +
  infinitivo"); a auditoria avisa LANGUAGE.
- Decisão de NPC em cena conta como aparição (rotação e patrono). O scene.time_label velho que o relógio desmente o apply
  refaz como "<período> do dia N".
- NPC_UNARMED: NPC com espada na ficha e sem arma no inventário avisa quando entra em cena. Na klein: Lorenz, Konrad,
  Thomas, Rolf e Hagen Brask.
- economy.json tem vestuário: roupa_simples 50–150 cobres, roupa_boa 500–1.500, roupa_nobre 2.000–10.000,
  roupa_gala_sob_medida 10.000–60.000. Dinheiro não tem lugar: onde está é ficção, e vira fato quando importa.

NA CAMPANHA: um turno meta.ledger, sem narrativa e com menu null, gravando em inventory.carried a arma que cada um
dos cinco leva (item com "weapon"; espada, pelo que a ficha e o cânone dizem). Nada mais muda.

Depois, sirva o menu em aberto igual.
```
