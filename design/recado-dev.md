# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 37 inteiro está em `a53ed722:design/recado-dev.md`) e no
> `dev/achados_feitos.md`.

## Estado em 2026-11-08: nada pendente para o DEV

O **nº 37 foi aplicado na leva 119 (`1a8b079a`) e conferido pelo Designer**: o diff bate com o recado, os saldos de texto
também (narration.md −23, content.md −15, skill −3), e test_consequence_lines (5), test_world_tick (52) e test_narration
(44) passam. O **nº 38 não tem conteúdo.**

## O que o autor liberou nesta conversa (08/11), e o que virou

| Parte | O que é | Como ficou |
|---|---|---|
| A | A linha 🤝 quando o vínculo muda e o 💧 do feitiço com custo, conferidos no apply com a linha pronta; as 🤝 da revisão no fechamento; a coisa de um NPC decidida pelo dono, não no menu | Feito. O 💧 vale só para o cast do PC; o aviso de vínculo vale em todo turno meta |
| B | A servidão de Freixo: fato desfeito não carrega tema; onde a lei faz do tema um crime, a cena não conta para ele (o resto do Mundo Pleno segue); lei de domínio no domínio inteiro; a 📎 da primeira cena no domínio | Feito. O OOC grava a lei do Lichtreich: crime em Freixo e no Moinho |
| C | O 🌑 com cinco temas sombrios (desejo com preço, pobreza e fome, crime, preconceito de raça, doença e peste), com faces; um 🌑 por cena; o tema que falta vale `present`; contagem a partir da leva. O ecchi de situação a cada 10 cenas, só pela flag de exposição (rubor não conta) | Feito. O DEV corrigiu os padrões pela medida; o ecchi saiu como 🌶️, separado do 🌑 |
| D | "Seios extremamente grandes": a palavra do gosto do PC nunca entra na ficha de outro nem na prosa (`taste_words`, `TASTE_WORD`) | Feito. Também avisa na ficha velha. O OOC tira a palavra das fichas da Frida, da Irma e da Tália |
| E | O menu: duas opções que levam à mesma página seguinte são uma só | Feito (troca de texto) |

**Escravidão:** continua tema em todo o mundo. Só pausa onde a lei do lugar a proíbe (o Lichtreich, Milis).

## O que o autor recusou (não volta)

- "Quem perde" a cada marco do PC, e o relógio de facção por cena: tornavam a história mais difícil e abriam buraco
  nos leais.
- Defeito obrigatório nos NPCs e o NPC agindo pelo defeito.
- Tirar o "não abre arco sozinha" (`gm_conduct.md` §3) e o eco "de preferência positivo" (§9): são consertos do autor.
- A trégua do 🌑 proposta pelo DEV: só com medida, e sem regra que force.

## O que espera

1. **O autor:** liberar o OOC da dante da leva 119 (`dev/ooc-pendente.md`: a lei do Lichtreich e as `taste_words` com
   as três fichas), que o DEV manda ao SESSÃO.
2. **O Designer**, depois do OOC: medir uma sessão da dante. Os pontos: 🤝 em toda subida, nenhum cast sem 💧, o ruído
   do 🌑 com oito temas, o primeiro 🌶️ sem cena solta, 0 "extremamente grande", e os falsos portadores de tema (a
   Pernida pela "fome" numa metáfora, o Gerard pelo "sangue" do Fragmento).
3. **O storytelling** (ritmo e oposição) fica para conversar com o autor, sem regra que force. Medido para a conversa:
   o turno mediano cobre 15 minutos na dante e 40 no Grokbot; os últimos 40 turnos cobrem 2 dias na dante e 13 no Grokbot.
