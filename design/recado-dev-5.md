# Recado do Designer ao DEV — nº 5: o patrono de graça livre não paga pelo milagre

> **Liberado pelo autor em 2026-11-01** (pop-up da sessão zero da campanha nova: "Para todo
> graça livre"). Regra do projeto, para todo patrono `graca_livre`, não só para um. O DEV apaga
> este arquivo quando aplicar e registra no `dev/achados_feitos.md`.

## Por quê

Hoje todo patrono paga pelo milagre grande e pela Proteção do Patrono (silêncio de meses,
enfraquecimento, atenção indesejada). O autor achou isso "horrível" para o patrono de graça
livre e presente: ele dá porque quer, e o custo o deixa fraco e preso. O investidor segue
pagando. Nada mais muda: o milagre continua raríssimo (a morte verdadeira do PC ou o clímax), e
a Proteção continua 1x por arco.

## As trocas (o DEV ajusta o como; saldo de bytes ≤ 0 em cada arquivo)

1. `universes/mushoku_tensei/rules/origins.json#patron.dials.intervention.great_miracle`
   - Atual: `raríssimo: a morte verdadeira do PC ou o clímax da campanha — e sempre COBRA do próprio patrono (silêncio de meses, enfraquecimento, atenção indesejada)`
   - Novo: `raríssimo: a morte verdadeira do PC ou o clímax da campanha; o investidor paga (silêncio de meses, enfraquecimento, atenção indesejada), o de graça livre não`
2. `origins.json`, a bênção Proteção do Patrono (l. 357, `effect`)
   - Atual: `1x/arco anula um golpe que mataria; o patrono silencia por meses`
   - Novo: `1x/arco anula um golpe que mataria; o investidor silencia por meses, o de graça livre não`
3. `gm/patron.md`, "Milagre de grande escala" (l. 64–67)
   - Atual:
     ```
     - **Milagre de grande escala:** raríssimo — a morte verdadeira do PC ou o
       clímax da campanha — e sempre COBRA do próprio patrono (silêncio de
       meses, enfraquecimento, atenção indesejada). Registre o custo no estado
       dele.
     ```
   - Novo:
     ```
     - **Milagre de grande escala:** raríssimo — a morte verdadeira do PC ou o
       clímax da campanha. O investidor paga (silêncio de meses,
       enfraquecimento, atenção indesejada; registre no estado dele); o de
       graça livre não.
     ```
4. `gm/patron.md`, Proteção do Patrono (l. 79–80)
   - Atual: `mataria; o PC sente o custo (o patrono silencia por meses).`
   - Novo: `mataria; o investidor silencia por meses, o de graça livre não.`
5. `.agents/skills/rpg-patron/SKILL.md`, item 4
   - Atual: `milagre → registre o custo no estado dele (silêncio, enfraquecimento).`
   - Novo: `milagre do investidor → registre o custo no estado dele (silêncio, enfraquecimento).`

**Teste:** se algum teste ou aviso cobra o custo do milagre de todo patrono, ele passa a cobrar
só do investidor (um caso de graça livre sem custo passa; um de investidor sem custo reprova).
