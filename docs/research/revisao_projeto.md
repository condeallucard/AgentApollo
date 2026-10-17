# Revisão do projeto (2026-10-16)

> Pedida pelo autor junto com o achado da Kira: o que atrapalha, o que se
> contradiz e o que melhorar, com pesquisa. Cada item foi medido antes.

## 1. Corrigido nesta revisão

| Achado | Medida | Correção |
|---|---|---|
| Comandos de mesa com barra: `AGENTS.md` §12 e `player_guide.md` mandavam digitar `/ooc`, `/ficha`… e o Claude Code recusa a barra fora de skill | desde 2026-10-04 o jogador usa `OOC:` | a barra é opcional; onde o agente a reserva, digita-se sem ela (`AGENTS.md` §12, `player_guide.md`, `gm/turn.md`) |
| `TUTOR_REQUIRED` citado como trava do engine (`erros_canonicos.md` M2, `source_coverage.md`) | o código sumiu em `6be0e48` (o tutor virou bônus; hoje `PROMOTION_FEAT`/`TUTOR_RANK`) | texto corrigido e o teste `test_cited_engine_codes_exist`: código entre crases nas regras tem de existir no engine |
| `docs/system_audit.md` citava `adaptation/divergences.json` | o arquivo não existe | `adaptation/obra_original.json` |
| `rpg-turn` mandava usar o `check --vs` para saber a escala | o mesmo erro do T189, corrigido só na `rpg-combat` | aponta o `engine scale` |
| Suíte lenta: cada teste copiava `universes/` inteiro, inclusive `source/` (matéria-prima que o jogo não carrega) | 423 s | a cópia pula `source/`: 252 s (−40%) |

## 2. Medido e sem problema

- `validate` da `klein_caelwyn`: zero avisos, então nada de ruído para o DM filtrar.
- Todo comando do `AGENTS.md` §7 existe na CLI; os de fora (`who-knows`,
  `session review`, `price`) estão em `gm/`.
- Texto repetido entre arquivos: 314 trechos de 7 palavras, quase todos skill
  ↔ protocolo (`rpg-turn` × `gm/turn.md`), que é o desenho (a skill resume).
- 98 códigos do engine não aparecem nas regras; as mensagens se explicam
  sozinhas (`BAD_DICE`, `MONEY_NEGATIVE`…), então não vale documentá-los.

## 3. O risco que fica: instrução demais

As regras que o DM lê (`AGENTS.md`, `gm/`, `agents/`, skills, `policies/`)
passaram de 134 KB (2026-10-04) para 186 KB (2026-10-14): +39% em 10 dias.
Cada achado acrescenta um parágrafo, e quase nada sai.

- **IFScale** (Jaroslawicz et al., NeurIPS 2025; [arXiv 2507.11538](https://arxiv.org/abs/2507.11538)):
  quanto mais instruções simultâneas, menos o modelo cumpre. Em 500, o
  melhor acerta 68%. Os modelos Claude da época caíam em linha reta e
  favoreciam as primeiras instruções.
- **Context rot** (Chroma, 2025; [relatório](https://trychroma.com/research/context-rot)):
  em 18 modelos, a confiabilidade cai com o tamanho da entrada mesmo em
  tarefa simples; o que fica no meio é o menos usado.
- **Anthropic, context engineering** ([post](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)):
  o conjunto mínimo de informação que descreve o comportamento; nada de
  lista de casos de borda; poucos exemplos canônicos valem mais que regra
  exaustiva; contexto sob demanda (caminho e busca) em vez de carregar tudo.
- **O que já está certo:** a trava mais forte do projeto é o engine (o
  `apply` recusa), e a pesquisa de GM com chamadas de função mostra o mesmo
  ganho de consistência ([arXiv 2409.06949](https://arxiv.org/abs/2409.06949)).
  Regra que o engine cobra não precisa de parágrafo, só de uma linha e do
  código.

Feita em 2026-10-16 (189 → 175,8 KB, teto por arquivo e do total em `tests/test_project.py`; plano e replay em `git show 1f9db2e:dev/plano_poda.md`). Proposta original: poda com orçamento. (a) Teste de tamanho por
arquivo de regra, como o que já existe para o `AGENTS.md` (≤ 320 linhas):
regra nova substitui ou muda de lugar, em vez de só somar. (b) A regra que o
engine já cobra encolhe para uma linha com o código. (c) Caso de borda vai
para o arquivo do assunto (ex.: "Mandato e cargo gravam o escopo" sai do
`gm/turn.md` e vai para o `gm/governance.md`). (d) Exemplo canônico (o
`narration_dna`) no lugar de prosa. Medir antes e depois com um turno real
re-jogado numa cópia.
