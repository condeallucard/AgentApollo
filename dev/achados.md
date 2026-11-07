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

- **[Design] 2026-11-07 · dante_silbern T000178 · fundar território soberano não é "marco".** O jogador
  vê a cessão do Vale (primeiro chão do Lichtreich) como marco grande da campanha. `rules/progression.json#milestones`
  só conhece marco de poder (técnica, Santo, Rei+…); o arco político/de fundação não tem degrau, nem
  efeito previsto (crônica, gatilho do patrono, eco). Pergunta ao Designer: há um marco de arco
  (fundação, coroação, tratado) com consequência própria, ou fica só como memória persistente?
- **[Design] 2026-11-07 · dante_silbern (T000176 e cenas íntimas anteriores) · descrição de corpo
  pobre e robótica.** O jogador aponta que, quando a NPC tem o corpo da preferência de Dante, o Mestre
  repete "seios extremamente grandes" (a palavra da ficha) e para ali: falta cabelo (tom, textura,
  comprimento, como está preso), pele (tom, sardas, pintas, cicatrizes), rosto (forma, sobrancelha,
  boca), mãos, marcas únicas e o que muda com o movimento. Teste dele: jogar a descrição numa IA de
  imagem e ela não consegue recriar a pessoa. Esperado: retrato que sirva de referência visual, com o
  traço da ficha traduzido em forma concreta e pelo menos dois detalhes únicos por pessoa; e fichas
  (`profile.appearance`/`build`) com esses detalhes, para não depender da memória do Mestre.
  Suspeitos: `policies/narration.md` (retrato), o bloco de corpo da ficha, `rules/social.json#pc_desire`.
