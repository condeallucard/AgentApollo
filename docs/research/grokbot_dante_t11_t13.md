# Achados do Grok Bot, `dante_silverhawk` T000011–T000013 (2026-10-18)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`19c3f99`), 10 itens. Decisões do autor pelo pop-up de
2026-10-18. Registro de cada um em `dev/achados_feitos.md`.

## CD social × faixa (fica como está)

O Grok mediu: Persuasão do Dante (CAR 24 efetivo, faixa "sobre-humano") contra Edric (CAR 14, `elite_mortal`): CD 16 =
10 + 2 + 4, mas a faixa da tarefa sai do CAR 14 ("profissional treinado"), e duas faixas acima é sem dado (SM §6,
`attributes.json#task_bands`). Antes da regra de 2026-10-18 a natureza "elite" era faixa 2 e rolava. Conferido no
registro do T000012 (`faixa: CAR 24 … vs tarefa 'profissional treinado' → 2 faixas acima`).

Pesquisado:
- PF2e: a CD de quem resiste é 10 + modificador, e a proficiência entra nele (treinado = nível + 2 … lendário = nível + 8)
  ([Roll20, Skill Checks and DCs](https://roll20.net/compendium/pf2/Rules:Skill%20Checks%20and%20DCs)). Não há sucesso
  sem dado; o talento Assurance dá 10 + proficiência, sem o atributo
  ([Roll20, Assurance](https://roll20.net/compendium/pf2/Feats:Assurance)).
- D&D 3.5/PF1: "pegar 10" fora de pressão, o resultado é 10 + bônus sem rolar
  ([SRD: Using Skills](https://dnd-wiki.org/wiki/SRD:Using_Skills)).
- Cypher: o treino facilita um passo; dificuldade reduzida a 0 é sucesso sem rolar
  ([Cypher SRD](https://cypher-srd.statichost.eu/01-how-to-play)).

Opções levadas ao autor: (a) a faixa conta o treino (a maior entre a do atributo e a do ofício/rank, pela mesma escala
+2…+10); (b) pegar 10 no social contra ficha; (c) fica. **Decisão: fica.** "Ele tem 24 de Carisma e deve ser tratado
assim"; "é efeito colateral; não tem problema o personagem ficar acima, ele é overpower por um motivo". O ofício segue
pesando na CD quando há dado (inquisidor com CAR 18+, por exemplo).

## Fala longa do jogador em batidas (regra geral)

Pedido do jogador da mesa do Grok (DNA da campanha, T000013), levado à `policies/narration.md` §1 com o OK do autor: a
fala longa do PC sai nas partes e palavras do jogador, com a reação de quem ouve entre elas e nenhuma fala nova do PC (o
que ele não diz vira silêncio). É a técnica de "batidas" de diálogo e protege a agência (§1). Paga com dois cortes de
texto repetido: "o que não se faz é narrar de novo…" (§2, já dito em "Proibido recapitular") e "o que mede o excesso é
a densidade" (§3, é o título do §2). Regras: 178 976 de 179 000 bytes.

## Cabeçalho

O 🧭 mostra o fim do turno: é onde e quando o PC decide, e foi o pedido do autor na mesa do Klein (T000062, memória
"Cabeçalho do turno"). A política agora diz isso, diz que todo turno abre com ele, e que o `narration_dna` da mesa muda
formato e repetição (a mesa do Grok repete só quando o lugar ou o período mudam, e isso vale). O 📅 entra quando o PC tem
agendado com `agenda: true`.

## Engine

- `TURN_LARGE`: o `player_input` (≈ 900 caracteres no T000012) não conta; o aviso diz que a fala mora lá e o evento a
  resume.
- `calendar.span_days`: o rumor antigo do Grok contou 4 anos como 1460 dias num ano de 360. `--since` e o dia do
  `schedule` aceitam semanas, estações e anos (`"-4 anos"`, `"+2 estações"`); a sugestão do Grok (o dia no feito de
  antes) ficou de fora: o `happened` é a data narrada, e o tempo atrás resolve o mesmo sem campo novo.
- `memory.amend: []` no turno novo (o `--append` do README dava `BAD_OP`).
- `op remove` sem `match` num campo de objeto tira a chave (o Grok trocou o traço inteiro para tirar `locked`).
