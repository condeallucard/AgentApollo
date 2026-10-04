---
name: retomar
description: Retoma o trabalho a partir do cursor RETOMAR.md, no modo que ele indica (JOGO ou DESENVOLVIMENTO), sem depender da conversa anterior. Use em "/retomar", "vamos continuar", "continua de onde parou" ou no início de uma conversa nova.
---

# Retomar (qualquer modo)

1. Leia `RETOMAR.md` na raiz: modo, campanha e próximo passo.
   Sem o arquivo → pergunte o modo (AGENTS.md §2).
2. **Modo JOGO** → skill `rpg-resume` (`python3 -m engine recap <c>`):
   sirva o menu em aberto igual, precedido de um parágrafo de "anteriormente".
3. **Modo DESENVOLVIMENTO** → leia `docs/architecture.md`,
   `dev/achados.md` e o que o próximo passo citar; confira o estado
   (`git status`, `git log --oneline -5`, testes) e continue o próximo passo.
   Se o próximo passo depende do autor (revisão, decisão), diga isso e
   proponha o que dá para fazer sem ele.
4. Pedido explícito de jogo (`/novo`, `/continuar <id>`) vence o cursor.
