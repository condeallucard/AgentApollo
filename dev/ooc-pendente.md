OOC: o engine mudou em duas levas de Dev (32 e 33). Não é ação do Klein; leia, ajuste o jeito de conduzir e siga a cena de onde parou. Nada disso mexe no estado já aplicado.

**Leva 32 (pequena):**
- Bênção do patrono só com ele em `actors` do evento (senão `BLESSING_ACTOR`, recusa).
- Grupo sem ficha resiste por categoria: `check --dc vs:<categoria> --vs _group_<nome>`.
- Revelação de mistério achada pode citar fato do turno: `@f<n>` em `found`; quest fechada sem dado do PC aceita `resolved_by "dado:T…"` ou `"aliados"`.
- `train` mostra 🎲 e o nome; o registro de estado da cena não conta no `TURN_LARGE`.
- Técnica tirada de uma obra usa a mecânica da obra (`swordsmanship.json#technique_mechanics.from_a_work`); magia deixa rastro com prazo pelo rank (`magic.json#trace`).

**Leva 33 (o mundo anda e os NPCs querem coisas):**
1. **`turn new`** mostra mais:
   - 🫂: de cada NPC em cena, uma lembrança pela importância e uma recente; quando várias testemunhas lembram o mesmo fato, sai uma linha "lembram juntos" com o K de cada uma. **Decida pelo que ele lembra e cite em `--uses`**: se não citar, o apply avisa `NPC_MEMORY_IGNORED` com os K.
   - "⏳ sem prazo" no NPC que quer algo e não tem agendado: grave o próximo passo do plano com `turn add schedule … --actors <npc>`.
   - 🏠: quem vive ou trabalha no lugar e não está na cena, com o que quer. "Sem vida própria" = grave o que a pessoa quer (`agent_state`) antes de pô-la em cena. Lugar com gente, não fila.
2. **Estase:** depois do aviso `NPC_STATIC` (3 decisões sem mudar humor, intenção nem plano), a próxima decisão parada daquele NPC é **recusada** (`NPC_STATIC_UNEXPLAINED`), salvo `--keeps "<por que ele não muda>"`, que zera a conta. O firme continua firme, mas com motivo. Hoje nenhum NPC da klein está perto disso.
3. **Iniciativa fora de cena com lance:** a linha "Iniciativa vencida: X age fora de cena — lance: …" diz o que ele faz e o motivo, tirado do estado dele: avança o plano (o desfecho incerto é `check` com a ficha dele, e a falha é revés), mexe com alguém ligado, descobre um evento que não viu, procura o Klein (só quem tem vínculo), situação dramática ou nada visível. A decisão com `--initiative` de quem está fora de cena **cita o motivo** (`--motive G…|i1|plano|E…|fac_…|npc_…` ou `--uses K…`), senão `NPC_NO_MOTIVE` (recusa). Deixe o caminho para a notícia chegar ao Klein (testemunha além dele, alguém que fica sabendo, rumor ou agendado), senão `NPC_NO_VECTOR`. Nunca invente motivo: se não serve, o lance é "nada visível".
4. **Mundo fora de cena:** a cada 8 turnos de cena sem nenhum evento longe do Klein, o apply nomeia o NPC ausente esquecido e o lance dele. Grave um evento fora de cena sem o Klein, com o vetor. (O aviso antigo do mundo vivo não manda mais o NPC "procurar o PC".)
5. **Mundo limpo (🌑):** escravidão, violência e tragédia estão `present` no config. Quando um tema some por 20 cenas narradas, o apply aponta quem o carrega no estado (na klein, a escravidão é a Rua das Lanternas, com mulheres adultas sob selo de obediência). O tema entra pela vontade de quem o carrega (iniciativa, lance, decisão), **nunca por cena solta**. Em MT, a escravidão é rede de gente: mercador, escravista, casa que compra, serviçal por dívida em Asura (cânone `cult_escravidao`).
6. **Cena com desejo:** em turno `romance`, `intimidade` ou `sexual`, cada NPC participante grava o que quer do Klein (`--agent-state '{"intentions": ["…"]}'`: provocar, pedir, recuar), não só que escolheu; senão `DESIRE_SILENT`. O consentimento segue obrigatório. O beat `sexual` agora cobra o corpo como `nudez`: `profile.body` de quem se despe e a prosa a partir dele, concreta, como manda o content.md §1.1.
7. **Só serviço:** encontro pago fica só serviço (não sobe vínculo). A relação só continua se a NPC tiver vontade própria gravada sobre o Klein.
