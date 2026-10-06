# Próximo /goal — estresse do Mundo Pleno, rodada 3

> Pronto para colar. A rodada 1 e a rodada 2 (2026-10-04) estão em `dev/achados.md`
> (Resolvidos); os roteiros da rodada 2 em
> `dev/playtest/rodada2/`.

```
/goal Modo desenvolvimento. Leia AGENTS.md, RETOMAR.md, dev/achados.md e dev/playtest/README.md. Continue o estresse do Mundo Pleno SEMPRE em cópias isoladas (dev/playtest/driver.py e dev/playtest/rodada2/base.py — nunca a demo nem o workspace real), com personagens high-end/overpower e nomes no padrão de `python3 -m engine canon get cult_nomes`:
1) fechamento da estação com banco: juros dos empréstimos, lucro e prejuízo do banco, dívida pública financiando projeto, e a capacidade de absorção da onda migratória (moradia, comida, trabalho) virando crise quando não acompanha;
2) recuperação do esgotamento severo da Herança e das condições com prazo pelo tick;
3) campanha geracional: filhos crescendo no skip, educação, herança da casa entre filhos de mães diferentes, pais do PC envelhecendo;
4) desafio de posto nas Sete Potências (monumento, fama global, fila de desafiantes) e duelo de elite em 4 fases;
5) o Deus Exterior em milagre e contrapartida sob estresse (presença, custo, quase-morte).
Em cada falha: registre em dev/achados.md, corrija com um teste que reprova e um que passa, rode `python3 -m unittest discover -s tests -v` inteiro e faça commit em main (repositório local, sem remoto; só arquivos de dev, nunca campaigns/ nem RETOMAR.md). Escreva narrações reais em alguns turnos e meça com `engine narration` e a rubrica de gm/narration_review.md. Ao terminar, NÃO mude o RETOMAR.md se a campanha estiver em jogo (ele fica em JOGO); registre o resultado neste arquivo.
```

## Próximo no Dev: conferir a cena íntima jogada de verdade (pedido do autor, 2026-10-06)

Depois da próxima cena íntima na `klein_caelwyn` (ou do `/retcon` do T000067), ler os turnos
e confirmar, com `engine narration` e a rubrica (dimensão 9):

- se a descrição do corpo entra de verdade na prosa, sem genérico: aréolas, mamilos e todo o
  resto que a cena expõe, com forma, tamanho e textura (`policies/content.md` §2);
- se tudo foi para a ficha antes da prosa e fica para a próxima cena: `profile.body`,
  `profile.intimate`, `profile.unique`, o que mudou em `profile.appearance`, e a
  `agent_state.trajectory` de cada uma (nada só na narração);
- se rodou em beats (sem `BEAT_SKIPPED` contornado), com menu a cada gesto, e se a faixa
  do Klein só saiu pela ação do jogador (`PC_ITEM`).

Falha vira achado com teste; estresse de referência: `dev/playtest/cena_intima_stress.py`.

## Fica com o autor (fora do /goal)

- Revisar as faixas `rpg_adaptation` da rodada 1: bens miúdos (`rules/economy.json#items`),
  `rules/combat.json#hp_recovery`, `rules/domain.json#military_proportionality` e
  `#vassal_obligations`, `rules/narration.json#earth_terms`.
- Revisar as réguas de mesa da rodada 2: passo de devoção ±10 por turno
  (`rules/domain.json#popular_sentiment.devotion`), limiar de renome 60 para a reação da
  Igreja (`rules/social.json#fame.anomaly_reaction`), vínculo ±1 por turno
  (`#marriage_and_family.bond_step_per_turn`), prazos de migração 14/60 dias e faixas 10 %/2 %
  (`rules/domain.json#population_attraction`), e a leitura de que o Continente Demônio aceita
  poligamia (`#marriage_and_family.polygamy_customs`).
- Revisar o guia de nomes (`canon/culture/costumes.json#cult_nomes`) e a decisão
  de `policies/content.md` §1.5.
- Revisar as diárias de escolta (`rules/economy.json#escort.daily`, 2026-10-05): derivadas
  da faixa da quest ÷ dias típicos (curta ≈ 5, longa ≈ 25), sem número no SM.
- Revisar o oráculo (`rules/checks.json#oracle`, 2026-10-05): faixa do "mas" (5 pontos),
  âncoras das probabilidades e a lista `ability_words` (20/24 fatos legítimos passam; furos em
  `known_gaps`); e a escala implícita de `threat:<rank>` com `--rank-of` no `check`.
