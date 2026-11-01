# Recado do Designer ao DEV — nº 0: a estrutura do Designer

> **Liberado pelo autor em 2026-11-01** (pop-up: "junto da leva do Grok"), porque o
> `/retomar Design` não achou cursor. Conferido de novo no mesmo dia: o §2 do AGENTS.md ainda é o
> "Atual" abaixo (15.467 de 15.500 bytes; com as trocas, 15.463). O DEV apaga este arquivo quando
> aplicar.

## O pedido

Dar ao Designer o mesmo lugar no projeto que o DEV tem, para qualquer agente retomá-lo pelos
arquivos (AGENTS.md §3), sem depender da memória de um chat. O contrato está em
`design/README.md`: **o Designer escreve só em `design/`; o DEV continua o único que escreve
o que o jogo lê.**

## 1. `AGENTS.md`: quatro trocas (saldo −4 bytes, +1 linha)

**A. §2, um terceiro modo** (+89 bytes), logo depois do bullet do MODO DESENVOLVIMENTO:

```
- **MODO DESIGN**: storytelling. Escreve só em `design/` (leia o
  `design/README.md`).
```

**B. §2, o parágrafo do cursor** (−91 bytes). Sai a skill entre parênteses (está na §15),
sai "que o `/sair` escreve" e entra o cursor do Designer.

- Atual:
  ```
  Pedido explícito de jogo é **MODO JOGO** mesmo que `RETOMAR.md` diga
  DESENVOLVIMENTO: `/novo` ou "nova campanha" (skill `rpg-start-campaign`),
  `/continuar <id>`, ação de personagem. O cursor só desempata o ambíguo.
  "Vamos continuar" é ambíguo: `python3 -m engine retomar` lista os cursores,
  um por mesa (`campaigns/<c>/RETOMAR.md`, que o `/sair` escreve, e
  `dev/RETOMAR.md`). Com um só, siga-o; com vários ou nenhum, **pergunte**.
  ```
- Novo:
  ```
  Pedido explícito de jogo (`/novo`, `/continuar <id>`, ação de personagem)
  é **MODO JOGO** mesmo contra o cursor, que só desempata o ambíguo.
  "Vamos continuar" é ambíguo: `python3 -m engine retomar` lista os cursores
  (`campaigns/<c>/RETOMAR.md`, `dev/RETOMAR.md`, `design/RETOMAR.md`). Com
  um só, siga-o; com vários ou nenhum, **pergunte**.
  ```

**C. §15, a linha do `fechar`** (−10 bytes): `(jogo ou desenvolvimento) |` → `(qualquer modo) |`.

**D. §15, a linha do `retomar`** (+8 bytes): `` `/retomar [id\|dev]` `` → `` `/retomar [id\|dev\|design]` ``.

## 2. Engine: o cursor

- `retomar --mode design --next "…"` escreve `design/RETOMAR.md`;
- `retomar`, sem `--mode`, lista esse cursor junto com os outros.
- Hoje `engine/memory.py`, em `cursor_path`, só aceita `jogo` e `dev`; `list_cursors` e as
  escolhas de `--mode` no `cli.py` acompanham.
- **Teste:** reprova `--mode design` hoje; passa depois, com o cursor listado.

## 3. Skills `retomar` e `fechar`: o modo DESIGN

- `retomar design`: lê `design/README.md` e `design/MEMORIA.md`;
- `fechar` no modo DESIGN: atualiza o `MEMORIA.md`, escreve o cursor, commit só de `design/` e
  push, sem rodar testes (autor, 2026-10-31: "é igual ao Dev").
- O como é do DEV, com saldo de bytes menor ou igual a zero em cada skill.

## 4. `docs/architecture.md`

Uma linha sobre `design/`: o que é e quem escreve.

## O que não muda

- Nada do jogo: nenhuma regra, policy, engine de turno nem campanha.
- O DEV continua sem commitar `design/` (`dev/RETOMAR.md` já diz isso), salvo apagar o recado
  aplicado; o Designer commita a pasta dele ao fechar, num commit só com `design/`.
