# Leva 90: só o grupo tem saldo (simulação numa cópia da dante_silbern)

Saldos antes:

```
{
 "npc_aden": 0,
 "npc_albrecht_guilda": 0,
 "npc_aranha_labirinto": 0,
 "npc_barao_walter": 0,
 "npc_celine_lirio": 300,
 "npc_elsa_casa": 0,
 "npc_frida": 10000,
 "npc_gerard": 13633,
 "npc_hans": 0,
 "npc_helga_guilda": 0,
 "npc_hilda": 0,
 "npc_ilse_casa": 300,
 "npc_irma_lirio": 300,
 "npc_lina_candeeiro": 3,
 "npc_mara_casa": 500,
 "npc_marta": 300,
 "npc_mira_candeeiro": 0,
 "npc_nina_casa": 120,
 "npc_otto": 0,
 "npc_otto_curtidor": 0,
 "npc_pernida": 13633,
 "npc_rolf": 10000,
 "npc_sena_lirio": 300,
 "npc_silas_tecidos": 0,
 "npc_talia_lirio": 300,
 "npc_vera_casa": 200,
 "pc_dante": 113339
}
```

## M1. Turno meta: tirar money de 22 NPCs fora da bolsa

```
$ engine turn add dante_silbern
op remove npc_aden money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_albrecht_guilda money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_aranha_labirinto money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_barao_walter money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_celine_lirio money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_elsa_casa money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_hans money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_helga_guilda money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_hilda money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_ilse_casa money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_irma_lirio money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_lina_candeeiro money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_mara_casa money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_marta money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_mira_candeeiro money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_nina_casa money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_otto money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_otto_curtidor money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_sena_lirio money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_silas_tecidos money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_talia_lirio money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
op remove npc_vera_casa money --reason 'migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)' --by rules
set intent.summary 'Migração: só o grupo tem saldo; ficam npc_frida, npc_gerard, npc_pernida, npc_rolf'
---
✅ 23 pedaço(s) no T000155
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, anoitecer
```

## M2. apply

```
$ engine apply dante_silbern T000155
✅ T000155 aplicado → revisão 153
   arquivos: agent_state/world.json, entities/characters/npc_aden.json, entities/characters/npc_albrecht_guilda.json, entities/characters/npc_aranha_labirinto.json, entities/characters/npc_barao_walter.json, entities/characters/npc_celine_lirio.json, entities/characters/npc_elsa_casa.json, entities/characters/npc_hans.json, entities/characters/npc_helga_guilda.json, entities/characters/npc_hilda.json, entities/characters/npc_ilse_casa.json, entities/characters/npc_irma_lirio.json, entities/characters/npc_lina_candeeiro.json, entities/characters/npc_mara_casa.json, entities/characters/npc_marta.json, entities/characters/npc_mira_candeeiro.json, entities/characters/npc_nina_casa.json, entities/characters/npc_otto.json, entities/characters/npc_otto_curtidor.json, entities/characters/npc_sena_lirio.json, entities/characters/npc_silas_tecidos.json, entities/characters/npc_talia_lirio.json, entities/characters/npc_vera_casa.json, events/S0004.json, scene.json, turns/T000155.json, memory/episodic/S0004.md, campaign.json
```

## A1. O GM credita a Vera por hábito: recusado na hora

```
$ engine turn add dante_silbern
op inc pc_dante money.copper -100 --reason 'pagamento: npc_vera_casa, a hora (prices.json hora_casa_de_prazer)' --by rules
op inc npc_vera_casa money.copper 100 --reason 'a hora paga por Dante' --by rules
---
❌ lote recusado; nada gravado no T000156
❌ [NPC_NO_PURSE] linha 2 (op inc npc_vera_casa money.copper 100 --reason 'a hora paga por Dante' --by r…): state_changes[1]: npc_vera_casa não tem money (inc money.copper): fora da bolsa do PC: grave só o lado do PC; presente ou paga fora do preço de 300 ou mais é decisão dele no agent_state (economy.json#npc_money). Quem passa a dividir a bolsa entra com set money {"copper": N} e reason 'bolsa: <por quê>'
```

