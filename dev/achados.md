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

- 2026-11-02 · `dante_silbern`, abertura T000039 · **[DEV] Faixa local em objeto passa validate e derruba o evento de encontro.** `loc_labirinto_oeste.fauna_band` estava como {min:D,max:S}; `fauna_band` em engine/rules.py espera lista e desempacota as chaves min,max; o encontro falha com ValueError 'max is not in list'. Resolvido o save pelo turno T000039, representando a mesma faixa como [D,S], sem mudar fauna. Recomendação: validar formato de fauna_band no validate (casos lista válida e objeto rejeitado com erro legível), antes de calcular encontro; não deixar ValueError escapar. Não alterado engine durante o jogo.

- 2026-11-02 · `dante_silbern`, T000043 · **[DEV] Montador devolve TypeError ao set de testemunhas aninhadas.** `set events[3].witnesses npc_marta` tentou corrigir o vetor de evento fora de cena, mas o lote foi recusado com `can only concatenate str (not list) to str`, sem indicar formato esperado. Turno original aplicado sem esse lote; ambos os atores adquiriram conhecimento do evento, embora NPC_NO_VECTOR não conte o coator como vetor. Recomendação: aceitar lista de ids em witnesses aninhado ou recusar com erro de tipo legível; considerar coatores testemunhas para vetor quando são personagens diferentes e adquirem o evento. Sem alteração do engine em jogo.
