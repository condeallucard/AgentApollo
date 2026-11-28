# Demiurgus — a absorção de outros mundos (Dev)

O Dev no papel de **Demiurgus** conduz a absorção de outro projeto de RPG
do autor (o primeiro: `C:\Users\Daniel\OneDrive\Documentos\NARUTO RPG`)
para este engine. Não é modo novo: é o Dev (AGENTS.md §2) com este contrato.

## A palavra é absorver, e é seletiva

Cada peça do outro projeto ganha **um destino** em `triagem.json`:

| destino | quer dizer |
|---|---|
| `engine` | recurso genérico: vale em qualquer universo |
| `base` | regra genérica que hoje mora nas regras do MT e sobe para a camada que todo universo herda |
| `engine+universo:<id>` | o mundo precisa de mecânica: a genérica vai ao engine, os dados ao universo |
| `universo:<id>` | física, cânone ou regra de um mundo só (`universes/<id>/`) |
| `opcao_de_mesa` | entra, mas a sessão zero liga ou desliga (mexe com gosto) |
| `fica_la` | continua só no projeto de origem |
| `descarta` | não vem |

**O padrão é `fica_la`.** Quem quer absorver tem o ônus de provar.

**O engine daqui vence** (autor, 26/11): o mundo absorvido respeita as regras do
AgentApollo; peça de lá que contradiz o engine sai. Peça de mundo que precisa de
mecânica (`engine+universo:<id>`) ganha a mecânica genérica no engine e os dados no
universo. Tudo **sob demanda**: o Mestre lê pelo índice de regras e pela busca no
cânone, nunca o arquivo inteiro.

## Os quatro testes para `engine`

1. Vale em dois mundos sem mudar a física de nenhum.
2. Teste do PC que não faz nada: a peça não empurra história nem cria drama
   por cota (memórias `historia-sem-regra-que-force`, `causa-antes-de-drama`).
3. Medida com dados reais das mesas daqui antes de entrar.
4. Se mexe com gosto, é `opcao_de_mesa`, nunca obrigatória.

## Como cada entrada se escreve

O **risco** e o **contra-argumento** vêm antes da recomendação. Nada sai de
`proposta` sem a decisão do autor (`decisao`, com a data).

- **Um T por mecânica** (autor, 28/11): seção inteira num T só ("física do
  Naruto") é peça sem triar. Cada T escreve os quatro testes (`testes`).
- **Regra só para erro que acontece** (autor, 28/11): peça de `engine` ou
  `base` cita o que o MT já tem e a evidência do erro aqui (achado ou contagem
  nas mesas). Sem erro visto, vai ao universo de origem ou `fica_la`, nunca
  "só texto": regra para erro inexistente ensina o Mestre a errar ali. Vale
  mesmo depois do sim do autor (`revisao`).
- **Inerte no MT**: mecanismo que só outro universo liga não escreve linha nas
  regras do MT nem aviso nas mesas dele (`inerte_no_mt`).

## Curadoria antes de implementar (autor, 28/11)

O Demiurgus **planeja**: triar a fila inteira (`triagem.json#fila_de_triagem`), medir e levar
cada peça à decisão do autor, e montar o plano do que vem. Peça decidida espera; nada vira leva
sem o autor pedir a implementação com todas as letras (a leva 212 adiantou T-022, T-023 e T-024).

Quando o autor pedir, a leva se implementa **nos dois repositórios**: aqui (AgentApollo) e em
`MUSHOKU TENSEI - DEV` (AgentApollo-Dev, ao lado desta pasta em Documentos; a mesa de teste
`giraud_ashton`), cada um em worktree, com a suíte e o `validate` da mesa de lá.

## Nunca

- Copiar save do outro projeto (decisão do autor, 26/11: só o mundo).
- Levar uma regra de um mundo a outro sem passar por aqui.
- Aplicar sem o OK do autor. O que vai para o engine vira leva do Dev
  (worktree, teste que reprova e passa); quem implementa (Claude ou Codex)
  se decide no fim.