## A2. Só o lado do PC, com a reason que diz a quem foi

```
$ engine turn add dante_silbern
op inc pc_dante money.copper -100 --reason 'pagamento: npc_vera_casa, a hora (prices.json hora_casa_de_prazer)' --by rules
set intent.summary 'Dante paga a hora da Vera'
set time.advance_minutes 5
set narrative --from ra.txt
menu 'Puxá-la para perto' 'Perguntar como vão as coisas na casa' 'Pedir vinho antes' 'Sentar na beira da cama e só conversar' 'Perguntar pela Mara'
---
✅ 5 pedaço(s) no T000156
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, anoitecer
```

## A3. apply

```
$ engine apply dante_silbern T000156
✅ T000156 aplicado → revisão 154
   arquivos: agent_state/world.json, entities/characters/pc_dante.json, events/S0004.json, scene.json, turns/T000156.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   ▶ pendente: Mundo vivo: 3 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_pernida (T000154): se ele puxou o assunto ou pediu algo, era iniciativa
```

## B1. O presente: a Marta na cena e o lado do PC

```
$ engine turn add dante_silbern
op inc pc_dante money.copper -500 --reason 'presente: npc_marta, 500 cobres (economy.json#npc_money.gift)' --by rules
set scene.present pc_dante,npc_aden,npc_frida,npc_helga_guilda,npc_rolf,npc_gerard,npc_pernida,npc_marta
---
✅ 2 pedaço(s) no T000157
⏳ pendente (já estava no turno, ou o retrato da ficha que o dado acabou de rolar): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, anoitecer
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Marta (npc_marta, 40 anos) · afetuosa, satisfeita com o tempo em família · quer: Manter a casa em ordem e receber os três quando voltarem · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido há 3 dias: G1 Que o filho fique bem (moveu decisão: há 14 dias); G2 Manter a casa de pé (moveu decisão: há 3 dias); intenções da última decisão (há 3 dias)
      voz: Fala baixo e rápido, e o salão obedece; chama o filho pelo nome inteiro quando está brava
      lembra: K0009 Um cavaleiro enorme de capa branca e uma pessoa magra de luvas longas entram na taverna; o cavaleiro se ajoelha diante do filho do taverneir… · K0633 Dante pretende trazer Gerard e Pernida na próxima visita, sem data marcada. Se conquistar um feudo, deseja proteger seu povo e melhorar suas…
⚠️  [SCENE_MOVED] npc_marta estava na ficha em loc_taverna_hans_marta: o apply o põe em loc_guilda_ars, onde está a cena (se ele não está lá, tire-o de scene.present)
```

## B1b. A decisão da Marta, conferida com o que ela quer, vai ao agent_state

```
$ engine turn add dante_silbern
npc npc_marta 'Usa parte para o telhado da oficina do filho e guarda o resto para quando ele precisar' --motive G1 --checked --keeps 'o filho vem antes dela'
op append agent_state/npc_marta intentions 'Pagar o conserto do telhado da oficina do filho com o presente de Dante; guardar o resto' --reason 'presente de Dante (economy.json#npc_money.gift)' --by npc:npc_marta
event social 'Dante dá 500 cobres a Marta; ela separa o telhado da oficina do filho e guarda o resto' --importance 3 --actors pc_dante,npc_marta
set intent.summary 'Dante dá 500 cobres a Marta'
set time.advance_minutes 10
set narrative --from rb.txt
menu 'Dizer que é para ela, não para o filho' 'Aceitar o chá que ela oferece' 'Perguntar pelo filho' 'Despedir-se e voltar à guilda' 'Oferecer ajuda com o telhado'
---
✅ 7 pedaço(s) no T000157, somados ao que já estava (refazer: turn reset)
   @0 social «Dante dá 500 cobres a Marta;»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, anoitecer
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Marta (npc_marta, 40 anos) · afetuosa, satisfeita com o tempo em família · quer: Manter a casa em ordem e receber os três quando voltarem · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido há 3 dias: G1 Que o filho fique bem (moveu decisão: há 14 dias); G2 Manter a casa de pé (moveu decisão: há 3 dias); intenções da última decisão (há 3 dias)
      voz: Fala baixo e rápido, e o salão obedece; chama o filho pelo nome inteiro quando está brava
      lembra: K0009 Um cavaleiro enorme de capa branca e uma pessoa magra de luvas longas entram na taverna; o cavaleiro se ajoelha diante do filho do taverneir… · K0633 Dante pretende trazer Gerard e Pernida na próxima visita, sem data marcada. Se conquistar um feudo, deseja proteger seu povo e melhorar suas…
⚠️  [SCENE_MOVED] npc_marta estava na ficha em loc_taverna_hans_marta: o apply o põe em loc_guilda_ars, onde está a cena (se ele não está lá, tire-o de scene.present)
```

