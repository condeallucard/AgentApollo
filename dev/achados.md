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

> **Replay da poda (2026-10-16).** Um DM de contexto limpo jogou T000205–T000209 numa cópia da
> `klein_caelwyn` (`git show 1f9db2e:dev/plano_poda.md` §7). Nenhum furo veio da poda; estes já existiam.

- 2026-10-16 · replay da poda (T000209) · **Oráculo de um fio com palavras de outro.** A pergunta "alguém
  perguntou pela criança de olhos azuis?" usa o quadro de `thread_assassinos`, mas pertence a
  `thread_olhos_de_milis`, que não tem quadro; `--thread` não serve e saiu `ORACLE_FISHING`, depois do
  dado já rolado. Esperado: a regra dizer o que fazer, e o aviso antes do d100. Suspeitos:
  `gm/dice_and_oracle.md` §3-A.4, `engine/checks.py` (oráculo).
- 2026-10-16 · replay da poda (T000206) · **`NPC_UNKNOWN_KNOWLEDGE` sem pista do dono.** O `apply` lista os
  K… gerados sem o holder; o DM pôs na NPC um K do PC e só achou o certo rodando `knows`. Suspeito:
  saída do `apply`.
- 2026-10-16 · replay da poda (T000205, T000206) · **Rótulo de período incoerente.** 19:00 "fim da tarde"
  passou; 19:05 avisou `TIME_LABEL_CLOCK`. Suspeito: `rules/calendar.json`, faixas dos períodos.
- 2026-10-16 · replay da poda (T000207) · **Importância 5 ou 6 decide a bênção do patrono.** A escala de
  `gm/memory.md` ("4–6 relevante para um fio") deixa ao GM o número que liga a oferta obrigatória
  (`#patron.unasked_offer`). Suspeitos: `gm/memory.md`, `rules/origins.json#patron`.
- 2026-10-16 · replay da poda (T000208) · **Etiqueta digitada pelo jogador.** `[Furtividade · AGI]` em texto
  livre, fora do menu: a regra das etiquetas só fala de menu. Suspeito: `policies/narration.md` §6.5.
- 2026-10-16 · replay da poda (T000208) · **Pular cena pendente.** "Depois do jantar" elide uma cena
  pendente; o `skip_requested` só existe para cena íntima. Suspeito: `policies/narration.md` §1-A.
- 2026-10-16 · replay da poda (T000208) · **Opção de menu conta como aparição.** Citar a Kira numa opção
  gravou aparição dela (`mentions`), o que distorce a rotação de elenco. Suspeito: `engine/apply.py`
  (rotação pelo `mentions`).
- 2026-10-16 · replay da poda (T000209) · **Figurante sem ficha não decide.** Sem ficha, o taberneiro não
  tinha `npc_decisions`; nenhuma regra diz quando o figurante vira ficha. Suspeitos:
  `gm/state_changes.md` (esboço), `agents/npc.md`.
- 2026-10-16 · replay da poda (T000208, T000209) · **Limiar do mundo vivo.** Em 3/3 não apareceu
  `▶ pendente`; em 4/3, sim. O `gm/turn.md` diz "já passaram N turnos". Suspeitos: `gm/turn.md` §3.4,
  contador no `apply`/`recap`.
