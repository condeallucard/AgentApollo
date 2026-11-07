# Leva 100 (recado nº 32) — simulação numa cópia da dante (2026-11-07)

Engine do worktree `leva100`; cópia de `campaigns/dante_silbern` no T000185 (o ninho aberto). Script:
`RPG_ROOT=<worktree> python3 -X utf8 dev/playtest/leva100/sim100.py <cópia>`. Saída inteira:

```text
## 0. O ninho fecha; o OOC do passo 4 (meta.config)
✅ T000186 (combat.end) aplicado; avisos: ['CONTROL_NO_SAVE', 'PATRON_STINGY']
✅ T000187 (meta.config) aplicado; avisos: []
   Rolf: ['Roubo de Ritmo', 'Arsenal do Mundo', 'Xeque Sujo']

## 1. O Rolf treina com o Gerard e usa o Roubo de Ritmo diante do Dante
✅ T000188 (social.treino) aplicado; avisos: ['REWARD_DUE']
   grimoire: [{'name': 'Roubo de Ritmo', 'art': 'espada', 'rank': 'avancado', 'from': 'npc_rolf', 'event': 'E000369'}]
   +4 semanas (4): 🎲 treino espada: 4d20 = 20 [11, 1, 7, 1], cada semana +20 vs CD 10 → 31, 21, 27, 21 → relógio {'progress': 0, 'marcos': 2, 'pendentes': 2, 'hours_at': 0}
✅ T000190 (social.treino) aplicado; avisos: ['REWARD_DUE']
   técnica: [{'name': 'Roubo de Ritmo', 'source': 'grimorio:Roubo de Ritmo'}]

## 2. Um controle no Dante: a primeira pega, a segunda escorrega
✅ T000191 (creation.npc) aplicado; avisos: []
✅ T000192 (combat.attack) aplicado; avisos: ['CONTROL_NO_SAVE']
✅ T000193 (combat.attack) aplicado; avisos: ['CONTROL_NO_SAVE']
❌ [GRIMOIRE_CONTROL_IMMUNE] entities/characters/pc_dante.json: 'Corrente de Selo' já está no Grimório de pc_dante (entendida pelo E000370): o controle escorrega nele e não pega — tire a op e narre o efeito sem efeito (rules/origins.json#grimoire.control; Grimório da Alma)
   narração: a corrente se fecha em volta do peito de Dante e escorrega pela pele como água por vidro; ele já a leu inteira.

## 3. A Pernida numa luta: refaz-se e o dedo vira cópia
✅ T000195 (combat.start) aplicado; avisos: ['REWARD_DUE']
✅ T000196: PV 300 → 0 → 300 (renasce:o_progresso)
✅ T000197 (combat.attack) aplicado; avisos: []
   cópia: npc_pernida_copia1 clone_of=npc_pernida PV 300/300
   appearance: …gigante do Rei das Almas. Cópia nascida do dedo cortado: uma pupila só e sem a runa Hagal.
   🗡️ npc_pernida_copia1 → npc_selador_sim: 1d20+4 = 10 vs CA 14 → FALHA
✅ T000198: a cópia luta
✅ T000199 (combat.end) aplicado; avisos: ['REWARD_DUE']
   cópia: status dissolved; na cena: False

## 4. O Sankt Altar toma o dom do selador
✅ T000200 (meta.config) aplicado; avisos: []
só tirar, sem pôr:
❌ [STEAL_HALF] Sankt Altar: o poder sai de npc_selador_sim e entra em pc_dante no mesmo turno — tirado: trait:corrente_de_selo; posto (source sankt_altar:npc_selador_sim): nada (rules/combat.json#outside_powers.steals_power)
tirar e pôr:
✅ T000202 (combat.attack) aplicado; avisos: ['REWARD_DUE', 'UNUSED_TRAIT']
   selador: [] · Depois do Altar: o cabelo ficou branco de uma vez.
   Dante: [{'id': 'corrente_de_selo', 'kind': 'dom', 'name': 'Corrente de Selo', 'effect': 'correntes de luz que prendem', 'narrative_only': True, 'source': 'sankt_altar:npc_selador_sim'}]
   narração: as cinco chamas descem em pentagrama, a sombra engole o selador e, quando sobe, o cabelo dele está branco.
```

Leitura:
- O OOC do passo 4 entra num `meta.config` só, sem aviso. O ninho fecha antes (a cópia não tem o Mestre para fechar).
- Grimório: o treino do Rolf diante do Dante grava a entrada e o `@0` vira o `E…` do ledger; 4 semanas de `train` fecham
  2 marcos (o Dante treina espada imperial com os multiplicadores), e o Roubo de Ritmo entra com `source: grimorio:Roubo de
  Ritmo` baixando 1 pendente. O treino não avança o relógio aqui: com 4 semanas de relógio, o E000297 (mantícora, vencida
  por dias) recusa o turno de cena, como deve; na mesa, a recompensa sai antes.
- Controle: a Corrente de Selo pega na primeira vez e entra com `control: true`; na segunda, `GRIMOIRE_CONTROL_IMMUNE`.
- Pernida: o golpe que a zeraria a refaz no mesmo turno (`renasce:o_progresso`); `turn add clone npc_pernida dedo` cria a
  `npc_pernida_copia1` com a ficha dela, PV cheio, a marca no appearance e a zona de corpo a corpo dela; a cópia ataca
  (errou, d10); o fecho do encontro pelo `turn add` a desfaz (`status: dissolved`, fora da cena).
- Sankt Altar: só tirar recusa (`STEAL_HALF`); tirar e pôr muda as duas fichas, e o appearance do selador ganha o cabelo
  branco.
