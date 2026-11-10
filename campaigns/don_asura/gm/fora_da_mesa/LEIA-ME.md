# Cena fora da mesa: guia para o agente externo

> Material da mesa, **não é estado**. O jogador joga uma cena num outro agente, que só tem acesso ao GitHub,
> e esse agente deixa aqui um resumo neutro. O Mestre desta mesa lê o resumo na volta e grava **um único
> turno** de corte de cena (`act_cut`) a partir dele. Os turnos jogados lá fora não entram na campanha.

## Onde ler (branch `claude/dreamy-hypatia-9h84d8`)

Repositório: `condeallucard/LIKE-MUSHOKU-TENSEI-IA-RPG---AgentApollo`, pasta `campaigns/don_asura/`:

| Arquivo | O que tem |
|---|---|
| `turns/T<n>.json` (o do ponto de partida), campo `narrative` | a cena até ali, com o menu em aberto |
| `scene.json` | quem está em cena e a situação |
| `entities/characters/pc_don.json` | o Don (o PC: só o jogador decide o que ele faz, fala e sente) |
| `entities/characters/npc_<nome>.json` (cada NPC em cena) | corpo, voz, o que cada uma quer (`profile`) |
| `agent_state/npc_<nome>.json` | humor, intenção e trajetória de cada uma |
| `memory/narration_dna.md` | o estilo desta mesa: 3ª pessoa próxima, presente, pt-BR; o Don conversa em travessão |
| `world/table_rules.json` | regras da mesa (poligamia aceita na casa; as NPCs agem e o Don responde) |

**Ponto de partida:** o turno que o jogador indicar, normalmente o último **de jogo** em `turns/` (os de
`intent.type` `meta.*` não contam: são ajuste de mesa, como o T000010). A
situação, a hora e quem está em cena estão no `narrative` dele e em `scene.json`; a agenda (rei, baile,
compromissos) está em `world/clock.json`. Leia as fichas e o `agent_state` de quem está em cena, não só destas três.

## O que vale lá fora também

- Só adultos (`physically_adult: true` na ficha; sem isso, nada íntimo, sob enquadramento nenhum). O "não" de uma NPC é "não".
- As NPCs agem pelo que querem (ficha e `agent_state`); o Don faz e diz só o que o jogador declarar.
- Nada da corte, da sucessão ou da Igreja muda nesta cena além do que elas já sabem (`knowledge/`).

## OOC do autor: como descrever (vale lá fora também)

- **O Don conversa.** A fala que o jogador dá sai na boca dele, em travessão e em parágrafo próprio, com a
  resposta da NPC em seguida, como em light novel. Nunca «ele dita», «ele faz a piada», «ele elogia».
- **Mamilo é mamilo ou bico, nunca só «ponta» ou «ponta grossa», e nunca a mesma fórmula para duas mulheres**
  («grosso» vale, quando é o dela). Regra inteira: `universes/mushoku_tensei/policies/content.md`, «Mamilo, de verdade».
  Leia `profile.chest.nipples` da ficha e
  diga, conforme a cena chega lá: a **cor** (com referência: «cor de canela torrada», «castanho-escuro, um tom
  acima da aréola»), o **tamanho** (pequeno, médio, grande, comprido), o **tipo** (estufado/puffy; o bico comum
  que estufa e, duro, vira bico; comprido; plano ou invertido), **o que faz ao endurecer** (a aréola se contrai
  e franze junto, o bico se ergue rígido) e a **sensibilidade** (frio, toque, olhar; como ela reage).
- O corpo pela forma e pelo olhar do Don, nunca por objeto (fruta, odre); a régua em cm fica na ficha, não na prosa.

## O que NÃO fazer

Não editar, criar ou apagar nenhum arquivo do repositório **além do resumo abaixo**. Nada em `turns/`,
`events/`, `entities/`, `relationships/` ou qualquer JSON.

## O que escrever

Um arquivo por cena: `campaigns/don_asura/gm/fora_da_mesa/<assunto>-<turno de partida>.md` (ex.: `banho-T000009.md`,
`noite-mila-T000015.md`), neutro e sem detalhe explícito, com estas seções:

```markdown
# <Assunto>, <dia do jogo> (a partir do T<n>)

## Duração
(de que horas até que horas do jogo, mais ou menos)

## Onde terminou
(lugar; quem ficou com o Don; quem de fora viu, ouviu ou entrou)

## O que aconteceu
(em termos gerais: quem com quem e até onde, em 3–6 frases)

## O que cada uma disse ou pediu que importa depois
- <NPC>:

## Como cada uma saiu
(humor, o que quer agora do Don)

## O que o Don prometeu ou decidiu
(só o que o jogador declarou)
```
