# Achados do Grok Bot, dante_silverhawk T000162–T000188 (leva 41, 2026-10-25)

Fonte: `origin/mestre-grokbot` até `91ea3e0` (`git diff 4cb8001 91ea3e0 -- dev/achados_grokbot.md`, 19 itens de 10 turnos).
Decisões do autor pelo pop-up de 2026-10-25 (todas as recomendadas): **treino fora de cena pelo `--training`** do `travel` e do
`time advance`; **rolagem sem a linha 🎲/🔮 não sela**; **faixa medieval** de vestuário; **dinheiro sem lugar é ficção**; o dom do
Fragmento vai **no `linhagem.py`** (branch do Grok), não no engine. Simulação jogada: `dev/playtest/leva41_sim.py` →
`dev/playtest/leva41/transcript.md`.

## Medição

| Achado | Medido | Decisão |
|---|---|---|
| ROLLS só avisava (T000177) | rolagem sem 🎲/🔮 com o total: klein 11 de 179 turnos narrados (o último no T000223, o 3º oráculo), dante 5 de 88 (T000177 com 3 oráculos) | recusa no apply (`ROLLS_UNSHOWN`) |
| deriva para o PT-PT (T000176–T000179) | regex de `rules/narration.json#language_register`: dante 7 turnos, todos de T000169 a T000179; klein 0 em 181 | linha 🗣️ + aviso `LANGUAGE` |
| `--actors` dá saber a quem chega no fim (T000168) | ator ou testemunha que não estava em cena no começo do turno: klein 314 eventos, dante 190, quase todos legítimos (quem entra e age) | só a ajuda do `turn add` |
| NPC com espada e sem arma (T000173) | klein 5 NPCs (Lorenz Santo, Konrad, Thomas, Rolf, Hagen), dante 3 (Edric, Hugo, Mila) | aviso `NPC_UNARMED` em cena |
| PATRON_SILENT sem contar a decisão (T000179) | Aden decide em T000177, T000178, T000185–T000187 sem evento nem `mentions`; `last_appearance_turn` parado no T000181 | decisão em cena conta |
| TIME_LABEL_CLOCK "falso" (T000179, T000187) | o `scene.time_label` da dante ficou em "Primavera 24, pôr do sol" do T000180 ao T000188 (dia 25, 11:29); o aviso lê a cena, não a narração | o apply refaz o rótulo velho |

## Pesquisa

- **Prática fora de cena.** O estudo clássico da prática deliberada (Ericsson, Krampe e Tesch-Römer, 1993) cita treinos de 1 a
  8 h por dia sem ganho além de 4 h e com retorno menor depois de 2 h; o 4 h/dia é um ponto de retorno decrescente, não um teto
  posto pelos autores (<https://acesounderglass.com/2019/06/21/epistemic-spot-check-the-role-of-deliberate-practice-in-the-acquisition-of-expert-performance/>,
  <https://notes.andymatuschak.org/zEkCRJXM9NYCXxzFoDaNhL>). As 3 h/dia do teto saem da própria régua do projeto (20 h de cena =
  1 semana do relógio, ÷ 7 dias), o ritmo do skip com foco, e caem dentro da faixa do estudo.
