# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito.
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
- 2026-10-15 · klein_caelwyn T000190–T000192 (reclamação do jogador no T000193, válida) · **GM nerfou o
  Infinito e o estilo de luta do PC.** O menu do T192 ofereceu "abrir o Infinito só para a espada dele e
  aparar de verdade" e "gingar sem aparar", como se o Infinito ligado impedisse o corpo a corpo; o do T190
  ofereceu usar a espada do inimigo. A ficha já dizia o certo ("o que ele autoriza passa"; escola Deus-Norte,
  corpo é arma), e a sessão zero pediu Klein apelão como Gojo: luta de mãos nuas com o Infinito sempre
  ligado, apara com ele, bate com ele ligado. O GM leu "barrado antes do dado" como trava para o próprio
  PC. Dificuldades do GM: (1) nada na ficha diz em uma linha *como o PC luta* (estilo, arma ou não, como
  apara), e a régua do `recap`/`turn new` não mostra isso; (2) o `attack` diz "barrado" para o golpe que
  chega, mas não diz que o golpe que sai do PC passa, e o GM inventou a dúvida; (3) o "warm up" do jogador
  era uma referência (meme do Goku) que o GM não conhecia e preencheu com aquecimento de boxe, sem
  perguntar. Proposta: campo `profile.combat_style` (ou na voz do PC) impresso na régua 📏 do `turn new`, e
  uma linha no `attack` contra quem tem `always_on_barrier` lembrando que o barrado é só o que entra;
  referência cultural que o GM não conhece se pergunta em uma linha, sem inventar. Regra de mesa gravada na
  campanha no T000193.
