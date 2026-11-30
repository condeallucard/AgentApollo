# Goal do Demiurgus: implementar o Solo Leveling

Rascunho de 29/11, **espera o OK do autor** antes de ser disparado. Disparar numa **sessão separada** (o
cursor do SL pede a leva de engine geral fora da conversa de curadoria). Ao fechar o goal, este arquivo sai da
árvore e fica no git, como o do Naruto (`git show 422351ce:dev/demiurgus/naruto/GOAL.md`).

## O modo

**MODO DESENVOLVIMENTO, no papel de Demiurgus** (AGENTS.md §2; contrato em `dev/demiurgus/README.md`).
Nada de MODO JOGO nem DESIGN; o goal vence os outros cursores. Regra só para erro que acontece, peça a peça,
e o engine daqui vence.

## O pedido

Implementar, sem o autor na conversa, nos **dois repositórios**: este (`MUSHOKU TENSEI RPG`) e
`MUSHOKU TENSEI - DEV` (ao lado, em Documentos; a mesa de teste é a `giraud_ashton`).

Ler antes de começar: `AGENTS.md`, `dev/demiurgus/README.md`, `dev/demiurgus/solo_leveling/triagem.json`
(cada peça com `condicao`, `testes`, `plano`, `inerte_no_mt`), `dev/demiurgus/solo_leveling/rascunho.md`
(a camada 1: as decisões do autor e os fatos da obra), `dev/fluxo-da-leva.md`, `docs/architecture.md` e
o universo Naruto como molde de universo novo (`universes/naruto/`).

## As levas (o detalhe está em `triagem.json#plano`)

As levas levam o número seguinte do Dev (a próxima é a 223).

- **A, engine inerte que só o SL liga:**
  - T-003, faixa de alcance e portador público;
  - T-010, portal como entidade com relógio;
  - T-011, gerador por tabela no tick;
  - T-012, agendado com intervalo sorteado;
  - T-023, segunda moeda declarada pelo universo;
  - T-024, nível e pontos, e o teto de atributo;
  - T-027, crítico por atributo e rerrolagem;
  - T-033, jogo da casa;
  - T-014, relógio local do Portal Vermelho (×24: o mundo anda 1 hora por dia dentro; dentro, relógio de
    cena só para fome, frio e cansaço; nada do mundo dispara pelo de dentro);
  - T-006, fama de facção e região global, se o grep mostrar que precisa de código.

  Antes de criar, conferir o que já existe (`rules/seeds.json`, o agendado do tick, `summon_contract`,
  `npc_contest`, `orders`).
- **B, universo `solo_leveling`:**
  - `universe.json`;
  - `rules/` (calendar com `world_pace: instantaneo`, attributes com a régua de 7 faixas, economy em won,
    portals, system, social, laws, origins, narration);
  - `adaptation/` (a sessão zero: modo canônico ou graça livre, tipo de PC, penalidade, Sorte, redespertar);
  - `source/` com o rascunho como camada 1.

  Número sem fonte entra `provisional`.
- **C, cânone do SL:**
  - registros `SL-CAN-NN` com `source` e camada (anime até Jeju, obra pela manhwa, autor);
  - a fila dos Monarcas (T-038, `canon/history/fila.json` no formato do Naruto), com cada evento que a obra
    resolveu pelo Jinwoo marcado para o oráculo (T-040), e o reset da Taça removido (T-039);
  - as facções e o elenco da pesquisa de 29/11 (a nomenclatura conflitante das guildas vira pendência,
    nunca palpite).
- **D, sandbox do SL:**
  - mesa curta: criação de um Jogador do Sistema, o celular com a lista de portais, o leilão de um C, a raide
    solo, a venda com 40%, uma extração de sombra e a Loja em ouro;
  - `validate` verde;
  - arquivada na tag `arquivo/sandbox-solo-leveling` e removida da árvore.

  As escolhas da sandbox são de teste, nunca decisão do autor.

## As travas (não se negociam no meio do goal)

1. **O MT e o Naruto não mudam.** Antes da leva A, gravar fora da árvore (scratchpad) o
   `python3 -m engine validate <c> --json` de cada mesa (aqui: don_asura, dante_silbern; no DEV:
   giraud_ashton) e as regras fundidas do MT e do Naruto (`Universe("<id>").rules(<nome>)` de cada arquivo).
   No fim de cada leva, as regras saem iguais e o validate dá os mesmos erros e avisos. Se der diferença, a
   leva não fecha.
