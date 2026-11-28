---
name: fechar
description: Fecha a conversa de trabalho deixando o cursor da mesa pronto para a próxima, em qualquer modo. Use em "/fechar", "vou fechar", "vou dar /clear", "encerra por hoje" ou antes de trocar de conversa.
---

# Fechar (qualquer modo)

A próxima conversa, de qualquer agente, retoma só pelos arquivos
(AGENTS.md §3).

1. **Descubra o modo** desta conversa (AGENTS.md §2).
2. **Modo JOGO** → skill `rpg-end-session` (`/sair`): aplique ou descarte
   turnos propostos, reflexões de NPC, resumo da sessão,
   `python3 -m engine session close <c> --next "<próximo passo>"`.
3. **Modo DESENVOLVIMENTO** →
   - nada pela metade: `python3 tests/paralelo.py`, commit e push;
   - achados ainda abertos vão para `dev/achados.md`;
   - escreva o cursor e faça commit do `dev/RETOMAR.md`:
     ```bash
     python3 -m engine retomar --mode dev --next "<feito; próximo passo; arquivos a ler>"
     ```
     (persona: `--persona <persona>/<trabalho>`, nunca o do Dev).
4. **Modo DESIGN** → atualize o `design/MEMORIA.md`;
   `python3 -m engine retomar --mode design --next "<próximo passo>"`;
   commit só de `design/` e push, sem testes.
5. Diga ao usuário, em uma linha, onde parou e que `/retomar` continua dali.
