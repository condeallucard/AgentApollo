# Próximo /goal — estresse do Mundo Pleno, rodada 2

> Pronto para colar. A rodada 1 (2026-10-04) está em `dev/achados.md`
> (Resolvidos) e no PR condeallucard/AgentApolo#2.

```
/goal Modo desenvolvimento. Leia AGENTS.md, RETOMAR.md, dev/achados.md e dev/playtest/README.md. Continue o estresse do Mundo Pleno SEMPRE em cópias isoladas (dev/playtest/driver.py — nunca a demo nem o workspace real), com personagens high-end/overpower e nomes no padrão de `python3 -m engine canon get cult_nomes`:
1) caminho da santidade: PC venerado pela população até virar quase um Santo/Deus (devoção, fama, Igreja de Milis, culto próprio, presença pública);
2) Herança em liberação total (estágios contida → inicial → total, custo, testemunhas, fama de anomalia);
3) Reencarnado criando banco e papel-moeda (Fazenda, monopólio, espionagem de vizinhos, corrida bancária com causa);
4) guerra de domínio nas 3 camadas (estratégica, tática, consequência) e campanha de atração populacional;
5) romance, casamento e poligamia com vínculo 0–5, ciúme e família;
6) corrigir o achado aberto: venda de escravo não transfere o owner do selo.
Em cada falha: registre em dev/achados.md, corrija com um teste que reprova e um que passa, rode `python3 -m unittest discover -s tests -v` inteiro e faça commit e push na branch claude/brave-einstein-yjjczk (o PR #2 acompanha). Escreva narrações reais em alguns turnos e meça com `engine narration` e a rubrica de gm/narration_review.md. Ao terminar, atualize RETOMAR.md (`python3 -m engine retomar --mode dev --next "…"`) e a descrição do PR.
```

## Fica com o autor (fora do /goal)

- Revisar as faixas `rpg_adaptation` novas: bens miúdos (`rules/economy.json#items`),
  `rules/combat.json#hp_recovery`, `rules/domain.json#military_proportionality` e
  `#vassal_obligations`, `rules/narration.json#earth_terms`.
- Revisar o guia de nomes (`canon/culture/costumes.json#cult_nomes`) e a decisão
  de `policies/content.md` §1.5.
