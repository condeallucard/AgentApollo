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

## Decisão pendente do autor: teto declarado da cena íntima (proposta de 2026-10-06, NÃO aplicada)

O autor perguntou o que mudaria; ainda não mandou aplicar. Se aprovar, é trabalho de Dev:

1. `policies/content.md` §1 item 1 vira **"Cena íntima entre adultos: um corte só, no limiar do ato."**
   Território livre narrado em cheio (tensão, desejo, conversa, decisão, beijo, toque, despir,
   corpo adulto concreto), em beats com o jogador conduzindo (narration.md §1-A). O CORTE: na
   passagem para o ato sexual em si; o GM narra até o limiar e PARA com o menu; se o jogador segue,
   a narração corta e retoma no DEPOIS, que também é cena em beats. Cortar antes do limiar é evasão
   (M12); narrar o ato é passar do teto; as duas são falha. (Decisão do autor, 2026-10-06; substitui
   a de 2026-10-03.)
2. `content.md` §2, "Nudez de adulto com anatomia concreta": nudez concreta (forma, tamanho, pele,
   proporção, movimento), registro sensual de light novel, parando no teto do §1 (sem descrição
   gráfica de genitália nem do ato). Mantém ficha crescendo, `BODY_UNDESCRIBED` e `BODY_SHOWN`.
3. `narration.md` §1-A, "Cena íntima entre adultos roda em beats": o beat termina no limiar do ato
   e o turno seguinte começa no depois.
4. Engine: campo declarado do corte do ato (não reaproveitar `skip_requested`), que libera o salto
   de tempo do `BEAT_SKIPPED` (`engine/apply.py`, `beat_max_minutes`) uma vez por cena, só no turno
   logo após um beat que parou no limiar. Teste em `dev/playtest/cena_intima_stress.py`: corte no
   limiar passa; corte antes do limiar e segundo corte na mesma cena reprovam.
5. Limite de corpo adulto (`childlike_appearance`) não muda.
