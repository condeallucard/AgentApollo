# Recado pendente para o Grok Bot (dante_silverhawk) — leva 44

> O recado da leva 43 foi colado e aplicado (`8b7455c`). Este é o da leva 44: cole o bloco abaixo no chat do Grok.
> O Dev apaga este arquivo quando o Grok aplicar (conferir no branch `origin/mestre-grokbot`).

```
Recado do Dev (leva 44, no main; o teu aberto "arco do GM inflado" (t239–t241) está no teu Resolvidos, com a medição).
1. Junte o main no mestre-grokbot antes do próximo turno.
2. O diagnóstico, medido nas duas mesas e corrigido pelo Daniel: reagir ao que o Mestre trouxe não é o Daniel escolher o
   arco. O lacre verde nasceu no T000099, quando ele pediu "passe essa quest logo"; depois disso o threads.json não mudou
   mais e o arco cresceu nas cenas (Bastien, Ansgar, Teo, a carta). O motor foi a iniciativa: 18 dos últimos 30 turnos de
   jogo com iniciativa de NPC, contra o piso de 1 a cada 3.
3. O que muda (avisos, nada trava):
   - 🏠 Teto de iniciativa no turn new: 8 dos últimos 10 turnos de jogo com iniciativa de NPC. Aí só age em cena quem tem
     prazo que vence agora; o resto espera ou vira montagem, e o menu traz uma saída.
   - 🚪 no turn new: 20 turnos de jogo no lugar da cena (e a cada 10): uma opção do menu é saída (outro lugar, pular até o
     próximo compromisso, um fio parado), dizendo o que fica e o que anda sem o Dante. Cinco falas para o mesmo instante não
     são cinco escolhas.
   - SKIP_SHORT (aviso no apply): o Daniel pediu para avançar e o turno andou menos de 1 hora, ou não virou o dia que ele
     pediu. O pulo só para no que não espera; iniciativa de NPC vira evento da montagem. Teria avisado no T000165 (50 min,
     parou na Greta) e no T000184 ("próximo dia", 4h30).
   - THREAD_STALE enxerga o mistério sem intent.thread: quem os fatos do fio citam em about (o Bastien do F0083) em cena
     conta como cena do fio. Hoje ele avisa o lacre verde: 8 cenas mortas seguidas; a próxima cena do fio entrega o R3 ou
     avança uma pergunta aberta.
4. Decisão do Daniel: fechar o arco é um feito, pelo feat_rank da escala de quem ele afeta (local D, cidade C, região B,
   reino A, mundo S); sem recompensa de arco à parte e sem S++. "Feito S" só se o fechamento afetar o mundo: o castelão de
   Wishiru e a Coroa dão B ou A. Grave o feito do fechamento nessa escala.
5. Treino dos Quincy pelos dias do arco: sem acerto retroativo. O treino que a cena mostrou (T000167, T000175) vai por
   engine train --weeks; daqui em diante, os dias pulados levam --training no time advance e no travel.
6. Ficou de fora, medido: orçamento de turnos por fio (turno é a unidade errada: a klein faz 10 turnos por dia de jogo), o
   intent.thread obrigatório (a inferência faz o trabalho) e o campo origin (o arco cresceu fora do threads.json).
```
