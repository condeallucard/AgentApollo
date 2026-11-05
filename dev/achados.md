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

- [DEV] 2026-11-05 · j3 (cópia `rei_que_delega`, T09–T13, `T000012`–`T000017`) · **o 📅 narrado listava compromissos que o estado não tinha.** Os cabeçalhos do T09–T12 foram escritos à mão pelo GM: traziam a eleição das chaves "hoje à noite, quartel" (marcada pelo Kurt no `T000011`, nunca agendada) e a revisão do pedágio (`SCH0002`, sem `agenda`, embora seja promessa pública do rei). No T13 o cabeçalho saiu do 📅 do engine, e os dois sumiram diante do jogador. Na cópia, foi corrigido no `T000018` (`SCH0009` com `agenda`, `SCH0002` com `agenda`). Esperado: o 📅 da narração sai do estado; compromisso com hora dito em cena vira `schedule --agenda`. Suspeito: o apply não compara a linha 📅 da `narrative` com a agenda (`engine/turns.py#header_line`, `engine/apply_narrative.py`). Proposta, a medir antes nas três mesas: aviso quando um item do 📅 narrado não casa com nenhum agendado com `agenda`.
- [DEV] 2026-11-05 · j3 (`T000018`) · **o 🧭 do `turn add` ignora o agendado com `agenda` criado ou marcado no mesmo lote.** O `header_line` lê `agent_state/world.json` do disco, e o `SCH0009` (eleição de hoje à noite) e o `agenda` posto no `SCH0002` ficaram fora do cabeçalho que o GM copia. O GM que segue o 🧭 ao pé da letra perde o compromisso que acabou de criar. É a mesma família do `travel` para o destino criado no lote (leva 75). Esperado: o 🧭 conta os `schedule` e os `op` do lote. Suspeito: `engine/turns.py#header_line`. Medido: 1 caso (este).
