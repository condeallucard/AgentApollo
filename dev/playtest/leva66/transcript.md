# Leva 66: simulação do motor de instituição na cópia do j3

> Roteiro: `simular.py <worktree> <cópia de dev/playtest/rodada3/copia/rei_que_delega>` (a cópia original não é tocada).

```
== 1. fundar com 'perde: casas antigas' (sem rosto)
   recusado: ['o estado resultante seria inválido; nada foi gravado', 'instituição inst_arquivo: sem rosto que o mundo vivo alcance: fac_casas_antigas. O dono é NPC com ficha e agent_state, que opera e responde; quem perde é NPC assim ou poder do mapa com face ou membro assim, senão ninguém cobra (rules/domain.json#institutions)']
== 2. fundar com 'perde: Ulrich' (casas antigas, com ficha)
   aplicado: True
🏛️ Reino de Thalmark (dom_reino) · população 160000 · prosperidade mediano
   PIB anual 128000–320000 Ouros · arrecadação esperada 12800–80000 Ouros/ano (rules/domain.json#gdp)
   estação: renda 14400000 − despesa 14227800 = 172200 cobres → tesouro 1772200 (declarada 14101800 + juros 120000 + instituições 6000)
   loc_brennvald: aprovação 60 · devoção 64
   loc_vale_thal: aprovação 64 · devoção 72
   loc_vau_kessel: aprovação 45 · devoção 40
   instituição Caixa da Guarda (oficio, npc_hilda): nova, fundo 0 c
   instituição Arquivo da Inteligência (arquivo, npc_isolde): nova
   ciclo: renda − despesa = saldo → ≥ 1 evento de domínio por estação → projetos avançam → o conselho age com personalidade
== 3. fechar a estação
🏛️ Fechamento da estação — dom_reino · Primavera de 450
   renda 14400000 − despesa 14227800 (declarada 14101800 + juros 120000 + tributo 0 + projetos 0 + mesadas 0 + instituições 6000 + garantia 0) = saldo +172200 · tesouro 1600000 → 1772200 cobres
   ▶ ≥ 1 evento de domínio com "domain": "dom_reino" (colheita, disputa, vizinho, bandidos, oportunidade — SM §30)
   ▶ relatório da pasta fazenda (npc_hilda, verba 1200000 c, verba) em domain_reports — o que fez sozinha
   ▶ relatório da pasta inteligencia (npc_isolde, verba 900000 c, verba) em domain_reports — o que fez sozinha
   ▶ relatório da pasta marechal (npc_kurt, verba 6000000 c, verba) em domain_reports — o que fez sozinha
   ▶ instituição Caixa da Guarda (npc_hilda, nova, vale em 1 estação(ões)): produziu, falhou ou nada? domain_reports {domain, instituicao: inst_caixa_guarda, dono, resultado, relatorio}; com risco, o resultado sai do check do dono
   ▶ instituição Arquivo da Inteligência (npc_isolde, nova, vale em 1 estação(ões)): produziu, falhou ou nada? domain_reports {domain, instituicao: inst_arquivo, dono, resultado, relatorio}; com risco, o resultado sai do check do dono
   ▶ 1 audiência memorável por estação (SM §30-C)
   ▶ atualizar sentimento popular por região
   ▶ o conselho age com personalidade
   sem os relatórios das instituições: ["domain_seasons[0]: instituição inst_caixa_guarda (npc_hilda) sem relatório com resultado ∈ ['produziu', 'falhou', 'nada'] em domain_reports {domain, instituicao", "domain_seasons[0]: instituição inst_arquivo (npc_isolde) sem relatório com resultado ∈ ['produziu', 'falhou', 'nada'] em domain_reports {domain, instituicao, do"]
   aplicado: True
   inst_caixa_guarda nova maturacao 1 fundo 63900
   inst_arquivo falhando maturacao 1 fundo None
```
