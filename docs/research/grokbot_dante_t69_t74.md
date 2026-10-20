# Achado do Grok, dante_silverhawk T000069–T000074 (2026-10-19)

Origem: `origin/mestre-grokbot` `797d114` (`dev/achados_grokbot.md`). Decisão do autor pelo pop-up de 2026-10-19.

## Horas do tutor ao ensinar (T000069, T000074)

`progression.json#tutor` só dizia o que o aluno ganha (tempo normal, vantagem no feito, técnicas da escola), e a
`#training_clock.hours_rule` conta "20 h de prática focada em cena". Nada dizia se quem ensina soma horas na própria
arte. O jogador pediu que ensinar dê ao menos tempo de treino a Dante; o Grok contou inteiro o ensino em que Dante
fazia a própria forma ao lado (T069 +0,75 h; T074 +1,5 h).

- **Decisão:** a aula soma nas horas da arte de quem ensina: taxa 1 enquanto ele faz a própria forma ao lado ou luta
  com o aluno, 0,5 enquanto só olha e corrige; reason `ensino:<aluno>`. As horas do aluno contam inteiras.
  `progression.json#tutor.teaching_hours` (`rate_practice`, `rate_correcting`), com ponteiro na `hours_rule`, onde o GM
  olha ao somar horas; o `gm/state_changes.md` item 8 já aponta o `#tutor`.
- **Sem checagem:** o engine não sabe se o tutor praticou ou só corrigiu; o reason deixa a escolha auditável.
- **Os turnos do Grok** ficam como estão: no T069 Dante luta com o aluno (desvia e toca o pulso de Hugo) e no T074
  faz a própria forma ao lado; os dois são taxa 1.

Fontes: no Ars Magica, a estação de quem ensina dá "exposição" e não prática, a menos que ele treine também
([fórum da Atlas Games, "Gaining XP when teaching"](https://forum.atlas-games.com/t/gaining-xp-when-teaching/172514));
a exposição vale cerca de metade da prática. Aprender ensinando tem efeito medido (Koh, Lee e Lim, 2018, *Applied
Cognitive Psychology*: o ganho vem de recuperar o conteúdo ao explicar), com o mecanismo ainda em debate
([Educational Psychology Review, 2025](https://link.springer.com/article/10.1007/s10648-025-10097-1);
[NUS, laboratório de Lim](https://fass.nus.edu.sg/psy/people/lim-wee-hun-stephen)). O SM §36 e o Naruto RPG do autor
(PROGRESSAO 34-2: "o professor não altera a taxa de progressão" do aluno) não falam do ganho de quem ensina.
