# Achados do Grok, dante_silverhawk T000048–T000052 (2026-10-19)

Origem: `origin/mestre-grokbot` `c05799a` (`dev/achados_grokbot.md`). Medido no histórico real da `klein_caelwyn`
(T000001–T000206) e da `dante_silverhawk` (T000001–T000052, `git archive origin/mestre-grokbot`).

## 1. Fala do PC em batidas sem marca de quem fala (T000048, T000052)

"Ivo inclina a cabeça, educado, sem baixar a mão." seguido de "— Tem pessoas que têm manias originais." (fala do
Dante): o leitor dá a fala a quem agiu no parágrafo de antes. A regra da fala longa em batidas
(`policies/narration.md` §1) mandava pôr a reação entre as partes e não dizia como devolver a palavra.

- **Regra:** a parte que volta depois da reação leva quem fala (o nome ou um gesto do PC).
- **Auditoria:** `SPEAKER` em `engine narration` (`engine/narration.py#pc_speech`). Fala do PC = parágrafo de
  travessão com 70%+ das palavras no `player_input`; sem dono = o parágrafo anterior é prosa, a última frase abre
  com outro personagem nas 5 primeiras palavras e não há o nome do PC nem antes nem na atribuição.
- **Medida:** 10 de 88 falas do PC nas duas campanhas, todas no padrão (klein T017, T041, T086; dante T010, T019,
  T031, T033, T048 ×2, T052). A primeira versão, com o nome em qualquer lugar do parágrafo, pegava o sujeito oculto
  ("Virou o rosto vendado para Lorenz." é o próprio Klein) e a linha do cabeçalho 📅.
- **Fica de fora:** sujeito com pronome ("Ele não sabe ainda…", o segundo caso do T000052) passa; o nome na
  abertura da frase é a régua barata. Fica na auditoria do fim de sessão, não no `apply`: a narração aplicada é
  selada e a qualidade de narração já mora na linha 📏.

Fontes: a quebra de parágrafo marca troca de quem fala, e o gesto de outro no parágrafo próprio se lê como dele
([Writing Forums, "Formatting Dialogue"](https://www.writingforums.com/threads/formatting-dialogue.206205/);
[Codidact, Writing](https://writing.codidact.com/posts/36652)); a saída é o falante fazer algo que reabra a fala
([SFF Chronicles](https://www.sffchronicles.com/threads/561335/));
tags e beats ([EditorWorld](https://www.editorworld.com/article/dialogue-tags)).

## 2. `SUMMARY_MAY_LEAK` com falso positivo (T000051, T000052)

A dedução de Edric ("o castelão vai querer ver o terceiro com os próprios olhos") repetia o que Ivo disse diante da
mesa; a de Hugo ("minha mãe viu da janela"), o que Greta disse. Fala em voz alta é pública: o aviso só pode valer
quando o summary narra o pensamento de quem deduziu.

- **Medida:** dos 13 avisos das duas campanhas, os 5 vazamentos reais narram um ato mental ("Thomas **deduz**",
  "o **ligam** ao herdeiro", "Isolde **entende** sozinha", "Clara **faz contas**"); os 7 falsos só narram o que se
  viu ou disse. Tirar a fala relatada do summary (primeira tentativa) só derrubava 1.
- **Saída:** `rules/narration.json#summary_mind_verbs` (lista da língua do universo; sem ela, só a sobreposição de
  palavras). 13 → 6: ficam os 5 reais e o T023 da klein ("Hilda **finge** aceitar"), que também narra a cabeça de
  alguém. A mensagem cita o verbo.

## Orçamento

Texto novo pago cortando, no `agents/narrator.md`, o "Nunca resume em discurso indireto" (o "Faz" do mesmo arquivo
já diz) e a descrição do menu (aponta o `narration.md` §6.4). Regras: 178 948 de 179 000.
