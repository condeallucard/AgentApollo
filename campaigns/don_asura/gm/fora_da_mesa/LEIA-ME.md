# Cena fora da mesa: guia para o agente externo

> Material da mesa, **não é estado**. O jogador joga uma cena num outro agente, que só tem acesso ao GitHub,
> e esse agente deixa aqui um resumo neutro. O Mestre desta mesa lê o resumo na volta e grava **um único
> turno** de corte de cena (`act_cut`) a partir dele. Os turnos jogados lá fora não entram na campanha.

## Onde ler (branch `claude/dreamy-hypatia-9h84d8`)

Repositório: `condeallucard/LIKE-MUSHOKU-TENSEI-IA-RPG---AgentApollo`, pasta `campaigns/don_asura/`:

| Arquivo | O que tem |
|---|---|
| `turns/T000009.json`, campo `narrative` | a cena até aqui, com o menu em aberto, que é o ponto de partida |
| `scene.json` | quem está em cena e a situação |
| `entities/characters/pc_don.json` | o Don (o PC: só o jogador decide o que ele faz, fala e sente) |
| `entities/characters/npc_nora.json`, `npc_flora.json`, `npc_mila.json` | corpo, voz, o que cada uma quer (`profile`) |
| `agent_state/npc_nora.json`, `npc_flora.json`, `npc_mila.json` | humor, intenção e trajetória de cada uma |
| `memory/narration_dna.md` | o estilo desta mesa: 3ª pessoa próxima, presente, pt-BR; o Don conversa em travessão |
| `world/table_rules.json` | regras da mesa (poligamia aceita na casa; as NPCs agem e o Don responde) |

Situação: **Dia 1 da primavera de K450, por volta das 8h40**, no banho de mármore da Ala do Herdeiro, de
porta trancada por dentro. Nora (34) está nua na água, atrás do Don, esfregando as costas dele. Flora (39), de
camisa de linho molhada, está ajoelhada na borda com óleo de rosa nas mãos, e disse que a frente dele é dela.
Mila (26) está no quarto, do outro lado da porta. **O rei espera o Don no gabinete ao meio-dia.**

## O que vale lá fora também

- Só adultos (as três têm `physically_adult: true`). O "não" de uma NPC é "não".
- As NPCs agem pelo que querem (ficha e `agent_state`); o Don faz e diz só o que o jogador declarar.
- Nada da corte, da sucessão ou da Igreja muda nesta cena além do que elas já sabem (`knowledge/`).

## O que NÃO fazer

Não editar, criar ou apagar nenhum arquivo do repositório **além do resumo abaixo**. Nada em `turns/`,
`events/`, `entities/`, `relationships/` ou qualquer JSON.

## O que escrever

Um só arquivo, `campaigns/don_asura/gm/fora_da_mesa/banho.md`, neutro e sem detalhe explícito, com estas seções:

```markdown
# Banho, Dia 1 da primavera de K450

## Duração
(de 8h40 até que horas, mais ou menos)

## Onde terminou
(no banho, no quarto; quem ficou com o Don; se a Mila entrou ou ouviu)

## O que aconteceu
(em termos gerais: quem com quem e até onde, em 3–6 frases)

## O que cada uma disse ou pediu que importa depois
- Nora:
- Flora:
- Mila (se entrou):

## Como cada uma saiu
(humor, o que quer agora do Don)

## O que o Don prometeu ou decidiu
(só o que o jogador declarou)
```
