---
name: retomar
description: Retoma o trabalho a partir do cursor da mesa, no modo que ele indica, sem depender da conversa anterior. Use em "/retomar", "vamos continuar", "continua de onde parou" ou no início de uma conversa nova.
---

# Retomar (qualquer modo)

1. `python3 -m engine retomar` lista os cursores, um por mesa.
   `/retomar <id|dev|design>` ou um cursor só → ele; vários → pergunte
   qual; nenhum → pergunte o modo (AGENTS.md §2). Persona
   (`/retomar demiurgus`) → `retomar --persona <nome>`.
2. **Modo JOGO** → skill `rpg-resume` (`python3 -m engine recap <c>`):
   sirva o menu em aberto igual, depois de um parágrafo de "anteriormente".
3. **Modo DESENVOLVIMENTO** → leia `docs/architecture.md`,
   `dev/achados.md` e o que o próximo passo citar; confira `git status`,
   `git log --oneline -5` e os testes, e continue o próximo passo.
4. **Modo DESIGN** → leia `design/README.md` e `design/MEMORIA.md`.
5. Próximo passo que depende do autor: diga e proponha o que dá sem ele.
   Pedido explícito de jogo (`/novo`, `/continuar <id>`) vence o cursor.
