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

- [Design] 2026-11-05 · dante_silbern, OOC do jogador após T000127 · **O aviso de checkpoint existe; o GM/Codex não seguiu o procedimento.** Registro solicitado expressamente pelo jogador para o Designer poder revisar e retirar depois. Não atribuir a falha à ausência de aviso: `engine/memory.py#checkpoint_line` implementa o aviso por `config.checkpoint_turns` (padrão 12), e `gm/save_and_resume.md` manda fazer `/salvar` no próximo menu fora de luta e sugerir chat novo em OOC. O GM não executou essa rotina antes da compactação do contexto, repetindo uma falha já apontada pelo jogador. O jogador relata perda de tempo, frustração e intenção de retirar o mecanismo para fazer checkpoints manualmente. Isso é falha de condução/cumprimento das instruções pelo GM, não falta de regra, aviso ou estrutura no projeto; não registrar como defeito inexistente do engine. O encerramento desta conversa deve deixar estado, resumo, cursor e commit salvos, sem avançar a luta e sem fechar a S0003 só pela troca de chat. Este registro OOC não altera regras nem remove o checkpoint por conta própria.

> **Piloto j3, parcial (T01–T12 de 30).** Atritos de gravidade 2 do jogador cego, agrupados. Fonte e
> evidência: `dev/playtest/rodada3/atritos.jsonl` e `relatorio.md`. **Sem trava desde 2026-11-02** (decisão do
> autor, `programa.md` §9): corrige-se já, com a auditoria conjunta do Dev e do Designer (`dev/recado-designer-1.md`).
> O motor de instituição (levas 66 e 68) e o turno meta da cópia (`T000016`) estão em `dev/achados_feitos.md`.

- [DEV] 2026-11-05 · j3 (cópia `rei_que_delega`, T09–T13, `T000012`–`T000017`) · **o 📅 narrado listava compromissos que o estado não tinha.** Os cabeçalhos do T09–T12 foram escritos à mão pelo GM: traziam a eleição das chaves "hoje à noite, quartel" (marcada pelo Kurt no `T000011`, nunca agendada) e a revisão do pedágio (`SCH0002`, sem `agenda`, embora seja promessa pública do rei). No T13 o cabeçalho saiu do 📅 do engine, e os dois sumiram diante do jogador. Na cópia, foi corrigido no `T000018` (`SCH0009` com `agenda`, `SCH0002` com `agenda`). Esperado: o 📅 da narração sai do estado; compromisso com hora dito em cena vira `schedule --agenda`. Suspeito: o apply não compara a linha 📅 da `narrative` com a agenda (`engine/turns.py#header_line`, `engine/apply_narrative.py`). Proposta, a medir antes nas três mesas: aviso quando um item do 📅 narrado não casa com nenhum agendado com `agenda`.
- [DEV] 2026-11-05 · j3 (`T000018`) · **o 🧭 do `turn add` ignora o agendado com `agenda` criado ou marcado no mesmo lote.** O `header_line` lê `agent_state/world.json` do disco, e o `SCH0009` (eleição de hoje à noite) e o `agenda` posto no `SCH0002` ficaram fora do cabeçalho que o GM copia. O GM que segue o 🧭 ao pé da letra perde o compromisso que acabou de criar. É a mesma família do `travel` para o destino criado no lote (leva 75). Esperado: o 🧭 conta os `schedule` e os `op` do lote. Suspeito: `engine/turns.py#header_line`. Medido: 1 caso (este).
- [DEV] 2026-11-05 · dante_silbern, T000127 · **`attack --apara` incluiu a defesa malsucedida entre as referências de dano.** Gerard acertou Rolf; r6 foi a aparada de Rolf (17), e somente r7/r8/r9 foram dano (17+53+30=100). O comando produziu `inc hp -100` com `reason: roll:r6+r7+r8+r9`, levando o próprio apply a recusar por 117. Correção de montagem antes de aplicar: `set state_changes[0].reason roll:r7+r8+r9`; nenhum dado rerrolado ou alterado. Esperado: registrar apenas os ids dos dados de dano, mesmo com reação rolada entre ataque e dano. Suspeito: `engine/combat.py`, coleta de ids após defesa ativa; reprodução: ataque com `--nonlethal --apara`, aparada falha e dano por folga. A campanha validou após a correção.
