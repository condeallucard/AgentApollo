# gm/ — protocolos que o agente executa

O "engine procedural": o que o agente de terminal faz, passo a passo, como
Game Master. Com Python, cada protocolo chama o engine (`engine/`); sem
Python, o mesmo protocolo é executado à mão sobre os mesmos JSON.

| Protocolo | Quando |
|---|---|
| `turn.md` | toda ação relevante do jogador (o loop principal) |
| `state_changes.md` | ao escrever `state_changes` e ao aplicar sem Python (checklist de validação) |
| `dice_and_oracle.md` | toda rolagem e toda pergunta que o estado não responde |
| `knowledge.md` | quem sabe o quê; montar o contexto de um NPC |
| `memory.md` | o que registrar e como lembrar |
| `time_and_world.md` | passagem de tempo, mundo vivo, time skip |
| `combat.md` | combate estruturado |
| `save_and_resume.md` | `/salvar`, `/sair`, `/continuar`, recuperação |
| `canon_and_divergence.md` | consultar cânone, criar conteúdo, divergir |
| `character_creation.md` | sessão zero e criação do PC |

Contratos dos papéis que executam estes protocolos: `agents/`.
