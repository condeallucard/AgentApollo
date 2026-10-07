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

## Fica com o autor (fora do /goal)

- Revisar as faixas `rpg_adaptation` da rodada 1: bens miúdos (`rules/economy.json#items`),
  `rules/combat.json#hp_recovery`, `rules/domain.json#military_proportionality` e
  `#vassal_obligations`, `rules/narration.json#earth_terms`.
- Revisar as réguas de mesa da rodada 2 que faltam: passo de devoção ±10 por turno
  (`rules/domain.json#popular_sentiment.devotion`), prazos de migração 14/60 dias e faixas
  10 %/2 % (`rules/domain.json#population_attraction`), e a leitura de que o Continente
  Demônio aceita poligamia (`#marriage_and_family.polygamy_customs`).
  **Revisadas pelo autor em 2026-10-07**, sobre 104 turnos da `klein_caelwyn`:
  - vínculo ±1 por turno fica;
  - renome 60 para a reação da Igreja fica.

  O defeito era outro: o vínculo mudou 7 vezes, todas até o T019, e o renome foi gravado uma
  vez só (T027). Por isso entrou a revisão de fim de sessão (`engine session review`, skill
  `rpg-end-session`), que lista vínculo parado e fama sem revisão; o DM decide cada item.
- Revisar o guia de nomes (`canon/culture/costumes.json#cult_nomes`) e a decisão
  de `policies/content.md` §1.5.
- Revisar as diárias de escolta (`rules/economy.json#escort.daily`, 2026-10-05): derivadas
  da faixa da quest ÷ dias típicos (curta ≈ 5, longa ≈ 25), sem número no SM.
- ~~Revisar o oráculo~~ **revisado pelo autor em 2026-10-07**, sobre as 33 consultas da
  `klein_caelwyn`:
  - faixa do "mas" (5 pontos de cada lado) fica;
  - detalhe banal do lugar não vai ao dado, e na dúvida sobre algo comum a faixa é `certo`;
  - NPC: onde está, rotina e o que sabe ou viu são fato; escolha é papel NPC, com a trava
    `ORACLE_IS_CHOICE` (nome de personagem registrado mais verbo de escolha);
  - a escala de `threat:<rank>` fica (C e B → avançado). Se um dia mudar e tirar vantagem do
    Klein, o PC precisa ser compensado (overpower é escolha do jogador).

  Commits `e0cc323` e o da trava.
