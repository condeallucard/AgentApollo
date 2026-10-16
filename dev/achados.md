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
- 2026-10-16 · klein_caelwyn T000201 (reclamação do jogador no T000202, válida) · **Marca de NPC
  escrita com conhecimento da Terra e virada em gancho.** A marca de Mirabel ("repete o passo de pés com que
  Klein a desviou no duelo") disparou no treino, e o GM a descreveu como "meio giro curto no calcanhar",
  um pivô de boxe que ninguém do mundo nomeia nem usa com espada, e ainda pôs no menu uma opção para o
  PC perguntar por ele. Quem conhece aquilo é o reencarnado, então quem traz o assunto é o jogador. O GM
  tinha muita coisa para pôr na cena e escolheu justamente o detalhe que só faz sentido com saber de fora.
  Dificuldades do GM: (1) a marca que nasce de um gesto do PC (cópia de técnica da Terra) não diz como o
  NPC a enxerga com as palavras dele; (2) nada lembra o GM de que o narrador também não usa vocabulário
  da Terra para descrever o que um NPC faz, além da fala do NPC; (3) a opção de menu nasceu da própria
  marca, contra o "nunca como assunto". Proposta: quando a marca vem de algo do PC reencarnado, a ficha
  guarda como o NPC a vê ("o passo estranho do herdeiro"), e o narrador descreve só o efeito visível; e
  uma checagem no menu: opção que cita a marca do NPC = aviso.