## B2. apply

```
$ engine apply dante_silbern T000157
✅ T000157 aplicado → revisão 155
   arquivos: agent_state/npc_marta.json, agent_state/world.json, entities/characters/npc_marta.json, entities/characters/pc_dante.json, events/S0004.json, knowledge/npc_marta.json, knowledge/pc_dante.json, scene.json, turns/T000157.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   eventos: E000310
   conhecimento: pc_dante K1153 · npc_marta K1154
   ▶ pendente: 🌑 Mundo limpo: escravidão ('present' no config) não aparece há 30 cenas narradas — quem a carrega: fato F0018 «… abastada, uma serviçal adulta está presa por uma dívida impagável; a separação da família e o trabalho co…»; fato F0038 «… ao menos um serviçal adulto preso ao serviço por dívida impagável? → SIM…»; fato F0039 «…Na residência deWalter há servidão por dívida impagável,confirmada emD000060. Um serv…». O tema entra como quadro de fundo (uma frase do que se vê, sem gancho) ou pela vontade de quem o carrega; nunca por cena solta; se não cabe aqui, diga por quê (set theme_skip.slavery "<motivo>"): adia 5 cenas (policies/content.md §2; rules/narration.json#clean_world)
⚠️  [SCENE_MOVED] npc_marta estava na ficha em loc_taverna_hans_marta: o apply o põe em loc_guilda_ars, onde está a cena (se ele não está lá, tire-o de scene.present)
```

## C1. A casa (casa_urbana_simples, 40 ouros = 80.000 c): cada um paga a sua parte

```
$ engine turn add dante_silbern
op inc pc_dante money.copper -40000 --reason 'casa do grupo: a parte de pc_dante (economy.json#acquisitions_gold.casa_urbana_simples)' --by rules
op inc npc_gerard money.copper -10000 --reason 'casa do grupo: a parte de npc_gerard (economy.json#acquisitions_gold.casa_urbana_simples)' --by rules
op inc npc_pernida money.copper -10000 --reason 'casa do grupo: a parte de npc_pernida (economy.json#acquisitions_gold.casa_urbana_simples)' --by rules
op inc npc_rolf money.copper -10000 --reason 'casa do grupo: a parte de npc_rolf (economy.json#acquisitions_gold.casa_urbana_simples)' --by rules
op inc npc_frida money.copper -10000 --reason 'casa do grupo: a parte de npc_frida (economy.json#acquisitions_gold.casa_urbana_simples)' --by rules
event trade 'O grupo compra a casa da rua do Poço; Dante paga metade, os quatro o resto' --importance 5 --actors pc_dante,npc_gerard,npc_pernida,npc_rolf,npc_frida
set intent.summary 'O grupo compra a casa da rua do Poço'
set time.advance_minutes 30
set narrative --from rc.txt
menu 'Assinar primeiro' 'Deixar Gerard assinar' 'Ir ver a casa agora' 'Perguntar ao escrivão sobre os vizinhos' 'Pagar uma rodada para comemorar'
---
✅ 10 pedaço(s) no T000158
   @0 trade «O grupo compra a casa da»
   o turno já passa no apply
🧭 Cabeçalho: 📍 Guilda de Aventureiros de Ars · 🕰️ Dia 17 da primavera de K450, anoitecer
⚠️  [NARRATION] CONSEQUENCE: mudança de PV/mana/dinheiro do PC sem linha visível (corrija com set narrative antes do apply) (turns/T000158.json)
```

## C2. apply

