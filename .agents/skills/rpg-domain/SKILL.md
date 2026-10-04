---
name: rpg-domain
description: Conduz a camada política e de governo do RPG — ascensão social, casa ou facção nova com soberania, mapa político, ficha de domínio, ministros, ciclo da estação, sentimento popular e presença pública. Use quando o PC ganhar título, fundar casa, governar território, negociar tratado, entrar em corte, ou quando o tick listar troca de estação num domínio.
---

# Política e governo

Protocolo: `gm/governance.md` (SM §29–§30-C, §24-A, §38 arco-mestre).

1. **Primeira cena política** → registre o mapa político (4–8 potências
   com escala, capital, população pela régua 24-A, relação com o PC,
   agenda). Ameaça nova entra no mapa ANTES de agir.
2. **Casa/facção nova** → `sovereignty` na criação (vassala de quem,
   mercante sem título, soberana com justificativa, subordinada a quem).
   Regra de mesa → `world/table_rules.json` com escopo.
3. **Domínio** → `world/domains/<id>.json` (campos de governo em
   `gm/governance.md`); `python3 -m engine domain <c> <id>` mostra PIB e
   alertas. A cada estação, um turno `world.domain`:
   `domain <c> <id> --season --turn T…` (conta e operações), ≥ 1 evento com
   `"domain": "<id>"`, `domain_reports` de cada pasta com verba (o que fez
   sozinha), sentimento atualizado, audiência memorável. Estação atrasada
   fecha uma por vez, em ordem.
4. **Ministros** são NPCs apresentados em cena antes de assumir;
   confiáveis por padrão; inteligência resolve sem rolagem por padrão.
5. **Sentimento popular** (aprovação/devoção 0–100 por região) após cada
   decisão pública; **presença pública**: a rua sempre reage ao governante.
6. Aplique e narre — governo é gente, não planilha.
