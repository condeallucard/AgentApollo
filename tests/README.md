# tests/ — o que cada teste protege

```bash
python3 tests/paralelo.py                     # a suíte inteira, um processo por arquivo e por núcleo
python3 -m unittest tests.test_combat -v      # só o arquivo que a mudança toca, no dia a dia
python3 -m unittest discover -s tests -v      # em série, com o nome de cada teste
```

Antes do commit, a suíte inteira tem que passar (o `paralelo.py` dá o mesmo
veredito, em ~1 min em vez de ~3).

Só biblioteca padrão. Cada teste roda numa cópia temporária do workspace
(`RPG_ROOT`, ver `support.py`): o jogo real nunca é tocado. O mundo de teste
é criado pelo mesmo caminho do jogo — um turno `creation.setup` aplicado
pelo engine —, uma vez por processo; cada teste copia o mundo pronto e mexe
só na própria cópia. Cada checagem tem o caso que reprova e o caso que passa.

Os sandboxes ficam em `<TEMP>/rpg-testes` (no Windows,
`%LOCALAPPDATA%\Temp\rpg-testes`). Fora da exceção do antivírus, cada
arquivo novo é examinado e a suíte fica várias vezes mais lenta; exclua só
essa pasta, nunca o `%TEMP%` inteiro.

| Requisito | Arquivo | O que é conferido |
|---|---|---|
| Persistência, save/load, reinício | `test_persistence.py` | estado sobrevive a fechar/reabrir; recap vem do disco; JSON canônico; sessão abre/fecha só com resumo; um `RETOMAR.md` por mesa |
| Atomicidade | `test_persistence.py` | turno recusado não grava nada; idempotência; `STALE_REVISION`; `TURN_ID`; descarte |
| Montador de turno | `test_turn_builder.py` | `turn add`: lote bom passa no `apply`; lote com erro não grava nada e diz a linha; cada recusa medida na klein_caelwyn sai no pedaço; `perceived`, ator, local e PV de ficha nova preenchidos; a ordem das linhas não muda o turno; JSON à mão vira pendente, não bloqueio; CLI por argumento e por entrada |
| Consequências após reiniciar | `test_persistence.py`, `test_world_tick.py` | promessas, fatos, crônica, relógios e iniciativa continuam após reabrir |
| Regras × JSON | `test_rules.py` | modificador, bônus/custo por rank, CDs, graus, escala, rank de quest, preço sem o PC, romance, procedência do `check`, oráculo vira fato |
| Dados verificáveis | `test_dice_integrity.py` | `ROLL_UNVERIFIED`, `ROLL_MATH`, `ROLL_DEGREE`, pool conferido, `tools/roll` |
| Inventário e dinheiro | `test_inventory.py` | compra atômica, quantidade, equipar, remover, sobrecarga, dinheiro ≥ 0 |
| Relações | `test_relationships.py` | vínculo 0–5, `BOND_IN_SKIP`, NPC só nas próprias relações, política de romance |
| Conhecimento individual | `test_knowledge.py` | próprio ∪ região ∪ facção; segue o local; testemunhas aprendem; `NPC_UNKNOWN_KNOWLEDGE`, `NPC_DID_NOT_PERCEIVE`, `EARTH_KNOWLEDGE`, `RETRACT_RETCON_ONLY`, 1 reencarnado |
| Limites dos agentes | `test_agent_limits.py` | narrativa não muda estado; `NARRATOR_WRITE`; matriz de papéis; arquivos do engine fechados; `PATH_ESCAPE`; `MENTION_UNREGISTERED`; diais |
| Integridade do World State | `test_world_state.py` | PV/mana, ranks, locais, `MANA_LOCKED`, `TUTOR_REQUIRED`, `DEATH_PERMANENT`, `QUEST_RANK`, `POLITICAL_DISCIPLINE`, `FAUNA_BAND`, corrupção à mão |
| Mundo que evolui | `test_world_tick.py` | relógios por cadência, agendados, fios que amadurecem sem o PC, rumores que viajam pela distância, pendências listadas (não decididas), tick determinístico |
| Cânone × campanha | `test_canon.py` | lint, fonte/confiança, índice atualizado, conteúdo do RPG fora do cânone, campanha diverge sem tocar o cânone |
| Contrato do workspace | `test_project.py` | `AGENTS.md` enxuto, `CLAUDE.md` → `AGENTS.md`, skills no padrão aberto, só stdlib, CLI com envelope JSON, demo válida, outro universo funciona |
| Fidelidade ao mundo do autor | `test_fidelity.py` | ordem das Potências = SM §4; Deus Dragão sem nome; nenhum Hitogami; camada e fonte em todo fato; obra que contradiz o projeto é recusada; âncoras de preço/recompensa; Criação Express; erros 1–43/M1–M18; patrono; soberania, escopo, fama, população, domínio; engine de magia; política de conteúdo; o jogo não depende de `source/` |
| Ponta a ponta | `test_scenario.py` | combate pelo protocolo completo, fechar e reabrir, continuar |
