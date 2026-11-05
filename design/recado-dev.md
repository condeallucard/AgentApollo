# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–20) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 21 — o NÃO do corpo não é o contrário do gosto (rascunho, 2026-11-05)

**Origem:** o autor, olhando a dante: "nenhuma mulher ficou com peitos grandes, apenas se acertar o oráculo da
preferência"; "o oráculo só deveria ser se é da preferência de Dante no caso de ser exageradamente grandes", senão
"quase nenhuma mulher pode ter peitos bem grandes, a não ser que o oráculo determine".

### O que se mediu

- O gosto do Dante (`profile.desire.taste`): "seios **extremamente** grandes". O dado do engine
  (`rules/social.json#pc_desire`, recado nº 18) decide se a NPC nova chega ao gosto.
- Nas 7 adultas da dante que rolaram, saíram 2 SIM, ambas com seios extremamente ou muito grandes (Frida, Vera). Nos 5
  NÃO, os seios saíram pequenos em 3 (Ilse, Nina, Mara, esta no NÃO excepcional), médios em 1 (Hilda) e volumosos
  em 1 (Elsa). Grande sem ser extremo saiu 1 vez em 5.
- A causa é o texto da faixa, que o `turn add` mostra ao Mestre na hora em que cria a ficha
  (`engine/turns.py`, `rules['bands']`): "NÃO" = "o corpo da gente do lugar". O Mestre lê isso como "longe do gosto",
  e o resultado é a média ou o oposto. Só o NÃO excepcional deveria ser "longe do gosto", e já é.
- O autor tem razão: o dado responde "chega ao extremo do gosto?". Quem não chega pode ter qualquer corpo, inclusive
  grande.

### O pedido (texto pronto, por troca, no `rules/social.json#pc_desire.bands`)

| Faixa | Atual | Novo |
|---|---|---|
| `NÃO, mas` | "perto, sem chegar" | "grande, perto do extremo, sem chegar" |
| `NÃO` | "o corpo da gente do lugar" | "abaixo do extremo do gosto: o corpo que ela tiver (grande, médio ou pequeno, pela raça e pela vida dela); o NÃO não é o contrário do gosto" |
| `NÃO (excepcional)` | "longe do gosto" | igual |

Saldo: +118 B no `social.json`, que o Mestre lê sob demanda; 0 no caminho quente. A linha que o `turn add` imprime cresce
na mesma medida, só na criação de NPC elegível.

### Recusado

- Um segundo dado para o tamanho no NÃO: mais um dado por NPC, para algo que o texto resolve.
- Rolar só no "exageradamente grandes" e tirar o dado do resto: é o que o texto novo faz, sem mudar o código.
- Retcon das NPCs já narradas: os corpos estão na prosa aplicada. Vale daqui em diante (recomendação do Designer; o autor decide).

### Teste e simulação

- Teste: a linha do `turn add` para um NÃO traz "não é o contrário do gosto".
- Simulação numa cópia da dante: criar 3 adultas novas com o dado forçado em NÃO. O Mestre descreve corpos variados,
  e não 3 vezes pequeno ou médio.
