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

## Piloto j3 do jogador cego (em andamento, pausado no T07 de 30, 2026-10-11)

- Rodou com o OK do autor e foi pausado para o `/clear`. Para continuar: no chat Dev, "continue o j3";
  o procedimento está no `dev/session-handoff.md` §3 (a cópia, o id do jogador, a ação pendente do T08).
- Resultado parcial: `dev/playtest/rodada3/relatorio.md`. **12 atritos** (7 de gravidade 2, nenhum de 3),
  ≈ 12,9 por 10 turnos em jogo. O sinal mais forte: **instituição sem motor** (arquivo da Inteligência,
  Livro das Petições, Caixa da Guarda, medida única: tudo vira regra de mesa em texto, sem efeito), depois
  economia do domínio sem valor por fonte e legitimidade e sentimento sem régua. Os g2 estão em
  `dev/achados.md` (Abertos). Nada corrigido durante o episódio (`programa.md` §9).
- Pedido do autor na run: ritmo mais rápido (turno composto, mais decisões por turno).
- **Para o próximo episódio (não muda o j3 no meio): o jogador cego trazendo furo de sistema**
  (`dev/plano_cd_quem_resiste.md` §4, fase F6). A métrica automática já existe (`DC_SOURCE` no
  `engine narration`). Faltam no `programa.md` da próxima rodada: item do auditor ("toda CD tem forma e
  fonte coerentes com a ficção: quem resiste?"), traço da persona (pergunta "por que 18 para passar por
  três bêbados?" quando o número não bate com a cena) e o código de atrito `NUMERO_SEM_FONTE`. O autor quer
  que o piloto ache furos do tamanho do T000146 sozinho.

## Fica com o autor (fora do /goal)

- **Fio longo sem linha (2026-10-12):** entrou o núcleo P1+P2+P3+P5 (`1e894de`; `dev/plano_fios_longos.md`
  §6). Ficaram de fora por ora: **P4** (trilha do jogador: investigação nunca dá "nada", o tempo gasto vira
  progresso; é a compensação que o autor pediu), **P6** (teto de cenas sem avanço) e **P7** (largar o fio
  com a verdade guardada). Volta a elas se o quadro e o `--serves` não bastarem no jogo; a P4 pede bench.
- **Revisões de 2026-10-11: tudo fica, como recomendado**, sobre 123 turnos da `klein_caelwyn`.
  Quase nenhuma dessas regras foi usada, então as que o piloto exercita voltam com os dados dele
  (`dev/playtest/rodada3/programa.md` §5):
  - faixas `rpg_adaptation` da rodada 1:
    - bens miúdos (`economy.json#items`): usados em 15 turnos, nenhum retcon de preço; fica;
    - `combat.json#hp_recovery`: 0 usos (o Klein nunca perdeu PV); fica até o piloto;
    - `domain.json#military_proportionality` (2 %/10 %) e `#vassal_obligations` (5–20 %): 0 usos;
      ficam, e o piloto do Rei exercita;
    - `narration.json#earth_terms`: 0 avisos, sem ruído; fica.
  - da rodada 2:
    - devoção ±10, migração 14/60 dias e 10 %/2 %, poligamia no Continente Demônio: 0 usos;
      ficam, e voltam com os dados do piloto (fases 1 e 3).
  - guia de nomes `cult_nomes`: fica.
  - `policies/content.md` §1.5: fica (só a numeração da lista foi corrigida).
  - diárias de escolta (`economy.json#escort.daily`): 2 escoltas curtas pagas pela faixa D
    (35 e 40 cobres); a diária nunca foi usada; fica.
- ~~Revisar as faixas `rpg_adaptation` da rodada 1~~ (revisadas em 2026-10-11, acima).
- ~~Revisar as réguas de mesa da rodada 2 que faltam~~ (revisadas em 2026-10-11, acima).
  **Revisadas pelo autor em 2026-10-07**, sobre 104 turnos da `klein_caelwyn`:
  - vínculo ±1 por turno fica;
  - renome 60 para a reação da Igreja fica.

  O defeito era outro: o vínculo mudou 7 vezes, todas até o T019, e o renome foi gravado uma
  vez só (T027). Por isso entrou a revisão de fim de sessão (`engine session review`, skill
  `rpg-end-session`), que lista vínculo parado e fama sem revisão; o DM decide cada item.
- ~~Revisar o guia de nomes e a decisão de `policies/content.md` §1.5~~ (fica, 2026-10-11).
- ~~Revisar as diárias de escolta~~ (fica, 2026-10-11).
- ~~Revisar o oráculo~~ **revisado pelo autor em 2026-10-07**, sobre as 33 consultas da
  `klein_caelwyn`:
  - faixa do "mas" (5 pontos de cada lado) fica;
  - detalhe banal do lugar não vai ao dado, e na dúvida sobre algo comum a faixa é `certo`;
  - NPC: onde está, rotina e o que sabe ou viu são fato; escolha é papel NPC, com a trava
    `ORACLE_IS_CHOICE` (nome de personagem registrado mais verbo de escolha);
  - a escala de `threat:<rank>` fica (C e B → avançado). Se um dia mudar e tirar vantagem do
    Klein, o PC precisa ser compensado (overpower é escolha do jogador).

  Commits `e0cc323` e o da trava.
