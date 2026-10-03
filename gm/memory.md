# Memória em camadas

> "A conversa é volátil. Os arquivos são autoritativos. Se está no chat e
> não está em arquivo, não aconteceu."

| Camada | Arquivo | Quem escreve | O que guarda |
|---|---|---|---|
| **Imediata** | `scene.json` | engine (campos `scene`, `menu` do turno) | onde, quando, presentes, situação, últimas trocas, última imagem, **menu em aberto**, pergunta pendente |
| **Episódica** | `memory/episodic/S<n>.md` | engine (`memory.episodic`) | uma linha por turno, com data, local e ids de evento |
| **Ledger** | `events/S<n>.json` | engine (`events`) | o que aconteceu, com atores, testemunhas, importância; imutável |
| **Persistente** | `memory/persistent.json` | engine (`memory.persistent` / `resolve_persistent`) | promessas, dívidas, feridas, mistérios, decisões, consequências, segredos, objetivos (importância 1–10) |
| **Histórica** | `memory/chronicle.md` | engine (eventos ≥ 6 + `memory.chronicle`) | crônica por data do jogo, inclusive fora de cena |
| **Sessão** | `memory/sessions/S<n>.md` | **agente** (antes de `session close`) | resumo da sessão |

## O que entra em `memory.persistent` (callbacks)

O que precisa **voltar** depois: promessa feita, dívida, ferida (física ou
emocional), mistério aberto, decisão com consequência futura, segredo
revelado. Importância: 1–3 cor local · 4–6 relevante para um fio · 7–8
define arcos · 9–10 muda a campanha. Ao cumprir ou quebrar: `resolve_persistent`.

## Lembrar sem depender do contexto

```bash
python3 -m engine recap <c>                  # a imediata + pendências
grep -rn "npc_lilia" campaigns/<c>/events campaigns/<c>/memory
grep -n "loc_moinho_velho" campaigns/<c>/memory/episodic/*.md
```

Referência do jogador a algo que você não encontra ("como combinamos"):
**busque** nos arquivos; não ache → diga e pergunte. Nunca invente.

## Resumo de sessão (antes de `/sair`)

`memory/sessions/S<n>.md` com as seções:

```markdown
# Sessão S0001 — K450 Primavera 1–3
## Aconteceu
## Mudou no mundo
## Fios abertos
## Onde parou
## Próximos ganchos
```

O engine recusa fechar a sessão sem essas seções.

## Reflexões de NPC (fim de sessão ou de skip)

Para cada NPC com vínculo ≥ 2 com o PC ou que viveu algo importante na
sessão, registre uma reflexão no agent state dele — uma frase derivada do
que ele **sabe** (`from_knowledge` com os ids): via `npc_decisions`
(`agent_state.reflections`) ou operação `append` em
`agent_state/<npc>.json`, `by: npc:<id>`.
