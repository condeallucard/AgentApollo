# Leva 71: simulação do recado nº 19 numa cópia da dante

> Roteiro: `simular.py <worktree> <cópia de campaigns/dante_silbern>` (a mesa do autor não é tocada; as NPCs `npc_sim_*` são de teste, copiadas da ficha da Vera). A primeira rodada achou o furo da ficha criada num turno e vista noutro sem `agent_state` (a Irma passava sem a raça no passo 4); corrigido e coberto em `tests/test_races.py`.

```
== 1. o OOC: Vera mestiça; a casa e o quarto adult_venue
   → True
== 2. NPC nova no salão, sem raça e sem filtro (o local filtra 'adulta')
   🎲 npc_sim_lena: raça pela demografia de loc_continente_central (adulta), 1d967 → 162: race_humano; a prosa diz a raça (humano, humana, humanos, humanas)
   💗 npc_sim_lena: o corpo do gosto do PC, d100 94 contra 30% (improvavel) → NÃO (excepcional): longe do gosto
   → True
== 3. NPC nova no salão com o filtro nao_humana
   🎲 npc_sim_irma: raça pela demografia de loc_continente_central (adulta+nao_humana), 1d267 → 233: race_meio_daemon; a prosa diz a raça (meio-daemon, meio-daemons)
   💗 npc_sim_irma: o corpo do gosto do PC, d100 6 contra 50% (incerto) → SIM (excepcional): extraordinário: o gosto no extremo, mesmo para a raça dela, o corpo que a rua inteira nota vestida; na humana, a rara entre as humanas. a ficha tem o gosto do jogador (profile.desire.taste), no grau da faixa: o 
   → True
== 4. Irma apresentada sem a raça na prosa
   → lote recusado: [RACE_NOT_NARRATED] npc_sim_irma (Irma) aparece pela primeira vez e a prosa não diz a raça: diga-a na narrative (meio-daemon, meio-daemons); a linha 💗 é mecânica, não cena (rules/races.json#races.race_meio_daemon.aliases)
== 5. Irma apresentada com 'meio-daemons'
   → True
== 6. halfling à mão no quarto
   → lote recusado: [CHILDLIKE_IN_ADULT_VENUE] linha 3 (op create npc_sim_pip --from sim71_npc_sim_pip.json): npc_sim_pip: raça race_halfling tem aparência infantil (policies/content.md), e loc_quarto_casa_ars é casa de adultos (adult_venue nele ou num pai): ficha de aparência infantil ou de corpo não adulto não entra lá, de categoria nenhuma (p
== 7. ficha nova com o rótulo político
   → lote recusado: [RACE_NOT_CONCRETE] linha 3 (op create npc_sim_rota --from sim71_npc_sim_rota.json): npc_sim_rota: profile.race 'race_povos_demonio' é rótulo político das dezenas de povos chamados "demônio" (SM §43), não um povo: escolha o povo (race_meio_daemon, race_daemon, race_migurd, race_superd, ou race_mestico de sangue demônio
```
