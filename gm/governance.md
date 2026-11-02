# Nobreza, casas e governo — como mestrar

> Fonte: SM §29, §30, §30-C, §38 (arco-mestre). Ficha de domínio,
> estação, ministros e PIB: `gm/domain.md`.

## Ascensão social (SM §29)

Escada (padrão Asura): plebeu → cidadão próspero → **cavaleiro** (a porta
plebeia) → baronete/barão → visconde → conde → marquês → duque → rei.
Caminhos: feito a serviço da coroa · casamento (famílias PROPÕEM ao PC
valioso) · serviço de corte · compra disfarçada (cara, malvista) ·
conquista/fundação na periferia. O título dá terra, corte, imunidades,
casamentos e ACESSO — e obrigações (impostos, leva militar, política).
Corte é masmorra social: testes de CAR/INT; erro de etiqueta em Asura custa
mais que erro de espada.

**Toda casa, família ou organização criada em jogo nasce com soberania**
(o engine exige `sovereignty` na facção): `vassala` (de quem — `of`),
`mercante_sem_titulo`, `soberana` (com `justification`: por que ninguém a
anexou) ou `subordinada` (opera dentro de outro poder — guilda local,
bando, ordem — `of`). **Toda regra de mesa** registrada carrega escopo
(`world/table_rules.json`: `mundo`, `reino:<id>` ou `dominio:<id>`).

## Mapa político e disciplina (SM §30)

O mapa (`world/political_map.json`) nasce em camadas no `creation.world`:
os vizinhos do PC e, do cânone, um poder de `reino` e um de `mundo`
(`rules/domain.json#political_discipline`); na política, 4–8. Cada poder:
nome, `scale`, capital, população (§24-A), `relation_to_pc`, `agenda` (o
que quer), `face` (rosto com nome), `wound` (por que quer), `clock` (ou o da
facção; anda no tick; `on_complete`: se ninguém impedir) e, para governo,
`throne_axes`.
O mapa é FIXO: reino não muda de tamanho nem surge do nada. **Nenhuma
retaliação de reino/facção fora do mapa** (`POLITICAL_DISCIPLINE`). Ameaça
nova entra no mapa primeiro, nomeada e com motivo.

## Cargos e mandatos

Quando um órgão (conselho, guilda, coroa, casa) cria um cargo, uma
investigação ou uma delegação, o fato diz o que ele **pode ver, pedir ou
ordenar, de quem, e com a ordem de quem** ("a investigação abre qualquer
livro e quarto da Casa sem pedir licença"). O que o fato não limita **não
está limitado**: o GM não inventa limite que o estado não tem. Um NPC pode
contestar o escopo (papel NPC), mas a contestação é fala dele, nunca regra
do mundo; mudar o escopo pede o mesmo órgão, em cena.

## Governo vivo (SM §30-C)

- **Órgãos com rosto:** ministérios, guarda com comandantes nomeados,
  **guilda local** com aventureiros recorrentes, corte com cotidiano, o povo.
- **Sentimento popular** por região (0–100): aprovação (o governo é bom?) e
  devoção (amam o governante?). Atualize a cada decisão pública e estação
  e **narre o nível na rua** sem o jogador pedir.
- **Presença pública (regra dura):** toda cena do PC em espaço público do
  próprio domínio mostra a reação do povo, proporcional à devoção; beleza
  ou CAR 20+ é notada SEMPRE, em qualquer terra.
- **Ritos do poder:** audiências (1 memorável por estação), cerimônias
  (palco e alvo de conspiração), petições e delegações.
- **Atração populacional:** rumor em dias-semanas, migrantes em semanas,
  onda em meses; capacidade de absorção escala junto ou vira crise; reino
  que perde gente reage.

## Arco-mestre (SM §38): o Canto → a Casa → o Território → o Reino → o que o jogador perseguir

O GM sabe em que escala está e PLANTA a seguinte desde cedo; cada escala
contém as anteriores vivas; o jogador dita o ritmo. O inimigo final de uma
campanha ascensional não ataca o poder do PC: ataca o que ele construiu.
