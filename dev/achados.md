# Achados de engenharia — abertos

> Caixa de entrada para defeitos e ideias encontrados **durante o jogo**.
> Anotar aqui não é editar regra (isso só em modo de desenvolvimento): é
> não deixar o achado morrer com a conversa (lição L-17 do narutorpg).
> Formato: data · campanha/turno · o que aconteceu · o que se esperava ·
> arquivo suspeito. Todo achado leva a etiqueta de quem o resolve (decisão do
> autor, 2026-10-31): **[DEV]** (engine, regra, teste: o Dev) ou **[Design]**
> (condução e narração do Mestre: o Designer responde).
>
> **Aqui só ficam achados abertos.** Achado novo entra no **fim** da lista.
> O Dev, ao resolver um, tira daqui e põe no topo de `dev/achados_feitos.md`
> com o commit; o jogo nunca escreve lá.

## Abertos

> **Piloto j3, parcial (T01–T12 de 30).** Atritos de gravidade 2 do jogador cego, agrupados. Fonte e
> evidência: `dev/playtest/rodada3/atritos.jsonl` e `relatorio.md`. **Sem trava desde 2026-11-02** (decisão do
> autor, `programa.md` §9): corrige-se já, com a auditoria conjunta do Dev e do Designer (`dev/recado-designer-1.md`).
> O motor de instituição (levas 66 e 68) e o turno meta da cópia (`T000016`) estão em `dev/achados_feitos.md`.


### 2026-11-08 · dante_silbern T000225 (auditoria pedida pelo jogador) · [DEV] O vínculo não anda no turno: só a revisão do /salvar lembra

- **Aconteceu:** na S0004 (52 turnos, aberta, sem /salvar) nenhum vínculo NPC→PC mudou. Frida ficou em 1
  (afinidade) depois do juramento de lealdade da vida inteira e da gota do sangue (M0008, dia 19), do banho e
  do beijo de gratidão (T000218–T000221); Rolf 1 em 29 cenas da sessão, Hilda 1 em 23, Berta 1 depois de
  vender a casa e virar cozinheira. A última linha de `history` de todas é T000137/T000151 (fechamento da
  S0003). `last_scene` é `null` em todas as arestas. O `wants` de Frida ainda é o de antes do juramento.
  O jogador: "vínculos não estão aparecendo mais na prosa".
- **Causa medida:** o único gatilho é o `session review` (rpg-end-session, `/salvar`). O `turn new` e o
  `apply` não dizem nada do vínculo dos presentes; sessão longa sem `/salvar` nunca revisa (o ⏳ do recap
  manda rodar `session review`, mas só no recap). O Mestre esquece sem que nada recuse.
- **Esperado (garantia no ponto de uso):** o `turn new` lista cada NPC presente com aresta ao PC, o nível e
  quantas cenas desde a última linha de `history` (🤝); acima de N cenas (`rules/social.json`, chave nova) o
  `apply` pede a decisão no turno: `inc` ±1 com `history`, ou um pedaço explícito "fica: <porquê>" gravado
  (recusa `BOND_STALE` sem um dos dois). O `apply` preenche `last_scene` de quem esteve na cena. Conferir o
  `wants` junto (o `NPC_WANTS_UNCHECKED` já existe para decisões, não para a aresta). Medir contra o SM §32
  e outros RPGs de vínculo antes de fixar N.
- **Arquivos:** `engine/turns.py` (🤝 no turn new), `engine/apply_sheet.py` (bond_step), `engine/memory.py`
  (session_review), `rules/social.json#bond_rules`.
- **Micro feito na mesa:** T000225 sobe Frida, Rolf e Berta 1→2 com `history`; Hilda fica para a revisão
  da sessão (fora de cena). T000226 completou trajetória e `profile.unique` dos três.
- **Agrava (medido no T000225):** o bloco 🫂 do `turn new` mostra stance, voz e memória de cada presente, mas
  **não o nível do vínculo com o PC** (só os laços "entre eles"). E o vínculo preso em 1 também escondia as
  exigências de NPC de vínculo: ao subir a 2, Frida, Rolf e Berta acusaram na hora `TRAJECTORY_MISSING` e
  `PERSON_INCOMPLETE`, que deviam estar valendo há semanas de jogo. Esperado: o 🫂 mostra `vínculo N (nome do
  nível) · desde T… · N cenas` na linha "com o PC".

### 2026-11-08 · dante_silbern T000225 · [Design] Mudança de vínculo não tem linha na prosa

- **Aconteceu:** 0 dos 224 turnos tem linha de vínculo; as 22 ops de relação do T000137 (revisão da S0003)
  foram invisíveis ao jogador. Nenhuma regra de narração diz como a subida aparece.
- **Esperado:** linha discreta no ponto da cena, como 🎲 e ⚙️ (proposta: `🤝 Frida: afinidade → confiança`),
  e o comportamento novo na prosa (nível 3+ = a intimidade existe nas cenas, `rules/social.json#bond_rules`).
  O `engine narration` mede (turno com op de vínculo sem a linha).
- **Arquivos:** `policies/narration.md`, `agents/narrator.md`, `rules/narration.json`, `engine/apply_narrative.py`.

### 2026-11-08 · dante_silbern T000225 · [DEV] Avisos do Mestre que só aparecem no `validate`

- **Aconteceu:** `UNUSED_TRAIT` (5 traços de Dante nunca importaram em cena: todo_poderoso,
  mestre_de_todas_as_artes, grimorio_da_alma, blut_arterie, coleta_mana_pura; SM XI-4) e `TRAJECTORY_MISSING`
  (Aden, Hans, Marta: "reescreva na próxima decisão dele") só saem no `validate`, que o Mestre roda ao
  retomar. No turno nada lembra: Aden decidiu várias vezes na S0004 e a trajetória segue texto solto.
  `narration --depth`: Rolf com 5 decisões seguidas sem mudar o que quer, também só na auditoria.
- **Esperado:** o pedaço `npc` de quem tem `TRAJECTORY_MISSING` avisa (ou recusa) no `turn add`/`apply`
  daquele NPC; o traço sem uso entra no 📏 do `turn new` quando a cena toca o domínio dele; a sequência
  parada aparece no 🫂 do `turn new`.
- **Arquivos:** `engine/validate.py`, `engine/apply_npc.py`, `engine/turns.py`.

### 2026-11-08 · dante_silbern T000222 · [Design] O menu pediu ao PC a decisão que era do NPC

- **Aconteceu:** a oferta de Udo era para Gerard (a ombreira do ombro dele); o menu pôs a decisão em Dante
  ("Aceitar a oferta de Udo…"). O jogador: "É uma coisa do Gerard, por que eu tenho que dar opinião?".
- **Esperado:** decisão pessoal do companheiro (o equipamento, o corpo, a vida dele) é do NPC
  (`rpg-npc-act`), mesmo quando o de fora pergunta ao chefe; o menu só oferece o que é do PC. Uma garantia
  possível: o menu com opção sobre o objeto ou o corpo de um NPC com `trajectory` própria avisa.
- **Arquivos:** `policies/narration.md` §6 (menu), `agents/npc.md`, `policies/npc_conduct.md`.
