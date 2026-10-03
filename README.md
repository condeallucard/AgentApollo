# AgentApolo — RPG persistente de Mushoku Tensei para agentes de terminal

Um RPG de mundo persistente jogado **diretamente por um agente de IA no
terminal** (Codex CLI, Claude Code ou equivalente). O agente é o Mestre; o
**workspace é o jogo**: o estado do mundo vive em JSON, a memória fica em
arquivos e o [`AGENTS.md`](AGENTS.md) define as regras. Feche e reabra
quando quiser: qualquer agente compatível continua a campanha a partir dos
arquivos.

```
JOGADOR → agente (GM) interpreta → engine/regras resolvem → WORLD STATE registra
        → MEMÓRIA preserva → NARRADOR conta → o mundo continua (NPCs, facções, tempo)
```

## Como jogar

1. Abra um agente de terminal nesta pasta.
2. Diga **`/continuar demo_roa`** (campanha de exemplo) ou **`/novo`**.
3. Jogue em texto livre. Guia: [`docs/player_guide.md`](docs/player_guide.md).

Python 3.10+ é recomendado (o engine valida e grava o estado e rola dados
verificáveis), mas **não é obrigatório**: sem Python, o agente segue os
mesmos protocolos à mão (`gm/`) e rola com `tools/roll`.

## Princípio

**A narrativa não é a fonte da verdade; o estado persistente é.** O engine
guarda a verdade (valida, aplica, rola, avança relógios); o agente dá o
significado (interpreta, decide pelos NPCs, narra) e só grava pelo engine.

Cinco camadas separadas por campanha: **WORLD STATE** (`world/`,
`entities/`…), **KNOWLEDGE** (`knowledge/`), **MEMORY** (`events/`,
`memory/`, `scene.json`), **AGENT STATE** (`agent_state/`), **NARRATIVE**
(campo `narrative` dos turnos).

## Estrutura

| Pasta | O quê |
|---|---|
| `AGENTS.md` / `CLAUDE.md` | contrato do projeto (agnóstico; `CLAUDE.md` só importa o `AGENTS.md`) |
| `.agents/skills/` | procedimentos jogáveis (padrão aberto `SKILL.md`; `.claude/skills` é link) |
| `engine/` | motor em Python, só biblioteca padrão (`python3 -m engine --help`) |
| `gm/` | protocolos do Mestre (turno, dados, conhecimento, memória, tempo, combate, save) |
| `agents/` | contratos dos papéis (GM, Rules, World, NPC, Narrator) e permissões |
| `universes/mushoku_tensei/` | regras (JSON), políticas, cânone com fonte e confiança, adaptação, originais em `source/` |
| `campaigns/` | `_template/` e as campanhas (saves vivos) |
| `docs/` | auditoria, pesquisa, arquitetura, formato de estado, guia do jogador |
| `tests/` | testes (`python3 -m unittest discover -s tests -v`) |

## Documentos

- [`docs/system_audit.md`](docs/system_audit.md) — auditoria dos `.md` originais
- [`docs/research/rpg_architecture_research.md`](docs/research/rpg_architecture_research.md) — pesquisa (D&D, PF2e, GURPS, Blades, Ironsworn, Mythic; RePoG, Questforge, Vellum, CCGM, tabletop-dm, narutorpg…)
- [`docs/architecture.md`](docs/architecture.md) — arquitetura
- [`docs/state_format.md`](docs/state_format.md) — formato dos arquivos de estado
- [`engine/README.md`](engine/README.md) — o engine e o contrato com módulos de universo

Outro universo além de Mushoku Tensei: crie `universes/<novo>/` com as
mesmas peças; engine, protocolos e skills não mudam.

O mundo é o do autor: o Sistema Mestre e as lores em `universes/mushoku_tensei/source/`
vencem sempre; a obra original só soma onde eles não falam, marcada como tal
(`canon/README.md`).
