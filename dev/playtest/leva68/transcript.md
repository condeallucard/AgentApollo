# Leva 68: simulação da leva B na cópia do j3

> Roteiro: `simular.py <worktree> <cópia de dev/playtest/rodada3/copia/rei_que_delega>` (a cópia original não é tocada). Os números das fontes são da simulação; o turno meta do j3 decide os de verdade.

```
== 1. fontes que não somam a renda: recusado: fontes: cada uma com nome e renda_estacao_copper ≥ 0, e a soma igual a renda_estacao (14400000) (rules/domain.json#sources)
== 2. trono, fontes e o pedágio como instituição: True
🏛️ Reino de Thalmark (dom_reino) · população 160000 · prosperidade mediano
   PIB anual 128000–320000 Ouros · arrecadação esperada 12800–80000 Ouros/ano (rules/domain.json#gdp)
   estação: renda 14400000 − despesa 14221800 = 178200 cobres → tesouro 1778200 (declarada 14101800 + juros 120000)
   loc_brennvald: aprovação 60 · devoção 64
   loc_vale_thal: aprovação 64 · devoção 72
   loc_vau_kessel: aprovação 45 · devoção 40
   instituição Pedágio do Vau em prova (procedimento, npc_hilda): nova
   legitimidade 2 de 9 (anos 1 · direito 0 · milis 0 · reconhecimento 1; rules/domain.json#legitimacy)
   ciclo: renda − despesa = saldo → ≥ 1 evento de domínio por estação → projetos avançam → o conselho age com personalidade
== 3. decisão no Vau, +5 com alcance local: recusado: world/domains/dom_reino.json: aprovação em loc_vau_kessel +5 num turno, com passo 2: a decisão pública move pelo alcance, reason alcance:<local|regiao|reino> no op (±2/±5/±10; rules/domain.json#popular_sentiment.approval)
== 4. a mesma, com alcance local e o passo certo: True
== 5. fechar a estação: o pedágio produziu
   aplicado: True
   Vau: aprovação 52 · pedágio 1890000 · renda 14490000 · estado funcionando
```
