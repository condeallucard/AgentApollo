# Goal do Demiurgus: implementar a absorção do Naruto RPG (levas A, B, C, C2, D)

Decidido pelo autor em 2026-11-28 (pop-up). Este arquivo sai da árvore quando o goal fechar (fica no git).

## O pedido

Implementar, sem o autor na conversa, as levas **A → B → C → C2 → D** de `dev/demiurgus/triagem.json#plano`,
nesta ordem, nos **dois repositórios**: este (`MUSHOKU TENSEI RPG`) e `MUSHOKU TENSEI - DEV` (ao lado, em
Documentos; mesa de teste `giraud_ashton`). Tudo vai nos dois, inclusive o universo Naruto.

Ler antes de começar: `AGENTS.md`, `dev/RETOMAR.md`, `dev/demiurgus/README.md` (as regras de curadoria),
`dev/demiurgus/triagem.json` (o plano e cada peça, com `condicao`, `testes`, `revisao`, `inerte_no_mt`),
`dev/fluxo-da-leva.md` (o fluxo de toda leva) e `docs/architecture.md`.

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
- cursor do Dev dos dois repos dizendo o que sobra (leva E, a pesquisa T-127/T-021, as pendências do autor);
- a última mensagem ao autor: o que foi feito por leva, os commits, as pendências com a recomendação,
  e o que não foi conferido.
