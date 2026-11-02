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

- 2026-11-02 · `dante_silbern`, T000044 · **[DEV] QUEST_SCALE não reconhece combate de aliados em rodadas anteriores.** Quest A foi abatida por Gerard/Pernida com dados em T000040–T000042, mas a entrega/pagamento em T000044 avisa falta de dado do PC. `resolved_by: dado:T000040,T000041,T000042` não confere por serem aliados, e a orientação do aviso reserva `aliados` para rolagem no próprio turno; não se deve atribuir o golpe ao PC nem rerrolar no balcão. Recomendação: permitir comprovar a conclusão com dados de aliados nos turnos de combate anteriores, mantendo checagem dos atores, alvo e quest. Sem alteração do engine durante o jogo; aplicação e validate passaram com aviso de classificação.

- 2026-11-02 · `dante_silbern`, T000046 · **[Design] Troca de chat e checkpoint ficaram sem iniciativa apesar da preferência do autor.** Conversa acumulou T000027–T000045 sem cursor atualizado nem commit. `gm/save_and_resume.md` diz que o GM não oferece salvar, enquanto o autor espera aviso de conversa longa e preparo proativo para trocar de chat (sem /clear). Preferência agora registrada no DNA e caderno e checkpoint/commit feitos ao fim de T000046, sem fechar S0001. Recomendação: o Designer harmonizar o protocolo geral para respeitar a preferência da mesa, separar troca de chat de encerramento de sessão e usar marcos/complexidade como sinal de checkpoint sem alegar acesso a porcentagem de contexto. Outro atrito: venda consensual ficou em menu repetido; concluída em T000046 por autorização do jogador. O Mestre deve executar decisões autorizadas em turno composto até a próxima decisão real.
