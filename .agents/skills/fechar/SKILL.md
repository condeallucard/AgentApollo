---
name: fechar
description: Fecha a conversa de trabalho deixando o cursor da mesa pronto para a próxima — em modo JOGO ou DESENVOLVIMENTO. Use em "/fechar", "vou fechar", "vou dar /clear", "encerra por hoje" ou antes de trocar de conversa.
---

# Fechar (qualquer modo)

O objetivo: a próxima conversa, de qualquer agente, retoma daqui só pelos
arquivos (AGENTS.md §3 — nunca dependa do histórico da conversa).

1. **Descubra o modo** desta conversa (AGENTS.md §2).
2. **Modo JOGO** → siga a skill `rpg-end-session` (`/sair`): aplique ou
   descarte turnos propostos, reflexões de NPC, resumo da sessão,
   `python3 -m engine session close <c> --next "<próximo passo>"`.
3. **Modo DESENVOLVIMENTO** →
   - nada pela metade: rode `python3 -m unittest discover -s tests` e faça
     commit (e push, se a branch tem remoto) do que foi feito;
   - achados ainda abertos vão para `dev/achados.md`;
   - escreva o cursor:
     ```bash
     python3 -m engine retomar --mode dev --next "<o que foi feito; próximo passo concreto; arquivos a ler>"
     ```
   - faça commit do `dev/RETOMAR.md` (o da campanha é da mesa de jogo).
4. Diga ao usuário, em uma linha, onde parou e que `/retomar` continua dali.