```
$ engine apply dante_silbern T000158
✅ T000158 aplicado → revisão 156
   arquivos: agent_state/npc_frida.json, agent_state/npc_gerard.json, agent_state/npc_pernida.json, agent_state/npc_rolf.json, agent_state/world.json, entities/characters/npc_frida.json, entities/characters/npc_gerard.json, entities/characters/npc_pernida.json, entities/characters/npc_rolf.json, entities/characters/pc_dante.json, events/S0004.json, knowledge/npc_frida.json, knowledge/npc_gerard.json, knowledge/npc_pernida.json, knowledge/npc_rolf.json, knowledge/pc_dante.json, scene.json, turns/T000158.json, world/clock.json, memory/episodic/S0004.md, campaign.json
   eventos: E000311
   conhecimento: pc_dante K1155 · npc_gerard K1156 · npc_pernida K1157 · npc_rolf K1158 · npc_frida K1159
   ▶ pendente: Mundo vivo: 5 turnos de cena sem iniciativa de NPC (limite 3) — um NPC age por conta própria no próximo turno, na altitude da cena e pela trajectory dele: quem está presente conta (puxa o assunto, convida, pede, declara-se); quem está fora avança o próprio plano, longe do PC, e a notícia chega por um vetor (skill rpg-npc-act, 'initiative': true; policies/npc_conduct.md, 'NPC de vínculo'). Último NPC que decidiu sem a marca: npc_marta (T000157): se ele puxou o assunto ou pediu algo, era iniciativa
```

## V. validate depois

```
$ engine validate dante_silbern
✅ campanha válida
⚠️  [UNKNOWN_RACE] raça fora de rules/races.json: race_povos_demonio (entities/characters/npc_vera_casa.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'todo_poderoso' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'mestre_de_todas_as_artes' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'grimorio_da_alma' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'blut_arterie' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [UNUSED_TRAIT] bênção/traço 'coleta_mana_pura' nunca importou em cena (SM XI-4) (entities/characters/pc_dante.json)
⚠️  [POINTER_BROKEN] gm/README.md → arquivo não existe (engine rules <assunto> acha onde está) (gm/caderno.md:31)
⚠️  [POINTER_BROKEN] gm/save_and_resume.md → arquivo não existe (engine rules <assunto> acha onde está) (gm/caderno.md:31)
```

Saldos que mudaram (antes, depois):

```
{
 "npc_aden": [
  0,
  "—"
 ],
 "npc_albrecht_guilda": [
  0,
  "—"
 ],
 "npc_aranha_labirinto": [
  0,
  "—"
 ],
 "npc_barao_walter": [
  0,
  "—"
 ],
 "npc_celine_lirio": [
  300,
  "—"
 ],
 "npc_elsa_casa": [
  0,
  "—"
 ],
 "npc_frida": [
  10000,
  0
 ],
 "npc_gerard": [
  13633,
  3633
 ],
 "npc_hans": [
  0,
  "—"
 ],
 "npc_helga_guilda": [
  0,
  "—"
 ],
 "npc_hilda": [
  0,
  "—"
 ],
 "npc_ilse_casa": [
  300,
  "—"
 ],
 "npc_irma_lirio": [
  300,
  "—"
 ],
 "npc_lina_candeeiro": [
  3,
  "—"
 ],
 "npc_mara_casa": [
  500,
  "—"
 ],
 "npc_marta": [
  300,
  "—"
 ],
 "npc_mira_candeeiro": [
  0,
  "—"
 ],
 "npc_nina_casa": [
  120,
  "—"
 ],
 "npc_otto": [
  0,
  "—"
 ],
 "npc_otto_curtidor": [
  0,
  "—"
 ],
 "npc_pernida": [
  13633,
  3633
 ],
 "npc_rolf": [
  10000,
  0
 ],
 "npc_sena_lirio": [
  300,
  "—"
 ],
 "npc_silas_tecidos": [
  0,
  "—"
 ],
 "npc_talia_lirio": [
  300,
  "—"
 ],
 "npc_vera_casa": [
  200,
  "—"
 ],
 "pc_dante": [
  113339,
  72739
 ]
}
```
