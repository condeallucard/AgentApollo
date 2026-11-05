# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–20) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 21 — o NÃO do corpo não é o contrário do gosto (aplicado na leva 79, `d71625aa`, e conferido, 2026-11-05)

**Origem:** o autor, olhando a dante: "nenhuma mulher ficou com peitos grandes, apenas se acertar o oráculo da
preferência"; "o oráculo só deveria ser se é da preferência de Dante no caso de ser exageradamente grandes", senão
"quase nenhuma mulher pode ter peitos bem grandes, a não ser que o oráculo determine".

### O que se mediu

- O gosto do Dante (`profile.desire.taste`): "seios **extremamente** grandes". O dado do engine
  (`rules/social.json#pc_desire`, recado nº 18) decide se a NPC nova chega ao gosto.
- Nas 7 adultas da dante que rolaram, saíram 2 SIM, ambas com seios extremamente ou muito grandes (Frida, Vera). Nos 5
  NÃO, os seios saíram pequenos em 3 (Ilse, Nina, Mara, esta no NÃO excepcional), médios em 1 (Hilda) e volumosos
  em 1 (Elsa). Grande sem ser extremo saiu 1 vez em 5 (medida conferida pelo Dev). Na klein, de antes da regra e sem
  dado, 5 de 9 mulheres com seios na ficha são fartas ou grandes.
- A causa é o texto da faixa, que o `turn add` mostra ao Mestre na hora em que cria a ficha
  (`engine/turns.py`, `rules['bands']`): "NÃO" = "o corpo da gente do lugar". O Mestre lê isso como "longe do gosto",
  e o resultado é a média ou o oposto. Só o NÃO excepcional deveria ser "longe do gosto", e já é.
- O autor tem razão: o dado responde "chega ao extremo do gosto?". Quem não chega pode ter qualquer corpo, inclusive
  grande.

> **Na aplicação (05/11):** o autor escolheu, no pop-up do Dev, o texto do Dev para o NÃO, que vale para qualquer gosto: "sem
> o gosto no grau dele: o corpo que ela tiver, pela raça e pela vida dela, e o traço pode estar nele em grau comum; o NÃO não
> é o contrário do gosto"; e para o "NÃO, mas": "o traço perto do grau do gosto, sem chegar". O §B entra pelo
> `checks.json#oracle.margin_meaning`, sem código. O "e a do dado do `turn add`" do §B saiu, por erro do Designer: o dado do
> corpo já tem as faixas excepcionais dele. A tabela abaixo é o rascunho do Designer.

### O pedido (texto pronto, por troca, no `rules/social.json#pc_desire.bands`)

| Faixa | Atual | Novo |
|---|---|---|
| `NÃO, mas` | "perto, sem chegar" | "grande, perto do extremo, sem chegar" |
| `NÃO` | "o corpo da gente do lugar" | "abaixo do extremo do gosto: o corpo que ela tiver (grande, médio ou pequeno, pela raça e pela vida dela); o NÃO não é o contrário do gosto" |
| `NÃO (excepcional)` | "longe do gosto" | igual |

Saldo: +118 B no `social.json`, que o Mestre lê sob demanda; 0 no caminho quente. A linha que o `turn add` imprime cresce
na mesma medida, só na criação de NPC elegível.

### §B e §C — duas regras que o OOC de 05/11 deu só à dante (crítica do Dev, aceita)

O OOC único de 05/11 à dante trouxe duas "regras para sempre" que não estão no projeto. Regra de condução numa mesa só
é o que o AGENTS proíbe (agnóstico, regra no projeto), e o Mestre a copia para o DNA (a leva 74 mediu 15 "Correções da
mesa" repetindo regra). Elas vêm para o projeto, no ponto de uso:

- **§B, o excepcional do oráculo** (item 8 do OOC). O `gm/oracle.md` diz "sim, e mais do que se perguntou", mas o Mestre
  da dante não escreveu o "mais" no T000120 (D000061, 4 contra 70%). Pedido: a saída do `engine oracle` (e a do dado do
  `turn add`), só quando a resposta for excepcional, ganha uma linha: "excepcional: escreva na `resolution` o 'mais' (ou o
  'pior') no escopo da pergunta, sem alargar (gm/oracle.md, item 4)". Nenhum byte a mais no caminho quente; a linha só
  aparece em 1 de cada 5 respostas, nas pontas.
- **§C, o OOC que corrige** (item 3 do OOC). No T000119 o Mestre reescreveu o hook do `thread_wandenreich` e apagou uma
  decisão antiga do autor. Troca no `.agents/skills/rpg-turn/SKILL.md`, passo 1 (saldo −6 B):
  - atual: "Comando de mesa (`/ficha`, `/skip`…, com ou sem barra) → `docs/player_guide.md`" → novo: "Comando de mesa
    (`/ficha`, `/skip`…) → `docs/player_guide.md`" (o "sem barra" já está no `player_guide.md`);
  - atual: "Fala fora do personagem (`/ooc`, `OOC:` ou inequívoca) → responda sem agir." → novo: "OOC (`/ooc`, `OOC:` ou
    inequívoco) → responda sem agir; correção muda só o que cita."
- Depois de aplicado: se o DNA ou o caderno da dante tiver copiado os itens 3 e 8, o OOC da leva manda tirar.

### Recusado

- Um segundo dado para o tamanho no NÃO: mais um dado por NPC, para algo que o texto resolve.
- Rolar só no "exageradamente grandes" e tirar o dado do resto: é o que o texto novo faz, sem mudar o código.
- Retcon de todas as NPCs já narradas: os corpos estão na prosa aplicada, e as de passagem ficam como estão.

### §D — a Hilda (decisão do autor: "Hilda eu acharia bom ter um fix, porque pode aparecer mais")

A Hilda é rosto de facção da sucessão e vai voltar; o corpo dela saiu da leitura errada do NÃO (`npc_hilda`, NÃO no dado do
T000120, "seios de volume médio"). O OOC da leva leva o retcon aprovado pelo autor, só dela: o NÃO do dado fica (não é o
extremo do gosto); o `profile.build` se refaz pela faixa nova, com seios grandes, sem chegar ao extremo; o resto do corpo
(1,72 m, ombros retos, cintura marcada) fica. Pelo `meta.retcon`, com o motivo; o T000120 aplicado não se edita. Na
próxima cena com ela, a prosa mostra o corpo da ficha.

### Teste e simulação

- Teste: a linha do `turn add` para um NÃO traz "não é o contrário do gosto".
- Simulação numa cópia da dante: criar 3 adultas novas com o dado forçado em NÃO. O Mestre descreve corpos variados,
  e não 3 vezes pequeno ou médio.
