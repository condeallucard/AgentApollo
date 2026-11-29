# Goal do Demiurgus: planejar e implementar a absorção do Naruto RPG

Decidido pelo autor em 2026-11-28 (pop-up). Este arquivo sai da árvore quando o goal fechar (fica no git).

## O modo

**MODO DESENVOLVIMENTO, no papel de Demiurgus** (AGENTS.md §2; contrato em `dev/demiurgus/README.md`).
Nada de MODO JOGO nem DESIGN, mesmo que um cursor de mesa pareça pedir: o goal vence os outros cursores.
O Demiurgus é crítico: regra só para erro que acontece, peça a peça, o engine daqui vence.

## O pedido

O goal é **planejar e implementar**, sem o autor na conversa, nos **dois repositórios**:
este (`MUSHOKU TENSEI RPG`) e `MUSHOKU TENSEI - DEV` (ao lado, em Documentos; mesa de teste `giraud_ashton`).
Tudo vai nos dois, inclusive o universo Naruto.

Ler antes de começar: `AGENTS.md`, `dev/RETOMAR.md`, `dev/demiurgus/README.md` (as regras de curadoria),
`dev/demiurgus/naruto/triagem.json` (o plano e cada peça, com `condicao`, `testes`, `revisao`, `inerte_no_mt`),
`dev/fluxo-da-leva.md` (o fluxo de toda leva) e `docs/architecture.md`.

### Fase 1, planejar (fecha a curadoria antes de qualquer código)

- Rever o lote 1 (T-001 a T-024) com a regra do erro visto, como o lote 3 foi revisto: cada peça de
  `engine` ou `base` cita o que o MT já tem e a evidência do erro aqui (achado em `dev/achados_feitos.md`
  ou contagem nas mesas); sem erro, vai ao universo Naruto ou `fica_la`, com `revisao`.
- Conferir cada peça das levas A–D contra o engine atual (grep dos códigos de aviso e das chaves das regras)
  e escrever, na peça, o plano de implementação: arquivos, teste que reprova, prova do inerte.
- Gravar a linha de base do inerte (trava 2) antes de qualquer edição.

### Fase 2, pesquisar o cânone que a implementação pede

- **Cânone do Naruto:** o que a transposição precisar e o corpus de lá não disser se pesquisa de verdade
  (web, databooks, wiki com fonte), nunca de memória; o registro leva `source`. Só o que o cânone não
  responde vira `pendente_autor`.

### Fase 3, implementar

As levas **A → B → C → C2 → D** de `triagem.json#plano`, nesta ordem (detalhe abaixo).

## As travas (não se negociam no meio do goal)

1. **O MT não muda.** Física do Naruto nunca entra no MT: chakra de dois eixos, faixas de esgotamento,
   afinidade e roda das naturezas, membro e olho sem cura, um rank acima, técnica colaborativa, dispensa do
   nome sob furtividade, taxa de colheita, estados de ferimento sem PV (descartado), atributos do Naruto.
   Mecanismo que só o Naruto liga é **inerte no MT**: nenhuma linha nova em `universes/mushoku_tensei/`
   e nenhum aviso novo nas mesas do MT.
2. **A prova do inerte, em toda leva e nos dois repos:** antes da leva A, gravar fora da árvore (scratchpad)
   a saída de `python3 -m engine validate <c> --json` de cada mesa (aqui: don_asura, dante_silbern; no DEV:
   giraud_ashton e as cópias) e as regras do MT como o engine as lê (`Universe("mushoku_tensei").rules(<nome>)`
   de cada arquivo). No fim de cada leva, as regras do MT saem iguais (o T-017 só move para `_base`, sem
   mudar o resultado fundido) e o validate dá os mesmos erros e avisos. Diferença = a leva não fecha.
3. **Só o que está no plano.** Peça `fica_la`, `revisto`, `ja_aqui`, `depois`, `pesquisa_dev` ou `feito` não
   se toca. Regra só para erro que acontece: nada de "só texto" novo no MT.
4. **Peça que pede o autor** (numerar os NPCs canônicos, T-116; os números da curva de vida, T-014; como a
   divergência liga na sessão zero, T-002; qualquer número sem fonte no cânone): pular, gravar na peça
   `estado: "pendente_autor"` com a recomendação e o porquê, e seguir. Nada se decide por ele.
