# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 38 inteiro está em `e2628cae:design/recado-dev.md`, o nº 37 em
> `a53ed722:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Estado em 2026-11-08: nada pendente para o DEV

O **nº 38 foi aplicado na leva 120 (`1bd4ea25`) e conferido pelo Designer**: o diff bate com as Partes A–D, as seis
trocas de texto entraram como estavam, e test_temperament_traits (10), test_narration (44) e test_consequence_lines (6)
passam. O **nº 39 não tem conteúdo.**

## O nº 38, em uma linha por parte

| Parte | O que é | Como ficou |
|---|---|---|
| A | A palavra do gosto volta; a prosa pega a repetição | `TASTE_WORD` sai. `TASTE_WORD_BARE` recusa o rótulo sem comparação na ficha nova ou tocada; `TASTE_WORD_REPEAT` recusa o rótulo duas vezes para a mesma pessoa no turno ou nas últimas 3 aparições dela |
| B | As quatro perguntas, não a descrição evitativa | `profile.chest {shape, size, areolae, nipples}` ao lado do `body`; o tamanho e as aréolas exigem comparação |
| C | O traço único por famílias, sem virar a nova sarda | `portrait.trait_families` (12 famílias); a recusa sugere as 2 menos usadas, sem exemplo literal; marcas da mesma família recusadas; `PORTRAIT_COMMON` avisa a imagem em mais de 1/4 das fichas; nenhuma marca na pele é obrigatória |
| D | O temperamento e a guarda de cada NPC | `social.json#npc_temperament` pelo dado: 7 temperamentos, guarda 64/12/12/12, três pares proibidos, a guarda abre com o vínculo no 🫂 |

**Divergências do DEV, todas aceitas pelo Designer:**
- a janela de 3 aparições também pega o T176 (a Frida, 3 aparições depois do T171): é "não toda hora";
- o rótulo na ficha precisa de comparação, não só de forma: é a primeira das quatro perguntas;
- as aréolas também exigem comparação (o "largas e redondas" saía em 4 de 5 fichas);
- o `PORTRAIT_COMMON` por ficha avisa só quando **todas** as marcas saem de famílias acima de 1/4 ("qualquer marca"
  avisaria 18 de 19), e a mesa conta a partir de 8 fichas;
- o traço da ficha do gosto não tem código próprio: sai do `chest` e das marcas de famílias diferentes;
- a ficha antiga, ou criada sem o `turn add`, rola na primeira cena com o PC; o turno meta não cobra a linha da guarda;
  "já teve cena íntima" é estar em `content_participants` (dante: Frida, Hilda, Elsa; klein: Bettina, Ithriel, Nayra).

## O que espera

1. **O autor:** liberar o OOC da leva 120 (`dev/ooc-pendente.md`, dante e klein), que o DEV manda à mesa.
2. **O Designer**, depois do OOC: medir uma sessão da dante. A proporção do dado nas NPCs novas; as famílias das fichas
   novas; o rótulo no máximo uma vez a cada 3 aparições; e se a comparação vira molde (o mesmo objeto de comparação em
   várias fichas: se repetir, ele entra nas `images`).
3. **Duas miudezas do contador de imagens** (`engine/portrait.py#table_counts`), para a próxima leva que tocar o
   arquivo, só se a medida pedir: a imagem conta por trecho de palavra, então "canelas" conta como "anel" (1 caso na
   dante, a Elin); e "pele sem sinal" contaria como "sinal" (0 casos hoje, mas é a frase que a regra nova convida).
