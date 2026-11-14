# Guia do jogador

Você joga conversando com um agente de IA no terminal (Codex CLI, Claude
Code ou equivalente) aberto **nesta pasta**. O agente é o Mestre; os
arquivos são o jogo. Pode fechar o terminal quando quiser: na próxima vez,
qualquer agente compatível continua de onde parou.

## Começar

```
/novo                     → cria campanha e personagem (sessão zero em uma conversa)
/continuar [campanha]     → retoma (ex.: /continuar demo_roa)
```

Para experimentar sem criar nada: `/continuar demo_roa` (Rudi, mago de
Água, na guilda de Roa, K450).

## Jogar

Escreva o que seu personagem faz ou diz, em texto livre:

> Peço à Hanna detalhes sobre o moleiro e conto as moedas da bolsa.

O Mestre interpreta, rola os dados quando há resistência de verdade,
registra as consequências e narra. Todo turno termina num menu de 3 a 5
opções + "Outra ação" — o menu é sugestão, não limite.

As rolagens aparecem assim:

```
🎲 CAR 1d20-1 = [11]-1 = 10 vs CD 13 → FALHA (margem -3)
⚙️ CAR 8 → mod -1 (ficha pc_rudi) · CD 13 = social 'profissional' (faixa 12–14)
```

A segunda linha diz de onde veio cada número: o Mestre não escolhe dado
nem CD.

### Falar a magia

Feitiço não é lista fechada: você diz **o que quer que aconteça**, em três
decisões (como no mundo de Mushoku Tensei):

- **Forma:** a imagem do efeito ("uma lança de gelo que gira", "a chuva
  desaba só sobre o acampamento deles").
- **Potência:** o tamanho, ou quanta mana você põe ("ponho mil de mana
  nisso"). Mais mana deixa o mesmo feitiço maior; o Mestre diz quanto custa.
- **Velocidade:** quão rápido sai ou viaja.

O Mestre lê o tamanho do efeito na escada de ranks e o engine acha o resto:
o rank do feitiço, a sobrecarga e o custo. Se o efeito passa do que seu
tanque paga, ele diz.

Por padrão, quem conjura **encanta em voz alta**: anuncia o feitiço, leva
uma rodada e pode ser interrompido, mas quem já conjura aquilo em silêncio
ganha força com o canto. **Conjurar em silêncio é pedido seu** ("em
silêncio"). Misturar dois elementos (água e vento viram tempestade
elétrica) pede rank Avançado nos dois e um teste; se falhar, o feitiço não
sai e metade da mana se perde.

## Comandos de mesa

| Comando | O que faz |
|---|---|
| `/ficha` | sua ficha (atributos, ranks, PV, mana, dinheiro, condições) |
| `/inventario` | itens carregados e equipados |
| `/relacoes` | vínculos com NPCs |
| `/quests` | quests abertas e aceitas |
| `/fios` | o que está em movimento no mundo e, nos mistérios, o quadro: a pergunta, o que já se achou e o que falta perguntar |
| `/diario` | resumo do que aconteceu (memória da campanha) |
| `/skip <período> foco <atividade>` | pular tempo (ex.: `/skip 3 meses foco treino de Terra`) |
| `/externa <quem>` | jogar a cena íntima em outro agente com o mundo parado (`session external`); ao voltar, "continuar" fecha a cena e o Mestre daqui revisa o que mudou |
| `/rolar <expr>` | rolagem livre (ex.: `/rolar 2d6`) |
| `/salvar` | confere a integridade (o jogo já grava a cada turno) |
| `/sair` | encerra a sessão com resumo; a próxima retoma daqui |
| `/fechar` · `/retomar` | fechar a conversa deixando o cursor pronto · continuar de onde parou (jogo ou desenvolvimento) |
| `/ooc <texto>` | fala fora do personagem |
| `/retcon <o quê>` | pedir correção de algo já acontecido (só com sua aprovação, como evento novo) |

Comandos em linguagem natural também valem ("mostra minha ficha"). **A barra
é opcional.** Agente que reserva a barra para os próprios comandos (o
Claude Code recusa `/ooc` porque não é skill) recebe o comando sem ela:
`ficha`, `skip 3 dias foco treino`, `OOC: …`. Só `/fechar` e `/retomar`
são skills e levam a barra.

## O que esperar do mundo

- **O mundo não espera você:** NPCs têm objetivos, facções têm relógios,
  rumores viajam. Ignorar algo tem consequência natural, nunca punição.
- **Justiça Absoluta:** a dificuldade vem do mundo, não do seu poder. Um
  lobo é um lobo; um preço é o preço da região.
- **Consequências permanentes:** o que acontece fica registrado; mortos não
  voltam (salvo magia lendária).
- **Os NPCs só sabem o que viram, ouviram ou já sabiam.** Segredo bem
  guardado continua segredo.
- **Cânone como base, história sua:** o mundo segue Mushoku Tensei, mas a
  sua campanha pode divergir dele.

## Limites de conteúdo

Tom adulto, com peso e humor. Cenas íntimas entre adultos (18+) rodam em turnos,
com você conduzindo, e têm um corte só: no limiar do ato, retomando no depois. Qualquer conteúdo romântico ou sexual envolvendo menores, ou
personagens de corpo infantil, é impossível — sem exceção. Na sessão zero você escolhe a exposição a temas pesados
(escravidão, violência, tragédia).