5. **Fonte do Naruto** (`C:\Users\Daniel\OneDrive\Documentos\NARUTO RPG`): só leitura. O save
   (`campaigns/gojo`) nunca vem (T-006). O corpus vai intocado para `universes/naruto/source/`; o jogo lê
   `canon/` e `rules/` sob demanda, nunca o arquivo inteiro.
6. **Fluxo de leva** (`dev/fluxo-da-leva.md`): worktree desde a primeira edição nos dois repos, rebase no
   main + `merge --ff-only` (as mesas estão ao vivo), teste que reprova no código antigo e passa no novo,
   regra agnóstica (sem id de campanha), arquivos LF, suíte inteira com `-j 4` uma vez no fim de cada leva,
   commit só de arquivos de dev (nunca `campaigns/`), push normal no fim de cada leva, nunca force.
   Não entrar em MODO JOGO nem tocar as mesas.
7. **Ao fechar cada leva:** a peça vira `estado: "feito"` com o commit dos dois repos em `triagem.json`;
   `python3 -m engine retomar --mode dev --next "<o que falta>"` nos dois repos.

## As levas (o detalhe de cada peça está em `triagem.json`)

- **A, camada base:** T-017 (universes/_base/rules + fusão por chave em `Universe.rules`, o universo vence;
  o índice 📇 também funde), subindo o que é genérico (T-016, T-030). Prova: MT fundido idêntico.
- **B, engine para dois mundos:** T-034 (universe.json declara recurso, eixos, ranks, atributos, perícias e
  instituição de trabalho; o grep de palavra de mundo no engine vira teste com lista de compatibilidade) e os
  mecanismos inertes T-041, T-044, T-047, T-048, T-054, T-066, T-072, T-074, T-077, T-101, T-102, T-109.
- **C, universo Naruto:** toda peça `universo:naruto` (física, cânone NT-CAN-NN, lore, databooks, dados,
  registro). Prova: o método do `bench_chakra` passa na tabela transposta; `canon search` de 20 perguntas de
  mesa acha o registro.
- **C2, consulta entre mundos (T-004):** engine, vale em todo universo; só leitura, marcada como de outro
  mundo, nunca vira lei do anfitrião.
- **D, mecânicas de mundo do Naruto:** T-001 (com o eixo canônico de 53-4), T-002, T-011, T-012, T-013,
  T-014, T-015, T-033, todas inertes no MT.
- **A prova de que o Naruto roda:** no fim, uma mesa-sandbox curta no universo naruto (criação e alguns
  turnos com `check`, cast de jutsu, `canon get` e a consulta do C2), `validate` verde; depois arquivada na
  tag `arquivo/sandbox-naruto` e removida da árvore.

## Pronto quando

- A, B, C, C2 e D com commit e push nos dois repositórios;
- toda peça dessas levas em `feito` ou `pendente_autor` em `triagem.json`;
- suíte verde nos dois; regras do MT e validate das mesas iguais aos de antes da leva A;
- sandbox Naruto validada e arquivada na tag;
- lote 1 revisto;
- cursor do Dev dos dois repos dizendo o que sobra (as pendências do autor, com a recomendação);
- a última mensagem ao autor: o que foi feito por leva, os commits, as pendências com a recomendação,
  e o que não foi conferido.

## Fora do goal (depois dele, com o autor)

1. O autor lê o relatório e decide as peças `pendente_autor`.
2. **Leva E, medir:** T-003 (domínio em ciclo curto, na don e na dante) e T-042 (o método do bench_chakra
   com âncoras do cânone do MT). Só medem; trocar número ou regra do MT é decisão do autor.
3. **Pesquisa de storytelling (T-127, absorve o T-021):** as duas narrações lado a lado, lendo as fontes de
   verdade (`NARUTO RPG/dm/NARRACAO.md`, RePoG, Swain, Parker/Stone, Maass, Rowling, `REFERENCIAS.md`;
   aqui `policies/narration.md` e os avisos do engine). Entrega: lista curta com fonte, erro visto nas mesas,
   brecha e recomendação; o Designer e o autor decidem.

O goal não toca nesses três: o cursor final os lista como o próximo passo.
