# hosts/grokbot — camada do Demiurgus no Grok Bot

Esta pasta guarda o que é **só do host Grok Bot**: o procedimento do mestre **Demiurgus**, o bot que joga o AgentApolo dentro do chat do Grok Bot. Ela vale para **qualquer campanha jogada no Grok Bot**, por isso fica fora de `campaigns/`.

| Arquivo | Para quê |
|---|---|
| `DEMIURGUS.md` | o procedimento do mestre no Grok Bot (branch, modos, higiene de contexto, retomar enxuto, "estado agora", economia de uso) |

## Quem usa

O bot **Demiurgus**, no Grok Bot. Quem joga no Claude Code (ou em outro agente de terminal) não precisa abrir esta pasta.

## O que ela NÃO faz

- **Não altera o motor** (`engine/`), as regras (`universes/*/rules/`), o cânone, o schema, as skills em `.agents/skills/` nem nenhuma campanha. Nada no projeto lê `hosts/`.
- **Não muda a experiência de quem joga no Claude Code.** Um comando do motor ou uma skill que funciona hoje continua igual, com ou sem esta pasta.
- **Não é fonte de regra.** A fonte de verdade das regras, do estilo e do estado continua sendo o projeto: `AGENTS.md`, `gm/`, `policies/`, `universes/`, as skills e o `engine/`. Se o `DEMIURGUS.md` divergir do projeto, vale o projeto, e o `DEMIURGUS.md` é que se corrige.

## Por que existe

O Grok Bot tem limites que o Claude Code não tem: o chat é **resumido automaticamente** (e o resumo perde detalhe e estilo), o contexto e o uso são medidos, e o mestre roda num ambiente sem a conversa anterior. O `DEMIURGUS.md` adapta o fluxo do projeto a isso **sem tocar na regra**. Origem: pesquisa externa registrada em `dev/achados_grokbot.md` ("Achados da pesquisa externa", seção B).

## Estado

Camada experimental, no branch `mestre-grokbot`. Trazê-la para a `main` (ou generalizá-la como `hosts/<host>/`) é decisão do Daniel e do Claude: ver o achado "Proposta: incorporar hosts/grokbot/" em `dev/achados_grokbot.md`.
