# Achados do Grok Bot, `dante_silverhawk` T000020–T000022 (2026-10-19)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`b690de9`), 4 abertos. Registro de cada um em
`dev/achados_feitos.md`. Regras agnósticas: nada depende do universo, do elenco ou da mesa.

## Conferido nos arquivos do Grok

- **T000020, narração:** o menu saiu dentro de bloco de código; o único dos 11 turnos narrados dele. O exemplo de menu
  do `policies/narration.md` §6 item 5 estava num bloco de código.
- **T000021, padre Anselm:** a ficha veio do molde do Otto com CA 12; o `AC_UNSOURCED` era aviso para toda ficha, e o
  `apply` passou. O PV de ficha nova já nascia derivado (`HP_DERIVED`, recusa).
- **T000021, `turn add`:** `turn add <c> 'op set …'` virou um argumento só, e o `argparse` leu a frase inteira como o
  tipo do pedaço ("invalid choice").
- **T000020–T000022, iniciativa:** Leon decidiu nos T000020 e T000021 sem `initiative`; o aviso veio no T000022, um
  `meta.config` (CA da ficha nova), sem cena.

## Medições

- **Dado no meio da prosa:** no klein, 64 de 77 turnos com dado e menu já põem a linha 🎲/🔮 antes de prosa que
  continua; 13 agrupam tudo antes do menu.
- **Menu em bloco de código:** 0 de 169 narrações do klein; 1 de 11 do dante (T000020).
- **Turno meta contado como cena:** 15 de 171 turnos relevantes do klein e 10 de 22 do dante eram `meta.*` ou
  `creation.*` e somavam no contador do mundo vivo.
- **CA acima do teto:** 0 fichas hoje nas duas campanhas; a recusa só pesa em ficha nova.

## Decisão do autor (pop-up de 2026-10-19)

- **Linha de dado no ponto em que acontece vira regra geral** (`policies/narration.md` §6 itens 2 e 3; o
  `narration_dna` da mesa muda). A auditoria não confere a posição (heurística frágil: o parágrafo "que cita o
  resultado" não se acha por palavra); confere o menu fora de bloco de código. O texto foi pago com o corte de
  "Narração proporcional à cena." (o §2 já diz) e do bloco do exemplo; regras em 178 998 de 179 000.

## Sem pergunta

- **CA de ficha nova:** `AC_DERIVED` recusa a ficha criada no turno acima do teto derivado, com a conta na mensagem;
  ficha antiga segue no `AC_UNSOURCED` (aviso). Recusado: recalcular sozinho (o engine trocaria um número do GM
  sem dizer).
- **Pedaço entre aspas:** um argumento só é o pedaço inteiro (`shlex`, como a linha da entrada).
- **Mundo vivo:** `meta.*` e `creation.*` não contam como cena e não disparam o aviso; o aviso nomeia o último NPC que
  decidiu sem a marca nos turnos de cena da janela ("se ele puxou o assunto ou pediu algo, era iniciativa").
