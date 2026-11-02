# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito. Todo achado leva a etiqueta de quem o resolve (decisão do
> autor, 2026-10-31): **[DEV]** (engine, regra, teste: o Dev) ou **[Design]**
> (condução e narração do Mestre: o Designer responde).
>
> **Aqui só ficam achados abertos.** Achado novo entra no **fim** da lista.
> O Dev, ao resolver um, tira daqui e põe no topo de `dev/achados_feitos.md`
> com o commit; o jogo nunca escreve lá.

## Abertos

> **Piloto j3, parcial (T01–T07 de 30).** Atritos de gravidade 2 do jogador cego, agrupados. Fonte e
> evidência: `dev/playtest/rodada3/atritos.jsonl` e `relatorio.md`. Pelo `programa.md` §9, **nada se
> corrige durante o episódio**: o relatório final consolida a lista e o autor escolhe a ordem.

- 2026-10-11 · piloto j3 (cópia `rei_que_delega`, T02, T06, T07; g1 no T05) · **Instituição sem motor.**
  O rei criou um arquivo escrito da Inteligência (data, fonte, confiança 1–5), um Livro das Petições (caso
  igual, decisão igual), uma Caixa da Guarda (pensão por contribuição) e a medida única do reino. Tudo
  virou regra de mesa em texto: não guarda conhecimento, não mexe em legitimidade nem em sentimento, não
  tem custo nem risco calculado, e o fechamento da estação não enxerga. A Caixa ganhou um campo `fundos`
  na ficha do domínio que o `domain --season` não processa. Esperado: um motor de Organização/Instituição
  (handoff §4: as 5 qualidades do REIGN, só pelo bench). Suspeitos: `world/table_rules.json`,
  `rules/domain.json`, `engine/knowledge.py` (holders), `engine domain --season`.
- 2026-10-11 · piloto j3 (T03, T04; g1 no T06) · **Economia do domínio sem granularidade.** A renda
  tem fontes só em texto: para responder à petição do pedágio, o GM inventou a divisão (900 Ouros =
  300/400/200); não há regra para o efeito de uma política de pedágio ou comércio (frete, receita,
  prosperidade); o soldo de guarda não está nas tabelas. Suspeitos: `world/domains/*#fontes`,
  `rules/domain.json#gdp`, `rules/economy.json#income_sources`.
- 2026-10-11 · piloto j3 (montagem, T03) · **Legitimidade e sentimento sem régua.** A legitimidade não
  tem número (os 4 eixos de `throne_axes` são só nomes), e a regra de sentimento só tem o teto da devoção:
  quanto uma decisão pública move a aprovação foi decidido de cabeça (+2/+2). Suspeitos:
  `rules/domain.json#throne_axes`, `#popular_sentiment`.

- 2026-11-02 · `dante_silbern`, T000031–T000032 · **[Design] Personalidade e escala diluídas em conversa burocrática.** O GM converteu Gerard (arrogante, deseja luta, Coração do Rei das Almas, Milagre) em avaliador cauteloso e fez a identificação de um alvo A ocupar menus sucessivos. O jogador reforça a imortalidade de Gerard e os ranks Rei dos companheiros e Imperial de Dante. Recomendação: separar a informação profissional de Albrecht da avaliação de perigo do grupo; Gerard procura o embate e Pernida aprende por curiosidade, sem prudência genérica. Consultar escala do engine antes de insinuar ameaça e entregar numa cena os detalhes do contrato solicitados, sem portas sucessivas para a mesma resposta. Não reescrever eventos já aplicados. Ponteiros: fichas dos três, `policies/npc_conduct.md`, `gm/dice.md`, `memory/narration_dna.md` da campanha.

- 2026-11-02 · `dante_silbern`, T000037 · **[Design] CD de busca herdada indevidamente do rank do contrato.** O GM usou `percepcao --dc mundo:A` (CD 21) para localizar uma bolsa entre teias, sem estabelecer que a ocultação era obstáculo A. O engine calculou corretamente a tabela solicitada; o erro foi a classificação do Mestre. Recomendação: derivar a dificuldade da ocultação concreta e conferir escala antes de rolar; rank do contrato ou da criatura não qualifica automaticamente toda tarefa no local. CON 30 não garante sucesso em tarefa realmente A (faixa 4 contra 3, só uma faixa), mas tarefa comum/profissional pode ser casual pela diferença de faixas. Rever T000037 apenas por retcon aprovado; preservar os dados reais, sem rerrolar para trocar o resultado. Referências: `gm/dice.md`, `rules/checks.json#forms`, `rules/attributes.json#task_bands`.
