# gm/ — protocolos que o agente executa

O "engine procedural": o que o agente de terminal faz, passo a passo, como
Game Master. Com Python, cada protocolo chama o engine (`engine/`); sem
Python, o mesmo protocolo é executado à mão sobre os mesmos JSON.

| Protocolo | Quando |
|---|---|
| `turn.md` | montagem do turno, turno sem Python e categorias (o passo a passo é a skill `rpg-turn`) |
| `state_changes.md` | ao escrever `state_changes` e ao aplicar sem Python (checklist de validação) |
| `dice.md` | toda rolagem: fontes do dado, teste, graus, quando não rolar |
| `oracle.md` | toda pergunta que o estado não responde: quem age, investigação, mistério |
| `knowledge.md` | quem sabe o quê; montar o contexto de um NPC |
| `memory.md` | o que registrar e como lembrar |
| `time_and_world.md` | passagem de tempo, mundo vivo, time skip |
| `combat.md` | combate estruturado |
| `save_and_resume.md` | `/salvar`, `/sair`, `/continuar`, recuperação |
| `canon_and_sources.md` | hierarquia de fontes (projeto > obra > RPG), cânone, criar conteúdo |
| `character_creation.md` | sessão zero e criação em passos (SM XI-2) |
| `patron.md` | o Deus Exterior: desenho, presença, bênçãos pedidas (SM XI-3) |
| `governance.md` | nobreza, casas, mapa político, governo vivo (SM §29–§30-C) |
| `domain.md` | ficha, estação, ministros, PIB (SM §30) |
| `checklist.md` | checklist do Mestre (SM §41) |

Contratos dos papéis que executam estes protocolos: `agents/`. Condução e
erros a evitar: `universes/mushoku_tensei/policies/` (`gm_conduct.md`,
`npc_conduct.md`, `narration.md`, `content.md`, `erros_canonicos.md`).
