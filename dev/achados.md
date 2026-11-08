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


### 2026-11-08 · dante_silbern T000225 · [Design] Mudança de vínculo não tem linha na prosa

- **Aconteceu:** 0 dos 224 turnos tem linha de vínculo; as 22 ops de relação do T000137 (revisão da S0003)
  foram invisíveis ao jogador. Nenhuma regra de narração diz como a subida aparece.
- **Esperado:** linha discreta no ponto da cena, como 🎲 e ⚙️ (proposta: `🤝 Frida: afinidade → confiança`),
  e o comportamento novo na prosa (nível 3+ = a intimidade existe nas cenas, `rules/social.json#bond_rules`).
  O `engine narration` mede (turno com op de vínculo sem a linha).
- **Arquivos:** `policies/narration.md`, `agents/narrator.md`, `rules/narration.json`, `engine/apply_narrative.py`.

### 2026-11-08 · dante_silbern T000222 · [Design] O menu pediu ao PC a decisão que era do NPC

- **Aconteceu:** a oferta de Udo era para Gerard (a ombreira do ombro dele); o menu pôs a decisão em Dante
  ("Aceitar a oferta de Udo…"). O jogador: "É uma coisa do Gerard, por que eu tenho que dar opinião?".
- **Esperado:** decisão pessoal do companheiro (o equipamento, o corpo, a vida dele) é do NPC
  (`rpg-npc-act`), mesmo quando o de fora pergunta ao chefe; o menu só oferece o que é do PC. Uma garantia
  possível: o menu com opção sobre o objeto ou o corpo de um NPC com `trajectory` própria avisa.
- **Arquivos:** `policies/narration.md` §6 (menu), `agents/npc.md`, `policies/npc_conduct.md`.
