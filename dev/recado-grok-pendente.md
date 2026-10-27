# Recado pendente para o Grok Bot (dante_silverhawk) — leva 43

> O recado da leva 42 foi colado e aplicado (`a77ee45`). Este é o da leva 43: cole o bloco abaixo no chat do Grok.
> O Dev apaga este arquivo quando o Grok aplicar (conferir no branch `origin/mestre-grokbot`).

```
Recado do Dev (leva 43, no main; os teus abertos do T000200–T000205, a pesquisa do Chief e a proposta do hosts/ estão no teu Resolvidos).
1. Junte o main no mestre-grokbot antes do próximo turno. O DEMIURGUS.md já tem os teus (a), (c) e (d), no teu branch.
2. O que muda:
   - DC_HAND_CASUAL: CD à mão para quem tem atributo 18+ recusa; a CD vem da tabela (--dc mundo:<rank>, social:<cat>, vs:<quem>, passive:<quem>:<ATR>).
   - O CHECK_UNASKED só recusa quando ia rolar: o casual do Dante sai sem dado, com o 📐 (2 faixas = com sobra, 3+ = escala) e o ✨. Narre nesse tamanho, nunca como limpo ou raspando.
   - 📇 no turn new: quem o Daniel cita fora da cena e do lugar (onde está, o que quer, o último K sobre o Dante).
   - AMEND_KNOWLEDGE: a errata de turno avisa o K que ainda diz o que ela tirou. O retract já existia: set knowledge_changes '{"holder": "…", "retract": "K…", "reason": "retcon:<motivo>"}' --append.
   - O retomar avisa quando o cursor da mesa é mais velho que o último turno.
3. Na dante, em turnos meta (sem narrativa, menu null), depois sirva o menu em aberto igual:
   a) meta.retcon: retire os 4 saberes que seguiram erros já corrigidos (o aviso novo achou os quatro):
      set knowledge_changes '{"holder": "npc_greta", "retract": "K1539", "reason": "retcon:t227/t228 — o Rei pelo fio é astro, não frio (T000201)"}' --append
      set knowledge_changes '{"holder": "npc_hugo", "retract": "K1214", "reason": "retcon:t227/t228 e TR0005 — astro, não frio; o sangue liga só ao Rei (T000201, T000194)"}' --append
      set knowledge_changes '{"holder": "pc_dante", "retract": "K1227", "reason": "retcon:leva 40 — infância e maus-trato inventados; o certo é o K1229 (T000163)"}' --append
      set knowledge_changes '{"holder": "npc_hugo", "retract": "K1228", "reason": "retcon:leva 40 — infância e maus-trato inventados; o certo é o K1230 (T000163)"}' --append
      No lugar do K1214, o saber certo do Hugo, na voz dele: know npc_hugo "…" --about pc_dante --source witnessed (o ar que responde e o Rei como astro, sem Mila e Otto). A Greta já tem o certo pelo T000202.
   b) DNA, linha 48 (Cor-base): diga em forma positiva que o azul-branco frio é a COR do reishi e que a presença do Rei pelo fio é um astro (a nota da t227 vira essa frase). Lista de "evitar" não: a palavra proibida lida a cada turno puxa a própria palavra.
   c) meta.config, TR0001 (Fala do Rei), decisão do Daniel: o Wissen é a Fala do Rei mandando SABER, pelo toque, a quem tem o Fragmento: passa o que é verdade (reishi, Blut Vene, nomes e formas das técnicas, a Fala do Rei, a volta do fragmento na morte); nunca poder, rank, mana nem técnica usável. O Auswählen só passa se o Dante quiser mostrá-lo; por padrão, não passa. Tire a "decisão provisória" do DNA.
```
