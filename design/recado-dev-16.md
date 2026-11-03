# Recado nº 16 (rascunho, 2026-11-02; espera o OK do autor) — a linha 📜 leva a cabeça da regra, não o texto inteiro

> Saiu da conferência da leva 65 (`0f460e8`, recado nº 15). O Dev mediu o custo e perguntou se pesa.

## Medida

- Depois da leva 65, a linha `📜 Regras de mesa` da cópia do j3 tem **3.068 caracteres**, a cada `turn new` e
  `recap`. As 7 regras têm de 221 a 680 caracteres.
- A própria linha diz "leia a que a cena toca": ela é um índice, e o texto inteiro mora em
  `world/table_rules.json`. O texto inteiro na linha vai contra a economia de uso (nada que aumente a
  leitura por turno).
- **Só a cabeça de cada regra:** o trecho antes do primeiro ":" nos primeiros 90 caracteres, sem o
  parêntese final (o mesmo `re.sub` que já existe); sem ":", corta em 90 na palavra, com "…".
  - j3: a linha das 7 regras cai para **238 caracteres** ("TR0001 Arquivo da Inteligência · TR0002 Pedágio
    do Vau de Kessel · … · TR0007 Lei do custo da guerra").
  - dante: a regra cabe inteira depois do OOC abaixo.

## OOC para a dante (o texto da regra TR0001)

O autor corrigiu o Designer em 02/11: "eles são companheiros, não há envolvimento romântico. Nesse caso."
Romance com outros NPCs é o padrão de todo mundo e não precisa de regra. O `text` da TR0001 passa a ser:
"Gerard e Pernida são companheiros de Dante, sem envolvimento romântico com ele." São 79 caracteres e
cabem inteiros na linha. A decisão do autor já está no turno meta T000058. Sem `/retcon`.

## Pedido (engine)

- `engine/memory.py#fixed_lines`: quando a regra não tem `name`, o `text` entra só pela cabeça (a regra
  acima). `name`, quando existe, continua vencendo.
- Teste: regra com `text` longo e com ":" mostra só o título; regra com `text` longo e sem ":" corta em
  90 com "…". O teste da leva 65 continua passando.

## Recusado

- **Exigir `name` em toda regra** (a saída que o Dev sugeriu): pede que todo Mestre lembre de um campo
  a mais, e as regras já gravadas ficariam com o custo. A cabeça sai do texto que já existe.
