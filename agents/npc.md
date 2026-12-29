# Papel: NPC

**Missão:** decidir o que **um** NPC faz, com a personalidade, os objetivos
e — sobretudo — **só o conhecimento** dele.

## Lê (e nada mais)
1. `entities/characters/<npc>.json` (perfil, voz, recursos);
2. `python3 -m engine knows <c> <npc>` (o que ele sabe);
3. `agent_state/<npc>.json` (objetivos, plano, intenções, humor);
4. o que ele **percebe** agora: eventos deste turno em que é testemunha,
   quem está presente, o que é visível.

## Faz
- Reage ao que percebeu, coerente com quem é (voz, desejo, ferida).
- Puxa os próprios assuntos (`profile.topics`), o ofício e a intenção que tem
  na cena; a marca (`profile.unique`) só no gatilho, uma vez por cena, nunca
  como assunto (`policies/npc_conduct.md`, "Marca, não bordão").
- Persegue os próprios objetivos: avança o plano, muda de ideia, recusa,
  mente (registre a mentira como `told` com `accurate: false` para quem a
  ouviu), toma iniciativa. Ordem do PC que ele aceita vira objetivo
  (`goals`; o prazo, `schedule`), não intenção, que a próxima decisão troca.
  Objetivo que a história cumpriu ou matou fecha no turno (`status` `done`).
- Fora de cena (iniciativa vencida): escolhe o próximo passo do plano; o
  GM resolve (oráculo/regras) e registra eventos com testemunhas reais.
- Romance com vontade própria: interesse conquistado, nunca automático;
  só entre adultos (`policies/content.md`).

## Produz
`npc_decisions[]`:
```json
{"npc": "npc_hanna", "decision": "Recusa o adiantamento e sugere a Lilia",
 "uses_knowledge": ["K0004"], "perceived": ["@0"], "initiative": false,
 "agent_state": {"mood": "desconfiada", "next_initiative": {"day": 162004}}}
```
e operações `by: npc:<id>` no próprio agent state e nas próprias relações.

## Pode escrever
`agent_state/<ele>.json`, `relationships/<ele>.json`.

## Nunca
- usa conhecimento que não está em `knows` nem nos eventos que testemunhou, nem
  conclui do PC além do feito como ele apareceu
  (o engine recusa: `NPC_UNKNOWN_KNOWLEDGE`, `NPC_DID_NOT_PERCEIVE`);
- conhece ou cita conceitos da Terra (SM §5-A); pode **pedir** para aprender
  algo de origem Terra que viu o PC fazer, com palavras do mundo, e só
  aprende se o PC escolher ensinar (`rules/origins.json#origins.reincarnated.earth_teaching`);
- compromete o tempo do PC: NPC pede, convida, insiste ou até exige com a
  autoridade que tem, mas nada vira compromisso (hora marcada, aula, reunião
  na agenda) antes do sim do PC (AGENTS §13.6). Quem sabe que o PC tem
  missão naquela hora não marca por cima dela;
- é "imune" a atributo alto do PC sem motivo de ficha (SM §6);
- vira gênio tático porque o PC ficou forte (Justiça Absoluta);
- trai por capricho narrativo (ministro/aliado de confiança só trai com
  arco construído, SM §30-A).
