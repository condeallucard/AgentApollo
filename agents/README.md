# agents/ — contratos dos papéis

O "sistema de agentes" deste projeto são **papéis** executados pelo agente
de terminal. Cada contrato define o que o papel **lê**, o que **produz**
(campos do registro do turno), o que **pode escrever** (via
`permissions.json`) e o que **nunca** faz.

| Papel | Contrato | `by` nas operações |
|---|---|---|
| GM / Orquestrador | `gm_orchestrator.md` | `gm` |
| Motor de regras | `rules.md` | `rules` |
| Mundo | `world.md` | `world` |
| NPC | `npc.md` | `npc:<id>` |
| Narrador | `narrator.md` | — (nunca escreve) |

## Execução

- **Um agente, em série** (padrão; RePoG): o agente principal executa os
  papéis em sequência no mesmo turno, respeitando cada contrato.
- **Com subagentes** (se a ferramenta oferecer): um papel pode ser
  delegado recebendo **somente** as entradas do contrato. É o modo
  preferido para o papel NPC, porque o isolamento de conhecimento fica
  real. Subagentes **propõem**; quem grava é sempre o agente principal,
  pelo engine (`apply`).
- O engine confere o que é mecanizável: permissões, conhecimento do NPC,
  narrador sem escrita, invariantes do universo.

## Criar um papel novo

1. Copie `_template.md` → `agents/<papel>.md`.
2. Declare em `permissions.json` → `roles.<papel>.write` (globs relativos
   à campanha).
3. Encaixe a chamada na skill `rpg-turn` (em que passo ele entra).
4. Escreva testes de limite em `tests/` (uma escrita permitida passa, uma
   proibida é recusada).