2. **Só o que está no plano.** Peça em `proposta`, `pendente_autor` ou fora das levas não se toca. A T-007
   (domínio de empresa) fica fora até a medida do T-003 do Naruto.
3. **Peça que pede o autor** (`pendencias_do_goal`: P-SL-05 a forma da pergunta da sessão zero, P-SL-07
   domínio; e qualquer número sem fonte na obra): entra `provisional` ou se pula, com a recomendação e o
   porquê, e o goal segue. Nada se decide pelo autor. Os números já decididos (patentes, intervalos da fila,
   bônus, Loja) entram `provisional` como estão na triagem, sem mexer.
4. **Fluxo de leva** (`dev/fluxo-da-leva.md`):
   - worktree desde a primeira edição, nos dois repositórios;
   - rebase no main + `merge --ff-only`, porque as mesas estão ao vivo;
   - teste que reprova no código antigo e passa no novo;
   - regra agnóstica (sem id de campanha) e arquivos LF;
   - suíte inteira com `-j 4` uma vez no fim de cada leva;
   - commit só de arquivos de dev, nunca `campaigns/`;
   - push normal no fim de cada leva, nunca force;
   - não entrar em MODO JOGO nem tocar as mesas.
5. **Ao fechar cada leva:** a peça vira `estado: "feito"` com os commits dos dois repositórios, e
   `python3 -m engine retomar --mode dev --persona demiurgus/solo_leveling --next "<o que falta>"`.

## Subagentes: só onde pagam (medido em 29/11)

Cada subagente começa do zero: relê o contrato, o engine e a triagem. Isso custa e não acelera trabalho que
toca os mesmos arquivos. Medida desta curadoria: 4 subagentes de pesquisa, ~440 mil tokens; 2 trouxeram
dado bom (ouro do Sistema, preços de Seul) e 2 voltaram quase vazios (won acima de C, facções), porque a
Fandom e a webnovel.com recusam o fetch. A sessão do goal é o **orquestrador** e a única que commita.

| onde | subagente? | por quê |
|---|---|---|
| **Leva A** (engine) | **não**: o orquestrador faz peça a peça | quase toda peça mexe em `engine/` (apply, knows, money, checks, world); em paralelo daria conflito, e o contexto do engine é o que o orquestrador já tem |
| **Leva B** (universo) | **sim**, de 4 a 6 em paralelo, um por arquivo de regra (economy, portals, system, attributes+calendar, social+laws+narration, adaptation) | arquivos disjuntos, cada um especificado pela triagem; o orquestrador escreve `universe.json` e o índice e revisa cada um |
| **Leva C** (cânone) | **só 1 a 2 de pesquisa**, de leitura, no wuxiaworld.eu (carrega; a novel tem o que a Fandom recusa) | a pesquisa por busca voltou rala; um escritor só grava o `canon/` |
| **Segundo repositório** | **não**: `git format-patch` daqui e `git am` lá, depois a suíte e o validate da `giraud_ashton` | é cópia mecânica; subagente só se o patch não aplicar |
| **Revisão** | **sim**, 1 por leva, antes do commit, contra as travas 1 a 3 | olho de fora, sem o viés de quem escreveu |

- Nenhum subagente commita nem faz push.
- Dois escritores nunca tocam o mesmo arquivo: antes de delegar, o orquestrador lista os arquivos de cada um.

## Pronto quando

- A, B, C e D com commit e push nos dois repositórios;
- toda peça dessas levas em `feito` ou `pendente_autor` na triagem;
- suíte verde nos dois; regras do MT e do Naruto e o validate das mesas iguais aos de antes da leva A;
- sandbox do SL validada e arquivada na tag;
- o cursor `demiurgus/solo_leveling` dizendo o que sobra;
- a última mensagem ao autor: o que foi feito por leva, os commits, as pendências com a recomendação, e o
  que não foi conferido.

## Fora do goal (com o autor)

1. A forma da pergunta da sessão zero, conferida com o autor na sandbox.
2. A T-007 depois da medida do T-003 do Naruto.
3. A primeira mesa de verdade do SL, que mede os números `provisional`.