- **Preço de roupa.** Listas de preços da Inglaterra do fim da Idade Média: túnica de lã ≈ 3 s, cerca de 9–12 dias de salário de
  artesão a 3–4 d/dia; vestido da moda £10–£50 no fim do século XIV, anos de salário. As fontes são compilações secundárias
  (<https://mseffie.com/assignments/canterbury_tales/medieval_prices.html>, <https://www.bookandsword.com/tag/tunic-costs/>,
  <https://gigazine.net/gsc_news/en/20191202-medieval-price-list/>); o número de referência é o de Dyer, *Standards of Living in the
  Later Middle Ages*. O D&D 5e (roupa comum 5 sp, fina 15 gp) foi a opção mais barata, recusada.
- **Língua.** O pt-BR solene usa "o senhor/Vossa Senhoria" e gerúndio; "vós", "estar a + infinitivo", "húmido", "facto" são
  marcas do português europeu. "Pois não" é pt-BR (o atendente) e ficou fora da lista.

## O que entrou

1. **`ROLLS_UNSHOWN`** (decisão do autor): turno de jogo (fora de `meta.*`, `creation.*`, `world.*`) com rolagem ou d100 do
   oráculo cujo total não está numa linha 🎲/🔮 não sela; o `turn add` recusa o lote da narração e diz qual. A conta é a mesma da
   auditoria (`engine/narration.py#unseen_rolls`). O ⚙️ continua aviso.
2. **`--training "quem:arte,…"`** no `travel` e no `time advance` (decisão do autor): soma H h (padrão e teto 3,
   `progression.json#training_clock.offscreen_hours_per_day`) por dia inteiro que passa em `training.<arte>.hours`, que viram
   semana do relógio (`TRAINING_WEEK_DUE` → `train`). No `travel`, os dias são os do relógio (o dial do PC encurta).
3. **Vestuário** em `economy.json#items` (decisão do autor): `roupa_simples` 50–150, `roupa_boa` 500–1.500, `roupa_nobre`
   2.000–10.000, `roupa_gala_sob_medida` 10.000–60.000 cobres.
4. **Dinheiro sem lugar** (decisão do autor): só doc (`docs/state_format.md`): `money` é o que a pessoa pode gastar; onde está é
   ficção, e vira fato quando importa.
5. **`linhagem.py fragmento <npc> --porque "…" [--quando "…"]`** (decisão do autor; branch do Grok): rascunha as três linhas do dom
   (traço do último portador como modelo, reserva 5 no Dante, linha do vínculo) e lembra a decisão `--consent` do NPC.
6. Sem decisão nova:
   - 📜 **regras de mesa** e 🗣️ **língua** no 📌 do `turn new` e do recap (T000181, T000176); o `LANGUAGE` da auditoria lê a
     `drift` da língua da campanha (`config.language`).
   - **Decisão de NPC em cena conta como aparição** (rotação de elenco e PATRON_SILENT/STINGY), fora de cena não.
   - **Rótulo de hora velho**: o apply refaz como "<período> do dia N" quando o turno não regravou e o relógio o desmente; o que o
     GM grava continua valendo e avisando. O `SCENE_STALE` deixa de cobrar o rótulo que o apply refez.
   - **`know --label <rótulo>`** e **`npc --uses @<rótulo>`** (T000176, T000188): sem contar os know do turno.
   - **`event_amend` vazio recusa** (T000182).
   - **`BAD_PIECE` sugere `--from <arquivo>`** para valor com aspas dentro (T000186).
   - **`NPC_UNARMED`** (T000173): NPC com `abilities.sword` em cena sem arma; espada de treino = `improvisada` com `--nonlethal`.
   - Ajuda do `event`: actors e witnesses sabem o evento inteiro; quem chega no fim vai num evento à parte (T000168).
   - Tabela "Quem age?" do `gm/dice_and_oracle.md`: "o guarda longe ouve?" → a ficção decide pela distância e o tom; na dúvida que
     pesa, `check` de quem ouve (T000179). Pago tirando a lista de disputas que a recusa `CONTEST_UNKNOWN` já imprime.

## O que ficou de fora

- Recusa por ator fora da cena (T000168): 314 e 190 casos, quase todos quem entra e age; ruído.
- `engine_flags` na regra de mesa (T000187): a TR0004 diz como a casa reage (aprovação), e a reação continua sendo jogada
  (`HOUSE_REACTION`); o 📜 a cada turno resolve o esquecimento. Detectar narração que nega uma TR: semântico, sem régua.
- Nota "o que o NPC fez de noite fora de cena é decisão" (T000179): já é a linha "NPC: fato ou escolha?" do `gm/dice_and_oracle.md`.
- Só registro: o ciúme do T000185 foi erro do GM (o motor cobra só quem é casado); o desjejum às 11:29 é o passo das cenas da manhã.

## Para a campanha (recado ao Grok)

O `scene.time_label` velho se corrige no próximo turno que avança o relógio. Edric, Hugo e Mila ganham a arma que levam
(`NPC_UNARMED` avisa quando entram em cena). Greta e quem mais ganhar o Fragmento: `linhagem.py fragmento`.
