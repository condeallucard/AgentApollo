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

- 2026-11-07 · `dante_silbern` (T000176–T000181; visto pelo Designer no recado nº 33) · **[DEV] NPC que age em corpo
  na cena e não está em `scene.present`** · A Frida, no palácio (T000176–T000180), afia a faca, fica de orelhas em pé, fecha
  as mãos no cinto e está nos eventos, mas nunca entrou no `present`. O que vale para quem está em cena não chega a ela: a
  linha do NPC com o `veste:` (leva 101), o 🫂 e o validate do retrato. **Medido** (dante, 145 turnos de cena aplicados):
  em 52 turnos, um NPC é ator ou testemunha de evento do local da cena, ou toma decisão sem iniciativa, e está fora do
  `present`. A Frida aparece em 16 deles, a Pernida em 13, o Gerard em 12, o Albrecht em 10 e o Rolf em 9. Parte é
  legítima: o Elo (a Frida e o Albrecht no T000181 falam por dentro) e a testemunha à distância. Pelo nome na prosa são
  204 casos, e só 5 têm o NPC em `mentions`; a prosa sozinha não separa corpo de citação sem detector de palavra, que o
  nº 31 recusou. **Proposta do Dev (barata e estrutural):** aviso no `apply` quando um NPC é actor de evento do local da
  cena, ou decide sem `initiative`, e não está em `present`; a testemunha fica fora (o Elo e a distância). Antes de entrar,
  medir de novo só com actor e decisão, para ver quanto do 52 sobra. Arquivo: `engine/apply_narrative.py` (ao lado do
  `_check_build`).
